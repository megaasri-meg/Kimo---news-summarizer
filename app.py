from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.exceptions import HTTPException

import os
import time
import socket
import ipaddress
import requests
import trafilatura

from urllib.parse import urlparse, urljoin


# Load environment variables
load_dotenv()


# Initialize Flask application
app = Flask(__name__)


# Configure request limits
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[]
)


# Connect to Gemini API
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Handle rate limit errors
@app.errorhandler(429)
def handle_rate_limit(error):

    return jsonify({
        "success": False,
        "error": "Kimo is busy! You have reached the request limit. Please try again later."
    }), 429


# Handle HTTP errors
@app.errorhandler(HTTPException)
def handle_http_error(error):

    if request.path.startswith("/api/"):

        return jsonify({
            "success": False,
            "error": "Kimo encountered a server error. Please try again."
        }), error.code

    return error


# Handle unexpected application errors
@app.errorhandler(Exception)
def handle_unexpected_error(error):

    print("Unexpected application error:", repr(error))

    if request.path.startswith("/api/"):

        return jsonify({
            "success": False,
            "error": "Something went wrong on Kimo's server. Please try again later."
        }), 500

    return "Something went wrong. Please try again later.", 500


# Validate public URLs
def validate_public_url(url):

    try:

        parsed = urlparse(url)

        # Allow only HTTP and HTTPS
        if parsed.scheme not in ("http", "https"):

            raise ValueError("Only HTTP and HTTPS URLs are supported.")

        if not parsed.hostname:

            raise ValueError("Please enter a valid article URL.")

        # Reject usernames and passwords in URLs
        if parsed.username or parsed.password:

            raise ValueError("This URL is not supported.")

        # Allow only standard web ports
        if parsed.port not in (None, 80, 443):

            raise ValueError("This URL uses an unsupported port.")

        hostname = parsed.hostname

        # Resolve the hostname
        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:

            raise ValueError("Unable to locate this website.")

        # Block private and unsafe IP addresses
        for address in addresses:

            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:

                raise ValueError("This website address is not allowed.")

        return True

    except ValueError:
        raise

    except Exception:

        raise ValueError("Please enter a valid and accessible article URL.")


# Download and extract news article
def extract_article(url):

    current_url = url

    session = requests.Session()

    # Do not use environment-configured proxies
    session.trust_env = False

    headers = {
        "User-Agent": "KimoNewsReader/1.0",
        "Accept": "text/html,application/xhtml+xml"
    }

    try:

        # Allow a maximum of five redirects
        for redirect_count in range(6):

            # Validate every destination
            validate_public_url(current_url)

            response = session.get(
                current_url,
                headers=headers,
                timeout=(5, 10),
                allow_redirects=False,
                stream=True
            )

            # Handle redirects manually
            if response.status_code in (301, 302, 303, 307, 308):

                location = response.headers.get("Location")

                response.close()

                if not location:

                    raise ValueError("The article website returned an invalid redirect.")

                if redirect_count == 5:

                    raise ValueError("Too many redirects. Please try another article URL.")

                current_url = urljoin(current_url, location)

                continue

            # Check HTTP response
            if response.status_code != 200:

                response.close()

                raise ValueError(
                    "Unable to access this article. The website may be unavailable or blocking requests."
                )

            # Check webpage content type
            content_type = response.headers.get("Content-Type", "").lower()

            if "text/html" not in content_type and "application/xhtml+xml" not in content_type:

                response.close()

                raise ValueError("The provided URL does not contain a supported webpage.")

            # Limit downloaded webpage size to 2 MB
            content_length = response.headers.get("Content-Length")

            if content_length:

                try:

                    if int(content_length) > 2 * 1024 * 1024:

                        response.close()

                        raise ValueError("This webpage is too large to process.")

                except ValueError as error:

                    response.close()

                    if "too large" in str(error):

                        raise

            webpage = bytearray()

            try:

                for chunk in response.iter_content(chunk_size=8192):

                    if chunk:

                        webpage.extend(chunk)

                    if len(webpage) > 2 * 1024 * 1024:

                        raise ValueError("This webpage is too large to process.")

            finally:

                response.close()

            break

        else:

            raise ValueError("Unable to access this article.")

    finally:

        session.close()

    # Extract actual article text
    article = trafilatura.extract(
        bytes(webpage),
        url=current_url,
        include_comments=False,
        include_tables=False,
        favor_precision=True
    )

    if not article:

        raise ValueError(
            "Kimo couldn't find the article text. The website may block extraction or require JavaScript."
        )

    article = article.strip()

    # Validate extracted article
    if len(article) < 100:

        raise ValueError(
            "The extracted article is too short. Please try another URL or paste the article text."
        )

    if len(article) > 20000:

        raise ValueError(
            "This article is too long. Please use an article under 20,000 characters."
        )

    return article


