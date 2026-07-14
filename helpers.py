"""
Utility Helpers
Markdown->HTML conversion, image fetching, YouTube thumbnails, JSON parsing
"""

import re
import io
import json
import requests
from PIL import Image, ImageTk
import markdown


def md_to_html(text: str) -> str:
    """Convert markdown text to HTML"""
    return markdown.markdown(text or "")


def extract_json(text: str):
    """Extract JSON object from text string"""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    snippet = m.group(0)
    try:
        return json.loads(snippet)
    except Exception:
        try:
            # Try to fix trailing commas
            tidy = re.sub(r",(\s*[\]}])", r"\1", snippet)
            return json.loads(tidy)
        except Exception:
            return None

"""
def fetch_image_pil(url: str, max_w: int = 900):
    
    #legacy
    
    import requests, re, io
    from PIL import Image

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120 Safari/537.36"
            )
        }

        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()

        # ---- CASE 1: Direct image (png/jpg/webp/gif) ----
        content_type = resp.headers.get("Content-Type", "")
        if "image" in content_type:
            data = resp.content

        else:
            # ---- CASE 2: HTML page -> extract <img> tag ----
            html = resp.text
            match = re.search(r'<img[^>]+src="([^"]+)"', html)

            if not match:
                print("No <img> tag found in HTML page")
                return None

            img_url = match.group(1)

            # Fix relative URLs
            if img_url.startswith("//"):
                img_url = "https:" + img_url
            elif img_url.startswith("/"):
                from urllib.parse import urljoin
                img_url = urljoin(url, img_url)

            # Fetch the actual image now
            resp = requests.get(img_url, headers=headers, timeout=10)
            resp.raise_for_status()
            data = resp.content

        # ---- Open with PIL ----
        im = Image.open(io.BytesIO(data))

        # Convert weird formats
        if im.mode in ('P', 'RGBA', 'LA'):
            background = Image.new('RGB', im.size, (255, 255, 255))
            if im.mode != 'RGB':
                im = im.convert('RGBA')
            if 'A' in im.mode:
                background.paste(im, mask=im.split()[-1])
            else:
                background.paste(im)
            im = background
        elif im.mode != 'RGB':
            im = im.convert('RGB')

        # Resize if needed
        w, h = im.size
        if w > max_w:
            ratio = max_w / w
            im = im.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

        return im

    except Exception as e:
        print(f"fetch_image_pil error: {e}")
        return None

"""

def fetch_image_pil(url: str, max_width=660, max_height=440):
    """
    Fetch image safely from URL.
    Returns PIL Image if successful, otherwise None.
    """
    import requests, io
    from PIL import Image

    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.content

        im = Image.open(io.BytesIO(data))
        if im.mode in ('P', 'RGBA', 'LA'):
            background = Image.new('RGB', im.size, (255, 255, 255))
            im = im.convert('RGBA')
            if 'A' in im.mode:
                background.paste(im, mask=im.split()[-1])
            else:
                background.paste(im)
            im = background
        elif im.mode != 'RGB':
            im = im.convert('RGB')

        # Resize to fit max_width/max_height
        w, h = im.size
        ratio = min(max_width / w, max_height / h, 1)
        im = im.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)
        return im

    except Exception as e:
        print(f"fetch_image_pil warning: {e}. Skipping image.")
        return None


def get_image_url_from_keywords(keywords, width=660, height=440):
    """
    Return a stable random image URL from Lorem Picsum based on keywords.
    Accepts string or list. More reliable than Unsplash.
    """
    import urllib.parse
    import random

    if isinstance(keywords, list):
        keywords = "_".join(keywords)  # just join as one string

    # Picsum doesn't support keywords but we can get a random stable image
    # We'll pick a random ID between 1-1000 for uniqueness
    rand_id = random.randint(1, 1000)
    return f"https://picsum.photos/id/{rand_id}/{width}/{height}"





def fetch_image_tk(url: str, max_w: int = 900):
    """
    Fetch image from URL and return Tkinter PhotoImage
    Uses fetch_image_pil internally
    """
    im = fetch_image_pil(url, max_w=max_w)
    if not im:
        return None
    try:
        return ImageTk.PhotoImage(im)
    except Exception as e:
        print(f"fetch_image_tk error: {e}")
        return None


def youtube_thumbnail(url: str):
    """
    Extract YouTube video ID and return high-quality thumbnail URL
    Supports various YouTube URL formats
    """
    # Match various YouTube URL patterns
    patterns = [
        r"(?:v=|/)([A-Za-z0-9_\-]{11})",  # Standard watch?v= or /v/
        r"youtu\.be/([A-Za-z0-9_\-]{11})",  # Shortened youtu.be
        r"embed/([A-Za-z0-9_\-]{11})",  # Embed URLs
    ]

    for pattern in patterns:
        m = re.search(pattern, url)
        if m:
            vid = m.group(1)
            # Return maxresdefault for best quality, fallback to hqdefault
            return f"https://img.youtube.com/vi/{vid}/maxresdefault.jpg"

    return None


def get_youtube_video_id(url: str):
    """Extract just the video ID from a YouTube URL"""
    patterns = [
        r"(?:v=|/)([A-Za-z0-9_\-]{11})",
        r"youtu\.be/([A-Za-z0-9_\-]{11})",
        r"embed/([A-Za-z0-9_\-]{11})",
    ]

    for pattern in patterns:
        m = re.search(pattern, url)
        if m:
            return m.group(1)

    return None