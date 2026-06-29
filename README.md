# redditapi

A small Flask web app that fetches hot posts from Reddit using OAuth (client-credentials)
and serves them through a simple web UI and a JSON endpoint.

## Features

- Fetch hot posts overall or from a specific subreddit
- Optional fields: comments count, author, selftext, created time, preview image
- JSON API plus a rendered HTML front end
- CORS enabled

## Setup

1. Create a Reddit "script" app at https://www.reddit.com/prefs/apps
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your credentials:
   ```bash
   cp .env.example .env
   ```
4. Run the app:
   ```bash
   python app.py
   ```
   The app starts on http://127.0.0.1:5000

## API

`GET /fetch_posts`

| Query param        | Default | Description                          |
|--------------------|---------|--------------------------------------|
| `subreddit`        | (none)  | Subreddit name; omit for overall hot |
| `limit`            | `10`    | Number of posts                      |
| `include_comments` | `false` | Include comment count                |
| `include_author`   | `false` | Include author                       |
| `include_selftext` | `false` | Include truncated selftext           |
| `include_created`  | `false` | Include created timestamp            |
| `include_images`   | `false` | Include preview image URL            |

## License

MIT
