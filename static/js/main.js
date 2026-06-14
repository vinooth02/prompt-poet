// main.js
// Handles:
//  - Webcam start and periodic emotion detection
//  - Capture still image from camera for emotion detection
//  - Emotion detection from uploaded image
//  - Sending data to Flask to generate poems
//  - Displaying main + variant poems
//  - Text-to-speech with ON/OFF toggle
//  - Download poem as PDF via backend

let videoStream = null;
let emotionIntervalId = null;
let latestEmotion = "neutral";
let latestEmotionConfidence = 0.8;
let currentRecommendedPoem = "";
let currentPoemTitle = "";
let ttsEnabled = false; // controlled by the Voice switch

document.addEventListener("DOMContentLoaded", () => {
    const startButton = document.getElementById("startButton");
    const videoCard = document.getElementById("videoCard");
    const formCard = document.getElementById("formCard");
    const poemCard = document.getElementById("poemCard");
    const resetButton = document.getElementById("resetButton");
    const poemForm = document.getElementById("poemForm");
    const statusMessage = document.getElementById("statusMessage");
    const imageUpload = document.getElementById("imageUpload");
    const readPoemBtn = document.getElementById("readPoemBtn");
    const ttsToggle = document.getElementById("ttsToggle");
    const captureButton = document.getElementById("captureButton");
    const downloadPdfBtn = document.getElementById("downloadPdfBtn");

    // Start button – enable webcam
    startButton.addEventListener("click", async () => {
        startButton.disabled = true;
        startButton.textContent = "Starting...";

        try {
            await startCamera();
            videoCard.style.display = "block";
            formCard.style.display = "block";
            poemCard.style.display = "none";
            startButton.textContent = "Camera Started";
        } catch (err) {
            console.error("Error starting camera:", err);
            alert("Could not start camera. Please check your permissions and try again.");
            startButton.disabled = false;
            startButton.textContent = "Start Emotion-Based Poem";
        }
    });

    // Submit form – generate poem
    poemForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        statusMessage.textContent = "Generating your poem...";
        statusMessage.style.color = "#e5e7eb";

        const payload = collectFormData();

        try {
            const response = await fetch("/generate_poem", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(payload),
            });

            if (!response.ok) {
                throw new Error("Server error: " + response.status);
            }

            const result = await response.json();
            displayPoem(result);
            statusMessage.textContent = "Poem generated successfully!";
            statusMessage.style.color = "#16a34a";
        } catch (err) {
            console.error("Error generating poem:", err);
            statusMessage.textContent = "Something went wrong while generating the poem.";
            statusMessage.style.color = "#b91c1c";
        }
    });

    // Reset button – clear poem and form but keep camera
    resetButton.addEventListener("click", () => {
        poemForm.reset();
        statusMessage.textContent = "";
        document.getElementById("poemCard").style.display = "none";
        currentRecommendedPoem = "";
        currentPoemTitle = "";
        window.speechSynthesis.cancel();
    });

    // Image upload – detect emotion from image
    imageUpload.addEventListener("change", handleImageUpload);

    // Capture from camera – take still image and detect emotion
    captureButton.addEventListener("click", captureFromCamera);

    // Voice ON/OFF toggle
    ttsToggle.addEventListener("change", () => {
        ttsEnabled = ttsToggle.checked;
        if (!ttsEnabled) {
            window.speechSynthesis.cancel();
        }
    });

    // Read poem button
    readPoemBtn.addEventListener("click", () => {
        if (!currentRecommendedPoem) return;

        if (!ttsEnabled) {
            alert("Turn on the Voice switch to hear the poem.");
            return;
        }

        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(currentRecommendedPoem);
        utterance.lang = "en-US";
        window.speechSynthesis.speak(utterance);
    });

    // NEW: Download PDF button
    downloadPdfBtn.addEventListener("click", async () => {
        if (!currentRecommendedPoem) {
            alert("Generate a poem first, then you can download it as PDF.");
            return;
        }

        try {
            const response = await fetch("/download_pdf", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    title: currentPoemTitle || "Your Poem",
                    poem: currentRecommendedPoem,
                }),
            });

            if (!response.ok) {
                throw new Error("Failed to download PDF: " + response.status);
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = (currentPoemTitle || "poem") + ".pdf";
            document.body.appendChild(a);
            a.click();
            a.remove();
            window.URL.revokeObjectURL(url);
        } catch (err) {
            console.error("Error downloading PDF:", err);
            alert("Could not download PDF. Please try again.");
        }
    });
});

