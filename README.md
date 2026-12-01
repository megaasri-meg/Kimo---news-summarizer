# Kimo – AI News Summarizer

**Understand the news. Without the noise.**

Kimo is an AI-powered news summarization application that simplifies lengthy news articles into clear, easy-to-understand summaries. Users can either paste article text or provide a news URL to generate a summary.

## Latest Release: v1.2

Kimo v1.2 introduces convenient summary management features, allowing users to copy generated summaries or download them as text files.

### Features

- **Text Summarization:** Paste a news article and generate a simplified summary.
- **URL Summarization:** Enter a news article URL to automatically extract and summarize its content.
- **AI-Powered Summarization:** Uses Google's Gemini API to generate summaries.
- **Copy Summary:** Copy the generated summary directly to the clipboard.
- **Download Summary:** Download summaries as `.txt` files.
- **Character Counter:** Displays the number of characters entered.
- **Input Validation:** Checks article length and URL validity.
- **Clear Option:** Clear input fields and previous results.
- **Loading Indicator:** Displays a loading message while generating summaries.
- **Error Handling:** Provides understandable messages for errors and unavailable articles.
- **Request Rate Limiting:** Helps prevent excessive API requests.
- **Responsive Design:** Minimal interface designed for desktop and mobile screens.

## Technology Stack

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask

### AI Integration
- Google Gemini API

### Additional Libraries
- Trafilatura – Article content extraction
- Requests – Webpage retrieval
- Flask-Limiter – Request rate limiting
- Python-dotenv – Environment variable management

### Deployment
- GitHub – Version control and source code management
- Render – Application hosting

## How Kimo Works

1. The user chooses either Text Input or URL Input.
2. The user pastes an article or enters a news URL.
3. The Flask backend receives the request.
4. If a URL is provided, the application extracts the article content.
5. The extracted or pasted article is sent to the Gemini API.
6. Gemini generates a simplified summary.
7. Kimo displays the generated summary.
8. The user can copy or download the summary.

## Project Structure

```text
Kimo/
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── script.js
│
├── templates/
│   └── index.html
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/megaasri-meg/Kimo---news-summarizer.git
```

### 2. Navigate to the Project

```bash
cd Kimo---news-summarizer
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your `.env` file or expose your API key publicly.

### 7. Run the Application

```bash
python app.py
```

Open the local address displayed in your terminal.

## Version History

### v1.2 – Copy and Download Release
- Added Copy Summary functionality.
- Added Download Summary functionality.
- Improved summary action buttons.
- Added responsive button styling.
- Improved frontend interaction and validation.
- Tested text and URL summarization.
- Deployed the updated version on Render.

### v1.1 – URL Summarization Release
- Added news article URL input.
- Integrated automatic article extraction.
- Added URL validation.
- Improved error handling.

### v1.0 – Initial Release
- Created the Kimo application.
- Implemented text-based news summarization.
- Integrated Flask backend and Gemini API.
- Developed the initial user interface.

## Future Enhancements

Planned features for upcoming releases:

- Summary length selection (Short, Medium and Detailed).
- Key takeaways from news articles.
- Simplified explanations of complex news.
- Additional improvements to the user experience.

## License

This project is developed for educational and learning purposes.
