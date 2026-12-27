

const API_BASE = "https://subsequently-defend-charger-myth.trycloudflare.com";

let currentReportId = null;
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
let isSending = false;
let currentAudioUrl = null;


// ==========================================
// DASHBOARD NAVIGATION
// ==========================================

function openDashboard() {
    document.getElementById("landing").classList.add("hidden");
    document.getElementById("application").classList.remove("hidden");

    showAppPage("dashboard");
    window.scrollTo(0, 0);
}

function backToHome() {
    document.getElementById("application").classList.add("hidden");
    document.getElementById("landing").classList.remove("hidden");

    window.scrollTo(0, 0);
}

function showAppPage(pageName) {
    document.querySelectorAll(".app-page").forEach(page => {
        page.classList.remove("active");
    });

    document.querySelectorAll(".app-nav").forEach(button => {
        button.classList.remove("active");
    });

    const page = document.getElementById(pageName);

    if (!page) return;

    page.classList.add("active");

    const button = document.querySelector(
        `.app-nav[data-page="${pageName}"]`
    );

    if (button) {
        button.classList.add("active");

        document.getElementById("app-page-title").textContent =
            button.textContent.trim();
    }
}

document.querySelectorAll(".app-nav").forEach(button => {
    button.addEventListener("click", () => {
        showAppPage(button.dataset.page);
    });
});


// ==========================================
// SECURITY / HTML ESCAPING
// ==========================================

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}


// ==========================================
// MEDICAL DOCUMENT ANALYSIS
// ==========================================

async function analyseReport() {

    const fileInput = document.getElementById("report-file");
    const resultBox = document.getElementById("report-result");

    const file = fileInput.files[0];

    if (!file) {
        resultBox.textContent = "Please select a medical document.";
        return;
    }

    resultBox.textContent = "Analysing your document. Please wait...";

    currentReportId = null;

    const formData = new FormData();
    formData.append("file", file);

    try {

        const response = await fetch(
            `${API_BASE}/documents/analyze`,
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Document analysis failed."
            );
        }

        currentReportId = data.report_id;

        const timings = data.processing_times || {};

        let timingHTML = "";

        if (Object.keys(timings).length > 0) {

            timingHTML = `
                <h4>Processing Breakdown</h4>

                ${Object.entries(timings).map(([stage, seconds]) => `
                    <p>
                        <b>${escapeHtml(stage.replaceAll("_", " "))}:</b>
                        ${escapeHtml(seconds)} seconds
                    </p>
                `).join("")}
            `;
        }

        resultBox.innerHTML = `
            <h3>Analysis Completed Successfully</h3>

            <p>
                <b>Filename:</b>
                ${escapeHtml(data.filename)}
            </p>

            <p>
                <b>Category:</b>
                ${escapeHtml(data.classification.category)}
            </p>

            <p>
                <b>Confidence:</b>
                ${escapeHtml(data.classification.confidence)}%
            </p>

            <p>
                <b>Report ID:</b>
                ${escapeHtml(data.report_id)}
            </p>

            ${timingHTML}

            <button
                class="primary-btn"
                id="report-chat-button"
                type="button"
            >
                Ask AI about this report ↗
            </button>
        `;

        document.getElementById("report-chat-button")
            .addEventListener("click", () => {
                showAppPage("assistant");
                document.getElementById("chat-message").focus();
            });

    } catch (error) {

        resultBox.textContent = error.message;

    }
}


// ==========================================
// MEDICAL IMAGING CLASSIFICATION
// ==========================================

