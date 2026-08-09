"""
YouRead - YouTube to Article Flask Application
Extracts YouTube video transcripts and converts them into readable articles.
"""

import re
import json
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from youtube_transcript_api import YouTubeTranscriptApi

app = Flask(__name__)
# Use different Jinja2 delimiters to avoid conflict with Vue.js {{ }}
app.jinja_env.variable_start_string = '[['
app.jinja_env.variable_end_string = ']]'
CORS(app, origins=["*"])  # Allow extension and frontend access


def extract_video_id(url):
    """Extract the YouTube video ID from various URL formats."""
    patterns = [
        r'(?:youtube\.com\/watch\?v=)([a-zA-Z0-9_-]{11})',
        r'(?:youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
        r'(?:youtube\.com\/shorts\/)([a-zA-Z0-9_-]{11})',
        r'(?:youtu\.be\/)([a-zA-Z0-9_-]{11})',
        r'(?:youtube\.com\/v\/)([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_video_metadata(video_id):
    """Get basic video metadata using oEmbed (no API key required)."""
    import urllib.request
    import urllib.error

    oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    try:
        req = urllib.request.Request(oembed_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            return {
                "title": data.get("title", "Untitled Video"),
                "author": data.get("author_name", "Unknown"),
                "thumbnail": data.get("thumbnail_url", ""),
            }
    except (urllib.error.URLError, json.JSONDecodeError, Exception):
        return {
            "title": "Untitled Video",
            "author": "Unknown",
            "thumbnail": f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",
        }


def fetch_transcript(video_id):
    """Fetch the transcript for a given YouTube video ID."""
    try:
        ytt_api = YouTubeTranscriptApi()

        # Try to get English transcript first, fall back to any available language
        try:
            fetched = ytt_api.fetch(video_id, languages=['en'])
        except Exception:
            # Fetch whatever language is available
            try:
                transcript_list = ytt_api.list(video_id)
                # Get the first available transcript
                available_langs = [t.language_code for t in transcript_list]
                fetched = ytt_api.fetch(video_id, languages=available_langs)
            except Exception:
                # Last resort: fetch without specifying language
                fetched = ytt_api.fetch(video_id)

        # Build plain text from the fetched transcript snippets
        text = ' '.join(snippet.text for snippet in fetched)
        return text, None

    except Exception as e:
        return None, str(e)


def transcript_to_article(transcript_text, title, author):
    """
    Convert raw transcript text into a structured, readable article.
    Uses NLP-style heuristics to create paragraphs and sections.
    """
    # Clean up the transcript
    lines = transcript_text.split('\n')
    cleaned_lines = [line.strip() for line in lines if line.strip()]
    full_text = ' '.join(cleaned_lines)

    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', full_text)

    # If transcript has no punctuation, split by rough lengths
    if len(sentences) <= 3 and len(full_text) > 500:
        words = full_text.split()
        sentences = []
        chunk = []
        for word in words:
            chunk.append(word)
            if len(chunk) >= 20:
                sentences.append(' '.join(chunk) + '.')
                chunk = []
        if chunk:
            sentences.append(' '.join(chunk) + '.')

    # Group sentences into paragraphs (4-6 sentences each)
    paragraphs = []
    current_paragraph = []
    sentences_per_paragraph = 5

    for i, sentence in enumerate(sentences):
        current_paragraph.append(sentence)
        if len(current_paragraph) >= sentences_per_paragraph:
            paragraphs.append(' '.join(current_paragraph))
            current_paragraph = []

    if current_paragraph:
        paragraphs.append(' '.join(current_paragraph))

    # Create section headers based on paragraph count
    sections = []
    total_paragraphs = len(paragraphs)

    if total_paragraphs <= 2:
        sections.append({"heading": None, "paragraphs": paragraphs})
    else:
        # Divide into intro, body sections, and conclusion
        intro_count = max(1, total_paragraphs // 6)
        conclusion_count = max(1, total_paragraphs // 6)
        body_count = total_paragraphs - intro_count - conclusion_count

        # Introduction
        sections.append({
            "heading": "Introduction",
            "paragraphs": paragraphs[:intro_count]
        })

        # Body - split into subsections
        body_paragraphs = paragraphs[intro_count:intro_count + body_count]
        if len(body_paragraphs) > 6:
            mid = len(body_paragraphs) // 2
            sections.append({
                "heading": "Key Points",
                "paragraphs": body_paragraphs[:mid]
            })
            sections.append({
                "heading": "Details & Discussion",
                "paragraphs": body_paragraphs[mid:]
            })
        else:
            sections.append({
                "heading": "Main Content",
                "paragraphs": body_paragraphs
            })

        # Conclusion
        sections.append({
            "heading": "Summary",
            "paragraphs": paragraphs[intro_count + body_count:]
        })

    # Calculate reading time (average 200 words per minute)
    word_count = len(full_text.split())
    reading_time = max(1, round(word_count / 200))

    return {
        "title": title,
        "author": author,
        "reading_time": reading_time,
        "word_count": word_count,
        "sections": sections,
    }


@app.route('/')
def index():
    """Serve the main frontend page."""
    return render_template('index.html')


@app.route('/article')
def article_page():
    """Serve the article view page."""
    return render_template('article.html')


@app.route('/api/convert', methods=['POST'])
def convert_video():
    """
    API endpoint to convert a YouTube video URL to a readable article.
    Expects JSON body: { "url": "https://youtube.com/watch?v=..." }
    """
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"error": "Missing 'url' in request body"}), 400

    url = data['url'].strip()
    video_id = extract_video_id(url)

    if not video_id:
        return jsonify({"error": "Invalid YouTube URL. Please provide a valid YouTube video link."}), 400

    # Get video metadata
    metadata = get_video_metadata(video_id)

    # Fetch transcript
    transcript_text, error = fetch_transcript(video_id)
    if error:
        return jsonify({
            "error": f"Could not retrieve transcript: {error}. "
                     "Make sure the video has captions/subtitles available."
        }), 422

    # Convert to article
    article = transcript_to_article(
        transcript_text,
        metadata["title"],
        metadata["author"]
    )
    article["video_id"] = video_id
    article["thumbnail"] = metadata["thumbnail"]
    article["source_url"] = url

    return jsonify(article), 200


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "ok", "service": "YouRead"}), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)
