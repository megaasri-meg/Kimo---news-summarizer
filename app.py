from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

app = Flask(__name__)

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/summarize", methods=["POST"])
def summarize():
    try:
        if client is None:
            return jsonify({"error": "Gemini API key is missing. Check your .env file."}), 500

        data = request.get_json(silent=True) or {}
        article = data.get("article", "").strip()

        if not article:
            return jsonify({"error": "Please enter an article."}), 400

        if len(article) < 100:
            return jsonify({"error": "Please enter a longer article."}), 400

        if len(article) > 20000:
            return jsonify({"error": "Article is too long. Maximum 20,000 characters."}), 400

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

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt
        )

        result = response.text

        return jsonify({
            "success": True,
            "result": result
        })

    except Exception as e:
        print("Summarization error:", repr(e))
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)