async function analyseImage() {

    const fileInput = document.getElementById("imaging-file");
    const resultBox = document.getElementById("imaging-result");

    const file = fileInput.files[0];

    if (!file) {
        resultBox.textContent = "Please select a medical image.";
        return;
    }

    resultBox.textContent = "Analysing medical image...";

    const formData = new FormData();
    formData.append("file", file);

    try {

        const response = await fetch(
            `${API_BASE}/imaging/classify`,
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Image analysis failed."
            );
        }

        const result = data.imaging_classification;

        resultBox.innerHTML = `
            <h3>Imaging Analysis Completed</h3>

            <p>
                <b>Filename:</b>
                ${escapeHtml(data.filename)}
            </p>

            <p>
                <b>Detected Modality:</b>
                ${escapeHtml(result.modality)}
            </p>

            <p>
                <b>Model Confidence:</b>
                ${escapeHtml(result.confidence)}%
            </p>

            <p>
                This model identifies imaging modality only.
                It does not detect or diagnose medical conditions.
            </p>
        `;

    } catch (error) {

        resultBox.textContent = error.message;

    }
}


// ==========================================
// CHAT MESSAGE DISPLAY
// ==========================================

function addMessage(message, className) {

    const chatBox = document.getElementById("chat-box");

    const element = document.createElement("div");

    element.className = className;
    element.textContent = message;

    chatBox.appendChild(element);

    chatBox.scrollTop = chatBox.scrollHeight;

}


// ==========================================
// SEND MESSAGE TO MEDICAL AI
// ==========================================

async function sendMessage(spokenMessage = null) {

    if (isSending) return;

    const input = document.getElementById("chat-message");
    const chatBox = document.getElementById("chat-box");
    const status = document.getElementById("recording-status");

    const message = spokenMessage || input.value.trim();

    if (!message) return;

    isSending = true;

    addMessage(message, "user-message");

    input.value = "";

    const loading = document.createElement("div");

    loading.className = "bot-message";
    loading.textContent = "Medical AI is thinking...";

    chatBox.appendChild(loading);

    chatBox.scrollTop = chatBox.scrollHeight;

    try {

        const response = await fetch(
            `${API_BASE}/chat`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message,
                    report_id: currentReportId
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Chat request failed."
            );
        }

        const reply = data.reply || "No response received.";

        loading.textContent = reply;

        chatBox.scrollTop = chatBox.scrollHeight;

        const autoSpeak = document.getElementById("auto-speak").checked;

        if (autoSpeak) {
            await speakAIResponse(reply);
        }

    } catch (error) {

        loading.textContent = "Error: " + error.message;

        if (status) {
            status.textContent = error.message;
        }

    } finally {

        isSending = false;
        chatBox.scrollTop = chatBox.scrollHeight;

    }

}


// ==========================================
// SPEECH TO TEXT - MICROPHONE
// ==========================================

async function toggleRecording() {

    const micButton = document.getElementById("mic-button");
    const status = document.getElementById("recording-status");

    if (isSending) {
        status.textContent = "Please wait for the current AI response.";
        return;
    }

    if (!isRecording) {

        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            status.textContent = "Microphone recording is not supported in this browser.";
            return;
        }

        try {

            const stream = await navigator.mediaDevices.getUserMedia({
                audio: true
            });

            audioChunks = [];

            let mimeType = "";

            if (MediaRecorder.isTypeSupported("audio/webm;codecs=opus")) {
                mimeType = "audio/webm;codecs=opus";
            } else if (MediaRecorder.isTypeSupported("audio/webm")) {
                mimeType = "audio/webm";
            }

            mediaRecorder = new MediaRecorder(
                stream,
                mimeType ? { mimeType } : {}
            );

            mediaRecorder.ondataavailable = event => {

                if (event.data.size > 0) {
                    audioChunks.push(event.data);
                }

            };

            mediaRecorder.onstop = async () => {

                const audioBlob = new Blob(audioChunks, {
                    type: mediaRecorder.mimeType || "audio/webm"
                });

                stream.getTracks().forEach(track => track.stop());

                if (audioBlob.size === 0) {
                    status.textContent = "No audio recorded.";
                    return;
                }

                await transcribeAndChat(audioBlob);

            };

            mediaRecorder.start();

            isRecording = true;

            micButton.textContent = "⏹ Stop Recording";

            status.textContent = "Listening... Speak now.";

        } catch (error) {

            status.textContent =
                "Microphone access failed: " + error.message;

        }

    } else {

        if (mediaRecorder && mediaRecorder.state !== "inactive") {
            mediaRecorder.stop();
        }

        isRecording = false;

        micButton.textContent = "🎙 Speak";

        status.textContent = "Processing recording...";

    }

}