# Generate summary using Gemini
def generate_summary(article):

    prompt = f"""
    You are Kimo, an AI news summarizer.

    Read the following news article carefully.

    Create your response using this format:

    SUMMARY:
    Write a simple and clear summary of the article.

    KEY TAKEAWAYS:
    1. First important point.
    2. Second important point.
    3. Third important point.
    4. Fourth important point.
    5. Fifth important point.

    WHY IT MATTERS:
    Explain why this news is important and how it may affect people.

    IMPORTANT INSTRUCTIONS:
    - Use simple English.
    - Avoid unnecessary technical words.
    - Do not invent facts.
    - Keep the summary informative and concise.
    - Use only information supported by the article.

    NEWS ARTICLE:
    {article}
    """

    # Send request to Gemini with automatic retry
    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            break

        except Exception as e:

            error_message = str(e).lower()

            if (
                ("503" in error_message or "unavailable" in error_message)
                and attempt < 2
            ):

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying... Attempt {attempt + 1}"
                )

                time.sleep(2 * (attempt + 1))

            else:

                raise

    result = response.text

    if not result:

        raise ValueError("Kimo couldn't generate a summary. Please try again.")

    return result


# Handle Gemini errors
def handle_gemini_error(error):

    error_message = str(error).lower()

    print("Summarization error:", repr(error))

    if "429" in error_message or "quota" in error_message:

        return jsonify({
            "success": False,
            "error": "Kimo is temporarily busy! The AI usage limit has been reached. Please try again later."
        }), 429

    if "403" in error_message:

        return jsonify({
            "success": False,
            "error": "Kimo couldn't access the AI service. Please try again later."
        }), 403

    if "503" in error_message or "unavailable" in error_message:

        return jsonify({
            "success": False,
            "error": "Kimo is experiencing high demand right now. Please wait a moment and try again."
        }), 503

    return jsonify({
        "success": False,
        "error": "Something went wrong while summarizing the news. Please try again."
    }), 500


# Text-based news summarization API
@app.route("/api/summarize", methods=["POST"])
@limiter.limit("3 per minute")
@limiter.limit("20 per day")
def summarize():

    try:

        if client is None:

            return jsonify({
                "success": False,
                "error": "Gemini API key is missing. Check your environment settings."
            }), 500

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return jsonify({
                "success": False,
                "error": "Invalid request. Please try again."
            }), 400

        article = data.get("article", "")

        if not isinstance(article, str):

            return jsonify({
                "success": False,
                "error": "Invalid article format."
            }), 400

        article = article.strip()

        if not article:

            return jsonify({
                "success": False,
                "error": "Please enter an article."
            }), 400

        if len(article) < 100:

            return jsonify({
                "success": False,
                "error": "Please enter a longer article."
            }), 400

        if len(article) > 20000:

            return jsonify({
                "success": False,
                "error": "Article is too long. Maximum 20,000 characters."
            }), 400

        result = generate_summary(article)

        return jsonify({
            "success": True,
            "result": result
        }), 200

    except Exception as e:

        return handle_gemini_error(e)


# URL-based news summarization API
@app.route("/api/summarize-url", methods=["POST"])
@limiter.limit("3 per minute")
@limiter.limit("20 per day")
def summarize_url():

    try:

        if client is None:

            return jsonify({
                "success": False,
                "error": "Gemini API key is missing. Check your environment settings."
            }), 500

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return jsonify({
                "success": False,
                "error": "Invalid request. Please try again."
            }), 400

        url = data.get("url", "")

        if not isinstance(url, str):

            return jsonify({
                "success": False,
                "error": "Invalid URL format."
            }), 400

        url = url.strip()

        if not url:

            return jsonify({
                "success": False,
                "error": "Please enter a news article URL."
            }), 400

        if len(url) > 2048:

            return jsonify({
                "success": False,
                "error": "The URL is too long."
            }), 400

        # Extract article from URL
        article = extract_article(url)

        # Generate summary
        result = generate_summary(article)

        return jsonify({
            "success": True,
            "result": result
        }), 200

    except ValueError as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:

        return handle_gemini_error(e)


# Run application locally
if __name__ == "__main__":
    app.run(debug=True)