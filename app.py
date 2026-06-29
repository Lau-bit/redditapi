from flask import Flask, jsonify, request, render_template
import requests
import os
from dotenv import load_dotenv
from flask_cors import CORS
import datetime  # For formatting timestamps

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Load environment variables from .env
load_dotenv()

# Function to get OAuth access token
def get_access_token():
    client_id = os.getenv('REDDIT_CLIENT_ID')
    client_secret = os.getenv('REDDIT_CLIENT_SECRET')
    user_agent = os.getenv('REDDIT_USER_AGENT')
    
    if not all([client_id, client_secret, user_agent]):
        raise ValueError("Missing Reddit credentials in .env file")
    
    auth = requests.auth.HTTPBasicAuth(client_id, client_secret)
    data = {'grant_type': 'client_credentials'}
    headers = {'User-Agent': user_agent}
    
    response = requests.post('https://www.reddit.com/api/v1/access_token', auth=auth, data=data, headers=headers)
    response.raise_for_status()  # Raise error if token fetch fails
    return response.json()['access_token']

# Function to fetch hot posts from Reddit (now authenticated)
def fetch_hot_posts(subreddit=None, limit=10, include_comments=False, include_author=False, include_selftext=False, include_created=False, include_images=False):
    base_url = 'https://oauth.reddit.com'  # Correct base for OAuth requests
    if subreddit:
        url = f'{base_url}/r/{subreddit}/hot.json'
    else:
        url = f'{base_url}/hot.json'  # Overall hot posts
    params = {'limit': limit, 'raw_json': 1}
    
    try:
        token = get_access_token()
        headers = {
            'Authorization': f'Bearer {token}',
            'User-Agent': os.getenv('REDDIT_USER_AGENT')
        }
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        posts = data['data']['children']
        result = []
        for post in posts:
            post_data = post['data']
            post_dict = {
                'title': post_data['title'],
                'score': post_data['score'],
                'url': post_data['url'],
                'permalink': f"https://www.reddit.com{post_data['permalink']}"
            }
            if include_comments:
                post_dict['num_comments'] = post_data['num_comments']
            if include_author:
                post_dict['author'] = post_data['author']
            if include_selftext:
                post_dict['selftext'] = post_data['selftext'][:200] + '...' if post_data['selftext'] else ''
            if include_created:
                post_dict['created'] = datetime.datetime.fromtimestamp(post_data['created_utc']).strftime('%d.%m.%Y %H:%M:%S')  # Finnish format
            if include_images:
                preview_url = ''
                if 'preview' in post_data and post_data['preview'].get('enabled', False) and post_data['preview'].get('images'):
                    # Use the smallest resolution for preview
                    resolutions = post_data['preview']['images'][0]['resolutions']
                    if resolutions:
                        preview_url = resolutions[0]['url'].replace('&amp;', '&')  # Decode HTML entities
                post_dict['preview_url'] = preview_url
            result.append(post_dict)
        return result
    except (requests.exceptions.RequestException, ValueError) as e:
        return {'error': str(e)}

@app.route('/', methods=['GET'])
def home():
    return render_template('index.html')  # Serves the HTML from templates/

@app.route('/fetch_posts', methods=['GET'])
def get_posts():
    subreddit = request.args.get('subreddit', None)
    limit = int(request.args.get('limit', 10))
    include_comments = request.args.get('include_comments') == 'true'
    include_author = request.args.get('include_author') == 'true'
    include_selftext = request.args.get('include_selftext') == 'true'
    include_created = request.args.get('include_created') == 'true'
    include_images = request.args.get('include_images') == 'true'
    posts = fetch_hot_posts(subreddit, limit, include_comments, include_author, include_selftext, include_created, include_images)
    return jsonify(posts)

if __name__ == '__main__':
    app.run(debug=True)