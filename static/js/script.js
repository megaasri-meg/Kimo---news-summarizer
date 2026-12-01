// ==========================================
// KIMO - AI NEWS SUMMARIZER
// ==========================================


// 1. GET HTML ELEMENTS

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

const copyButton = document.getElementById("copyButton");
const downloadButton = document.getElementById("downloadButton");


// Current input mode

let currentMode = "text";


// Track summarization request

let isSummarizing = false;


// ==========================================
// 2. SWITCH TO ARTICLE TEXT
// ==========================================

textTab.addEventListener("click", function () {

    currentMode = "text";

    textTab.classList.add("active");
    urlTab.classList.remove("active");

    textInputArea.classList.remove("hidden");
    urlInputArea.classList.add("hidden");

    message.textContent = "";

});


// ==========================================
// 3. SWITCH TO ARTICLE URL
// ==========================================

urlTab.addEventListener("click", function () {

    currentMode = "url";

    urlTab.classList.add("active");
    textTab.classList.remove("active");

    urlInputArea.classList.remove("hidden");
    textInputArea.classList.add("hidden");

    message.textContent = "";

});


// ==========================================
// 4. CHARACTER COUNTER
// ==========================================

articleText.addEventListener("input", function () {

    charCount.textContent =
        articleText.value.length + " / 20,000 characters";

});


// ==========================================
// 5. CLEAR BUTTON
// ==========================================

clearButton.addEventListener("click", function () {

    if (isSummarizing) {
        return;
    }

    // Clear input fields

    articleText.value = "";
    articleUrl.value = "";

    // Reset character counter

    charCount.textContent = "0 / 20,000 characters";

    // Clear messages

    message.textContent = "";

    // Hide previous result

    resultSection.classList.add("hidden");

    resultContent.textContent = "";

    // Reset copy button

    copyButton.textContent = "Copy Summary";

});


// ==========================================
// 6. SUMMARIZE BUTTON
// ==========================================