async function startCamera() {
    const video = document.getElementById("video");

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error("getUserMedia is not supported in this browser.");
    }

    videoStream = await navigator.mediaDevices.getUserMedia({ video: true });
    video.srcObject = videoStream;

    await new Promise((resolve) => {
        video.onloadedmetadata = () => {
            video.play();
            resolve();
        };
    });

    // Start emotion detection loop from webcam frames (optional continuous mode)
    if (emotionIntervalId !== null) {
        clearInterval(emotionIntervalId);
    }
    emotionIntervalId = setInterval(detectEmotionFromFrame, 2000);
}

// =============================
// Emotion detection (video – continuous)
// =============================

function detectEmotionFromFrame() {
    const video = document.getElementById("video");
    const canvas = document.getElementById("emotionCanvas");

    if (!video || video.readyState < 2) {
        return;
    }

    const width = canvas.width;
    const height = canvas.height;
    const ctx = canvas.getContext("2d");

    ctx.drawImage(video, 0, 0, width, height);
    const frame = ctx.getImageData(0, 0, width, height);

    const { emotion, confidence, avgBrightness, avgRedDelta } = inferEmotionFromImageData(frame);
    latestEmotion = emotion;
    latestEmotionConfidence = confidence;

    console.log("Webcam emotion:", emotion, "brightness:", avgBrightness.toFixed(1), "redDelta:", avgRedDelta.toFixed(1));

    updateEmotionBadge(emotion);
}

// =============================
// Capture from camera once
// =============================

function captureFromCamera() {
    const video = document.getElementById("video");
    const canvas = document.getElementById("emotionCanvas");

    if (!video || video.readyState < 2) {
        alert("Camera not ready yet. Please wait a moment after starting the camera.");
        return;
    }

    const width = canvas.width;
    const height = canvas.height;
    const ctx = canvas.getContext("2d");

    ctx.drawImage(video, 0, 0, width, height);

    const frame = ctx.getImageData(0, 0, width, height);
    const { emotion, confidence, avgBrightness, avgRedDelta } = inferEmotionFromImageData(frame);
    latestEmotion = emotion;
    latestEmotionConfidence = confidence;

    console.log("Captured emotion:", emotion, "brightness:", avgBrightness.toFixed(1), "redDelta:", avgRedDelta.toFixed(1));

    updateEmotionBadge(emotion);

    // Show captured frame as preview (reuse same img as upload)
    const preview = document.getElementById("imagePreview");
    preview.src = canvas.toDataURL("image/png");
    preview.style.display = "block";
}

// =============================
// Emotion detection (uploaded image)
// =============================

function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => {
        const img = new Image();
        img.onload = () => {
            const canvas = document.getElementById("emotionCanvas");
            const ctx = canvas.getContext("2d");
            const width = canvas.width;
            const height = canvas.height;

            ctx.clearRect(0, 0, width, height);

            const ratio = Math.min(width / img.width, height / img.height);
            const drawWidth = img.width * ratio;
            const drawHeight = img.height * ratio;
            const dx = (width - drawWidth) / 2;
            const dy = (height - drawHeight) / 2;
            ctx.drawImage(img, dx, dy, drawWidth, drawHeight);

            const frame = ctx.getImageData(0, 0, width, height);
            const { emotion, confidence, avgBrightness, avgRedDelta } = inferEmotionFromImageData(frame);
            latestEmotion = emotion;
            latestEmotionConfidence = confidence;

            console.log("Image emotion:", emotion, "brightness:", avgBrightness.toFixed(1), "redDelta:", avgRedDelta.toFixed(1));

            updateEmotionBadge(emotion);

            const preview = document.getElementById("imagePreview");
            preview.src = reader.result;
            preview.style.display = "block";
        };
        img.src = reader.result;
    };
    reader.readAsDataURL(file);
}

// =============================
// Heuristic emotion function
// =============================

