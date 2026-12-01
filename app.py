from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.exceptions import HTTPException
import os
import time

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

    # Return JSON for API requests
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

    # Return JSON for API requests
    if request.path.startswith("/api/"):

        return jsonify({
            "success": False,
            "error": "Something went wrong on Kimo's server. Please try again later."
        }), 500

    return "Something went wrong. Please try again later.", 500


# News summarization API
@app.route("/api/summarize", methods=["POST"])
@limiter.limit("3 per minute")
@limiter.limit("20 per day")
def summarize():

    try:

        # Check Gemini API key
        if client is None:

            return jsonify({
                "success": False,
                "error": "Gemini API key is missing. Check your environment settings."
            }), 500

        # Get article from frontend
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

        # Validate article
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

        # Create summarization prompt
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

        # Get Gemini response
        result = response.text

        if not result:

            return jsonify({
                "success": False,
                "error": "Kimo could not generate a summary. Please try again."
            }), 502

        # Return successful response
        return jsonify({
            "success": True,
            "result": result
        }), 200

    except Exception as e:

        error_message = str(e).lower()

        print("Summarization error:", repr(e))

        # API quota exceeded
        if "429" in error_message or "quota" in error_message:

            return jsonify({
                "success": False,
                "error": "Kimo is temporarily busy! The AI usage limit has been reached. Please try again later."
            }), 429

        # API access issue
        if "403" in error_message:

            return jsonify({
                "success": False,
                "error": "Kimo couldn't access the AI service. Please try again later."
            }), 403

        # Gemini temporarily unavailable
        if "503" in error_message or "unavailable" in error_message:

            return jsonify({
                "success": False,
                "error": "Kimo is experiencing high demand right now. Please wait a moment and try again."
            }), 503

        # Other errors
        return jsonify({
            "success": False,
            "error": "Something went wrong while summarizing the news. Please try again."
        }), 500


# Run application locally
if __name__ == "__main__":
    app.run(debug=True)