summarizeButton.addEventListener("click", async function () {

    // Prevent duplicate requests

    if (isSummarizing) {
        return;
    }

    message.textContent = "";

    resultSection.classList.add("hidden");

    let requestData = {};
    let apiEndpoint = "";


    // ======================================
    // TEXT INPUT VALIDATION
    // ======================================

    if (currentMode === "text") {

        const article = articleText.value.trim();

        if (article.length === 0) {

            message.textContent =
                "Please paste a news article first.";

            return;

        }

        if (article.length < 100) {

            message.textContent =
                "Please enter a longer article.";

            return;

        }

        if (article.length > 20000) {

            message.textContent =
                "Article is too long. Maximum 20,000 characters.";

            return;

        }

        requestData = {
            article: article
        };

        apiEndpoint = "/api/summarize";

    }


    // ======================================
    // URL INPUT VALIDATION
    // ======================================

    else {

        const url = articleUrl.value.trim();

        if (url.length === 0) {

            message.textContent =
                "Please enter a news article URL.";

            return;

        }

        if (url.length > 2048) {

            message.textContent =
                "The URL is too long.";

            return;

        }

        try {

            const parsedUrl = new URL(url);

            if (
                parsedUrl.protocol !== "http:" &&
                parsedUrl.protocol !== "https:"
            ) {

                message.textContent =
                    "Please enter a valid HTTP or HTTPS URL.";

                return;

            }

            if (!parsedUrl.hostname) {

                message.textContent =
                    "Please enter a valid article URL.";

                return;

            }

        } catch (error) {

            message.textContent =
                "Please enter a valid article URL.";

            return;

        }

        requestData = {
            url: url
        };

        apiEndpoint = "/api/summarize-url";

    }


    // ======================================
    // 7. SHOW LOADING STATE
    // ======================================

    isSummarizing = true;

    summarizeButton.disabled = true;
    clearButton.disabled = true;

    summarizeButton.textContent =
        "Kimo is reading...";

    message.textContent =
        currentMode === "text"
            ? "Finding the important details and simplifying the story."
            : "Reading the article and extracting its important details.";


    try {

        // ==================================
        // 8. SEND REQUEST TO FLASK BACKEND
        // ==================================

        const response = await fetch(apiEndpoint, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(requestData)

        });


        // Read response as text first

        const responseText = await response.text();

        let data;


        // ==================================
        // 9. SAFELY PARSE JSON RESPONSE
        // ==================================

        try {

            data = JSON.parse(responseText);

        } catch (parseError) {

            if (
                response.status === 502 ||
                response.status === 503 ||
                response.status === 504
            ) {

                throw new Error(
                    "Kimo's server is temporarily unavailable. Please try again."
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


        // ==================================
        // 10. HANDLE SERVER ERRORS
        // ==================================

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


        // ==================================
        // 11. CHECK SUMMARY
        // ==================================

        if (
            typeof data.result !== "string" ||
            !data.result.trim()
        ) {

            throw new Error(
                "Kimo couldn't generate a summary. Please try again."
            );

        }


        // ==================================
        // 12. DISPLAY SUMMARY
        // ==================================

        resultContent.textContent = data.result;

        resultSection.classList.remove("hidden");

        // Reset copy button

        copyButton.textContent = "Copy Summary";

        message.textContent =
            "Your summary is ready!";

    }


    // ======================================
    // ERROR HANDLING
    // ======================================

    catch (error) {

        console.error("Kimo error:", error);

        if (error instanceof TypeError) {

            message.textContent =
                "Unable to connect to Kimo. Please check your internet connection and try again.";

        } else {

            message.textContent =
                error.message;

        }

    }


    // ======================================
    // RESTORE BUTTONS
    // ======================================

    finally {

        isSummarizing = false;

        summarizeButton.disabled = false;
        clearButton.disabled = false;

        summarizeButton.innerHTML =
            'Summarize with Kimo <span>→</span>';

    }

});


// ==========================================
// 13. COPY SUMMARY BUTTON
// ==========================================

copyButton.addEventListener("click", async function () {

    const summary = resultContent.textContent;

    if (!summary.trim()) {

        message.textContent =
            "No summary available to copy.";

        return;

    }

    try {

        // Copy using Clipboard API

        if (navigator.clipboard && window.isSecureContext) {

            await navigator.clipboard.writeText(summary);

        } else {

            // Fallback for unsupported browsers

            const temporaryTextArea =
                document.createElement("textarea");

            temporaryTextArea.value = summary;

            temporaryTextArea.style.position = "fixed";
            temporaryTextArea.style.opacity = "0";

            document.body.appendChild(temporaryTextArea);

            temporaryTextArea.select();

            const copied =
                document.execCommand("copy");

            document.body.removeChild(temporaryTextArea);

            if (!copied) {
                throw new Error("Copy failed");
            }

        }

        message.textContent =
            "Summary copied successfully!";

        copyButton.textContent = "Copied!";

        setTimeout(function () {

            copyButton.textContent = "Copy Summary";

        }, 2000);

    }

    catch (error) {

        console.error("Copy error:", error);

        message.textContent =
            "Unable to copy the summary. Please try again.";

    }

});


// ==========================================
// 14. DOWNLOAD SUMMARY BUTTON
// ==========================================

downloadButton.addEventListener("click", function () {

    const summary = resultContent.textContent;

    if (!summary.trim()) {

        message.textContent =
            "No summary available to download.";

        return;

    }

    // Create text file

    const file = new Blob(

        [summary],

        {
            type: "text/plain;charset=utf-8"
        }

    );


    // Create temporary download URL

    const downloadUrl =
        URL.createObjectURL(file);


    // Create download link

    const link =
        document.createElement("a");

    link.href = downloadUrl;

    link.download = "Kimo-Summary.txt";


    // Trigger download

    document.body.appendChild(link);

    link.click();

    document.body.removeChild(link);


    // Release temporary URL

    setTimeout(function () {

        URL.revokeObjectURL(downloadUrl);

    }, 1000);


    message.textContent =
        "Summary downloaded successfully!";

});


// ==========================================
// END OF KIMO SCRIPT
// ==========================================