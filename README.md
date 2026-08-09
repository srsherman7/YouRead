# YouRead

> Turn YouTube videos into clean, readable articles. Paste a URL or use the browser extension to instantly convert any video with captions into a structured article you can read at your own pace.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-lightgrey?logo=flask)
![Vue.js](https://img.shields.io/badge/Vue.js-3-green?logo=vuedotjs)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Features

- Converts YouTube video transcripts into well-structured, readable articles
- Dark-themed, responsive web interface built with Vue.js 3
- Browser extension for Chrome and Firefox (one-click convert from any YouTube page)
- Automatic section headings, paragraph formatting, and reading time estimates
- No YouTube API key required
- Works with manually created and auto-generated captions
<img width="2346" height="1329" alt="youread_ss1" src="https://github.com/user-attachments/assets/ecd6ebd3-3baa-4cb8-8ce8-9787352eb266" />
<img width="1369" height="1276" alt="article_ss" src="https://github.com/user-attachments/assets/a9df0ea5-628d-4708-ade2-d1bb4ef52a30" />
<img width="399" height="526" alt="exstention_ss1" src="https://github.com/user-attachments/assets/b993229d-d403-43ba-a3b6-6c4504cbb256" />

---

## Project Structure

```
YouRead/
├── backend/                  # Flask API + frontend
│   ├── app.py               # Main Flask application
│   ├── requirements.txt     # Python dependencies
│   ├── templates/           # HTML templates (Vue.js frontend)
│   │   ├── index.html       # Main conversion page
│   │   └── article.html     # Article view (used by extension)
│   └── static/
│       ├── css/style.css    # Dark theme styles
│       └── js/app.js        # Vue.js application logic
├── extension/               # Browser extension (Chrome + Firefox)
│   ├── manifest.json        # Extension manifest (v3)
│   ├── popup.html           # Extension popup UI
│   ├── popup.js             # Popup logic
│   └── icons/               # Extension icons (16/48/128px)
├── LICENSE                  # MIT License
└── README.md
```

---

## Prerequisites

- **Python 3.9+** (with pip)
- **Git** (to clone the repo)
- **Chrome**, **Firefox**, or any Chromium-based browser (for the extension)
- The target YouTube video must have captions/subtitles available

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/srsherman7/YouRead.git
cd YouRead
```

### 2. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

This installs:
- `flask` — web framework
- `flask-cors` — cross-origin support for the extension
- `youtube-transcript-api` — transcript extraction (no API key needed)

### 3. Run the Server

```bash
python app.py
```

The server starts at **http://localhost:5000**. Open that URL in your browser to use the web interface.

---

## Usage

### Web Interface

1. Open **http://localhost:5000** in your browser
2. Paste any YouTube video URL into the input field
3. Click **Convert**
4. Read the formatted article with sections, reading time, and word count

Supported URL formats:
- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://youtube.com/shorts/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`

### Browser Extension

The extension lets you convert the current YouTube video with a single click, opening the article in a new tab.

#### Install on Chrome / Edge / Brave

1. Open `chrome://extensions/` in your browser
2. Enable **Developer mode** (toggle in the top-right corner)
3. Click **Load unpacked**
4. Select the `extension/` folder from this project
5. The YouRead icon appears in your toolbar

#### Install on Firefox

1. Open `about:debugging#/runtime/this-firefox`
2. Click **Load Temporary Add-on**
3. Select the `manifest.json` file inside the `extension/` folder
4. The YouRead icon appears in your toolbar

> **Note:** Temporary add-ons in Firefox are removed when the browser closes. For permanent installation, package the extension as an `.xpi` file or submit it to [addons.mozilla.org](https://addons.mozilla.org).

#### Using the Extension

1. Navigate to any YouTube video page
2. Click the **YouRead** icon in your browser toolbar
3. Click **Convert to Article**
4. A new tab opens with the formatted article

The extension popup also shows a configurable **Server URL** field (defaults to `http://localhost:5000`). Change this if you're running the backend on a different host or port.

---

## API Reference

### POST `/api/convert`

Convert a YouTube video URL to a readable article.

**Request:**
```json
{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

**Response (200):**
```json
{
  "title": "Video Title",
  "author": "Channel Name",
  "reading_time": 5,
  "word_count": 1024,
  "video_id": "dQw4w9WgXcQ",
  "thumbnail": "https://img.youtube.com/vi/dQw4w9WgXcQ/maxresdefault.jpg",
  "source_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "sections": [
    {
      "heading": "Introduction",
      "paragraphs": ["First paragraph text...", "Second paragraph text..."]
    },
    {
      "heading": "Key Points",
      "paragraphs": ["..."]
    }
  ]
}
```

**Error Response (400/422):**
```json
{
  "error": "Description of what went wrong"
}
```

### GET `/api/health`

Health check endpoint.

**Response:**
```json
{
  "status": "ok",
  "service": "YouRead"
}
```

---

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| Port | `5000` | Flask server port (change in `app.py`) |
| Debug | `True` | Flask debug mode (disable in production) |
| CORS Origins | `*` | Allowed origins for API requests |

For production deployment, set `debug=False` in `app.py` and use a proper WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Could not retrieve transcript" | The video may not have captions enabled, or YouTube may be blocking requests from your IP. Try a different video. |
| Extension says "Navigate to a YouTube video page" | Make sure you're on a `youtube.com/watch?v=...` page, not the homepage or search results. |
| Extension can't connect to server | Verify the Flask server is running and the Server URL in the extension popup matches (default: `http://localhost:5000`). |
| CORS errors in browser console | The server includes CORS headers by default. If you changed the origin config, make sure your frontend origin is allowed. |

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -m "Add my feature"`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026 YouRead

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
