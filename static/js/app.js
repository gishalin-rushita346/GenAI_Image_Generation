const promptInput = document.getElementById("prompt");
const charCount = document.getElementById("charCount");
const generateBtn = document.getElementById("generateBtn");
const buttonText = document.getElementById("buttonText");
const errorBox = document.getElementById("errorBox");
const emptyState = document.getElementById("emptyState");
const loadingState = document.getElementById("loadingState");
const resultImage = document.getElementById("resultImage");
const downloadBtn = document.getElementById("downloadBtn");
const resultCaption = document.getElementById("resultCaption");
const apiStatus = document.getElementById("apiStatus");

promptInput.addEventListener("input", () => {
  charCount.textContent = `${promptInput.value.length} / 1000`;
});

document.getElementById("clearBtn").addEventListener("click", () => {
  promptInput.value = "";
  charCount.textContent = "0 / 1000";
  promptInput.focus();
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    promptInput.value = chip.dataset.prompt;
    charCount.textContent = `${promptInput.value.length} / 1000`;
    promptInput.focus();
  });
});

async function checkStatus() {
  try {
    const response = await fetch("/api/health");
    const data = await response.json();
    apiStatus.textContent = data.configured ? "AI engine ready" : "Add API credentials";
    if (!data.configured) document.querySelector(".status-dot").style.background = "#fbbf24";
  } catch {
    apiStatus.textContent = "Backend unavailable";
    document.querySelector(".status-dot").style.background = "#f87171";
  }
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.style.display = "block";
}

generateBtn.addEventListener("click", async () => {
  const prompt = promptInput.value.trim();
  errorBox.style.display = "none";

  if (!prompt) {
    showError("Please describe the image you want to create.");
    promptInput.focus();
    return;
  }

  generateBtn.disabled = true;
  buttonText.textContent = "Creating your image...";
  emptyState.hidden = true;
  resultImage.hidden = true;
  loadingState.hidden = false;
  resultCaption.textContent = "Generating your artwork...";
  downloadBtn.classList.add("disabled");

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt })
    });
    const data = await response.json();

    if (!response.ok) throw new Error(data.error || "Image generation failed.");

    resultImage.src = data.image_url;
    resultImage.onload = () => {
      loadingState.hidden = true;
      resultImage.hidden = false;
    };
    resultCaption.textContent = "Your latest creation is ready";
    downloadBtn.classList.remove("disabled");
  } catch (error) {
    loadingState.hidden = true;
    if (!resultImage.src || resultImage.hidden) emptyState.hidden = false;
    showError(error.message);
    resultCaption.textContent = "Generation unsuccessful";
  } finally {
    generateBtn.disabled = false;
    buttonText.textContent = "Generate image";
  }
});

checkStatus();