function inferEmotionFromImageData(imageData) {
    const data = imageData.data;
    let brightnessSum = 0;
    let redDeltaSum = 0;
    const sampleStep = 4 * 12; // sample every 12th pixel

    for (let i = 0; i < data.length; i += sampleStep) {
        const r = data[i];
        const g = data[i + 1];
        const b = data[i + 2];
        const brightness = (r + g + b) / 3;
        brightnessSum += brightness;

        const redDelta = r - (g + b) / 2;
        redDeltaSum += redDelta;
    }

    const numSamples = data.length / sampleStep;
    const avgBrightness = brightnessSum / numSamples;
    const avgRedDelta = redDeltaSum / numSamples;

    // Looser, more varied rules:
    let emotion = "neutral";
    let confidence = 0.7;

    if (avgBrightness >= 190) {
        emotion = "happy";
        confidence = 0.9;
    } else if (avgBrightness >= 155) {
        emotion = "surprised";
        confidence = 0.85;
    } else if (avgBrightness >= 110) {
        if (avgRedDelta >= 15) {
            emotion = "angry";
            confidence = 0.85;
        } else {
            emotion = "neutral";
            confidence = 0.7;
        }
    } else if (avgBrightness >= 80) {
        if (avgRedDelta >= 10) {
            emotion = "crying";
            confidence = 0.85;
        } else {
            emotion = "sad";
            confidence = 0.8;
        }
    } else {
        emotion = "crying";
        confidence = 0.9;
    }

    return { emotion, confidence, avgBrightness, avgRedDelta };
}

// =============================
// UI helpers
// =============================

function updateEmotionBadge(emotion) {
    const badge = document.getElementById("emotionBadge");
    badge.textContent = capitalize(emotion);

    badge.classList.remove("happy", "sad", "neutral", "angry", "surprised", "crying");

    if (emotion === "happy") {
        badge.classList.add("happy");
    } else if (emotion === "sad") {
        badge.classList.add("sad");
    } else if (emotion === "angry") {
        badge.classList.add("angry");
    } else if (emotion === "surprised") {
        badge.classList.add("surprised");
    } else if (emotion === "crying") {
        badge.classList.add("crying");
    } else {
        badge.classList.add("neutral");
    }
}

function collectFormData() {
    const topic = document.getElementById("topic").value;
    const recipient = document.getElementById("recipient").value;
    const desiredFeel = document.getElementById("desiredFeel").value;
    const length = document.getElementById("length").value;
    const extraNotes = document.getElementById("extraNotes").value;

    return {
        topic: topic,
        recipient: recipient,
        desired_feel: desiredFeel,
        length: length,
        extra_notes: extraNotes,
        emotion_label: latestEmotion,
        emotion_confidence: latestEmotionConfidence,
    };
}

function displayPoem(result) {
    const poemCard = document.getElementById("poemCard");
    const poemTitle = document.getElementById("poemTitle");
    const poemText = document.getElementById("poemText");
    const poemMeta = document.getElementById("poemMeta");
    const variantsContainer = document.getElementById("variants");
    const variantsSection = document.getElementById("variantsContainer");

    currentPoemTitle = result.title || "Recommended Poem";
    poemTitle.textContent = currentPoemTitle;
    poemText.textContent = result.poem || "";
    currentRecommendedPoem = result.poem || "";

    const style = result.style || "unknown style";
    const tone = result.tone || "unknown tone";
    const length = result.length || "medium";
    poemMeta.textContent = `Tone: ${tone} | Style: ${style} | Length: ${length}`;

    variantsContainer.innerHTML = "";

    if (Array.isArray(result.variants) && result.variants.length > 0) {
        variantsSection.style.display = "block";

        result.variants.forEach((variant, index) => {
            const wrapper = document.createElement("div");
            wrapper.className = "variant";

            const title = document.createElement("div");
            title.className = "variant-title";
            title.textContent = `Option ${index + 1}: ${variant.title}`;

            const pre = document.createElement("pre");
            pre.className = "variant-pre";
            pre.textContent = variant.poem;

            wrapper.appendChild(title);
            wrapper.appendChild(pre);
            variantsContainer.appendChild(wrapper);
        });
    } else {
        variantsSection.style.display = "none";
    }

    poemCard.style.display = "block";
}

function capitalize(str) {
    if (!str) return "";
    return str.charAt(0).toUpperCase() + str.slice(1);
}
