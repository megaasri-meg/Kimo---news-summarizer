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

    // Prevent duplicate requests

    if (summarizeButton.disabled) {
        return;
    }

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


        // Read server response as text first

        const responseText = await response.text();

        let data;

        // Safely convert response into JSON

        try {

            data = JSON.parse(responseText);

        } catch (parseError) {

            // Server returned HTML or invalid JSON

            if (
                response.status === 502 ||
                response.status === 503 ||
                response.status === 504
            ) {

                throw new Error(
                    "Kimo's server is temporarily unavailable. Please wait a moment and try again."
                );

            }

            if (response.status === 429) {

                throw new Error(
                    "You've reached the request limit. Please try again later."
                );

            }

            throw new Error(
                "Kimo received an unexpected server response. Please refresh the page and try again."
            );

        }


        // Handle unsuccessful responses

        if (!response.ok) {

            if (response.status === 429) {

                throw new Error(
                    data.error ||
                    "Kimo is busy. Please try again later."
                );

            }

            if (
                response.status === 502 ||
                response.status === 503 ||
                response.status === 504
            ) {

                throw new Error(
                    data.error ||
                    "Kimo's server is temporarily unavailable. Please try again."
                );

            }

            throw new Error(
                data.error ||
                "Something went wrong. Please try again."
            );

        }


        // Check whether summary exists

        if (!data.result) {

            throw new Error(
                "Kimo couldn't generate a summary. Please try again."
            );

        }


        // Display Kimo's summary

        resultContent.textContent = data.result;

        resultSection.classList.remove("hidden");

        message.textContent = "Your summary is ready!";


    } catch (error) {

        console.error("Kimo error:", error);

        // Handle network errors

        if (error instanceof TypeError) {

            message.textContent =
                "Unable to connect to Kimo. Please check your internet connection and try again.";

        } else {

            message.textContent = error.message;

        }

    } finally {

        // Restore button

        summarizeButton.disabled = false;

        summarizeButton.innerHTML =
            'Summarize with Kimo <span>→</span>';

    }

});