// ==========================================
// WHISPER SPEECH TRANSCRIPTION
// ==========================================

async function transcribeAndChat(audioBlob) {

    const status = document.getElementById("recording-status");

    try {

        status.textContent = "Whisper is transcribing your speech...";

        const formData = new FormData();

        const audioFile = new File(
            [audioBlob],
            "recording.webm",
            {
                type: audioBlob.type || "audio/webm"
            }
        );

        formData.append("file", audioFile);

        const response = await fetch(
            `${API_BASE}/speech/transcribe`,
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Speech transcription failed."
            );
        }

        const transcription = data.transcription.trim();

        if (!transcription) {
            throw new Error("No speech detected. Please try again.");
        }

        document.getElementById("chat-message").value = transcription;

        status.textContent = "Transcription complete. Sending to Medical AI...";

        await sendMessage(transcription);

    } catch (error) {

        status.textContent = error.message;

    }

}


// ==========================================
// TEXT TO SPEECH - AI RESPONSE
// ==========================================

async function speakAIResponse(text) {

    const audio = document.getElementById("chat-audio");
    const status = document.getElementById("recording-status");

    try {

        status.textContent = "Generating AI voice response...";

        if (currentAudioUrl) {
            URL.revokeObjectURL(currentAudioUrl);
            currentAudioUrl = null;
        }

        audio.pause();
        audio.removeAttribute("src");
        audio.load();

        const response = await fetch(
            `${API_BASE}/speech/speak`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    text: text
                })
            }
        );

        if (!response.ok) {

            let errorMessage = "Speech generation failed.";

            try {
                const error = await response.json();
                errorMessage = error.detail || errorMessage;
            } catch {}

            throw new Error(errorMessage);

        }

        const audioBlob = await response.blob();

        currentAudioUrl = URL.createObjectURL(audioBlob);

        audio.src = currentAudioUrl;
        audio.style.display = "block";

        await audio.play();

        status.textContent = "Playing AI voice response.";

        audio.onended = () => {
            status.textContent = "AI response finished.";
        };

    } catch (error) {

        status.textContent =
            "Voice output error: " + error.message;

    }

}


// ==========================================
// SEPARATE TEXT TO SPEECH PAGE
// ==========================================

async function generateSpeech() {

    const text = document.getElementById("voice-text").value.trim();

    const resultBox = document.getElementById("voice-result");

    if (!text) {
        resultBox.textContent = "Please enter some text.";
        return;
    }

    resultBox.textContent = "Generating audio...";

    try {

        const response = await fetch(
            `${API_BASE}/speech/speak`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    text: text
                })
            }
        );

        if (!response.ok) {

            let errorMessage = "Audio generation failed.";

            try {
                const error = await response.json();
                errorMessage = error.detail || errorMessage;
            } catch {}

            throw new Error(errorMessage);

        }

        const audioBlob = await response.blob();

        const audioUrl = URL.createObjectURL(audioBlob);

        resultBox.innerHTML = "";

        const audio = document.createElement("audio");

        audio.controls = true;
        audio.src = audioUrl;
        audio.style.display = "block";

        resultBox.appendChild(audio);

        await audio.play();

    } catch (error) {

        resultBox.textContent = error.message;

    }

}


// ==========================================
// CHAT ENTER KEY
// ==========================================

document.getElementById("chat-message").addEventListener(
    "keydown",
    event => {

        if (event.key === "Enter") {
            event.preventDefault();
            sendMessage();
        }

    }
);


// ==========================================
// BACKEND CONNECTION CHECK
// ==========================================

async function checkBackend() {

    const status = document.querySelector(".header-status");

    try {

        const response = await fetch(`${API_BASE}/`);

        if (!response.ok) {
            throw new Error("Backend unavailable");
        }

        status.innerHTML = `
            <span class="pulse-dot"></span>
            System operational
        `;

    } catch {

        status.textContent = "Backend disconnected";

    }

}

checkBackend();
