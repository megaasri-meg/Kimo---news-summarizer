// Get HTML elements

const textTab = document.getElementById("textTab");
const urlTab = document.getElementById("urlTab");

const textInputArea = document.getElementById("textInputArea");
const urlInputArea = document.getElementById("urlInputArea");

const articleText = document.getElementById("articleText");
const articleUrl = document.getElementById("articleUrl");

const charCount = document.getElementById("charCount");

const clearButton = document.getElementById("clearButton");
const summarizeButton = document.getElementById("summarizeButton");

const message = document.getElementById("message");

const resultSection = document.getElementById("resultSection");
const resultContent = document.getElementById("resultContent");

let currentMode = "text";


// Switch to Article Text

textTab.addEventListener("click", function () {

    currentMode = "text";

    textTab.classList.add("active");
    urlTab.classList.remove("active");

    textInputArea.classList.remove("hidden");
    urlInputArea.classList.add("hidden");

    message.textContent = "";

});


// Switch to Article URL

urlTab.addEventListener("click", function () {

    currentMode = "url";

    urlTab.classList.add("active");
    textTab.classList.remove("active");

    urlInputArea.classList.remove("hidden");
    textInputArea.classList.add("hidden");

    message.textContent = "";

});


// Character Counter

articleText.addEventListener("input", function () {

    charCount.textContent =
        articleText.value.length + " / 20,000 characters";

});


// Clear Button

clearButton.addEventListener("click", function () {

    articleText.value = "";
    articleUrl.value = "";

    charCount.textContent = "0 / 20,000 characters";

    message.textContent = "";

    resultSection.classList.add("hidden");
    resultContent.textContent = "";

});


// Summarize Button

summarizeButton.addEventListener("click", async function () {

    message.textContent = "";

    resultSection.classList.add("hidden");

    let article = "";

    // Get article text

    if (currentMode === "text") {

        article = articleText.value.trim();

        if (article.length === 0) {
            message.textContent = "Please paste a news article first.";
            return;
        }

        if (article.length < 100) {
            message.textContent = "Please enter a longer article.";
            return;
        }

    } else {

        message.textContent =
            "URL summarization will be added in the next stage.";

        return;

    }


    // Show loading message

    summarizeButton.disabled = true;

    summarizeButton.textContent = "Kimo is reading...";

    message.textContent =
        "Finding the important details and simplifying the story.";


    try {

        // Send article to Flask backend

        const response = await fetch("/api/summarize", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                article: article
            })

        });


        // Receive response from Flask

        const data = await response.json();


        if (!response.ok) {

            throw new Error(data.error || "Something went wrong.");

        }


        // Display Claude's summary

        resultContent.textContent = data.result;

        resultSection.classList.remove("hidden");

        message.textContent = "Your summary is ready!";


    } catch (error) {

        message.textContent = error.message;

    } finally {

        // Restore button

        summarizeButton.disabled = false;

        summarizeButton.innerHTML =
            'Summarize with Kimo <span>→</span>';

    }

});