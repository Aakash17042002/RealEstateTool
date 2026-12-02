const urlInput = document.getElementById("urlInput");
const processBtn = document.getElementById("processBtn");
const processStatus = document.getElementById("processStatus");

const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const chatMessages = document.getElementById("chatMessages");

// Helper: Escape HTML to prevent unsafe content injection
function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, function (char) {
    const entities = {
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#039;",
    };

    return entities[char];
  });
}

// Helper: Scroll chat to the latest message
function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Helper: Add a message to the chat
function addMessage(content, sender, sources = null) {
  const welcomeMessage = chatMessages.querySelector(".welcome-message");

  if (welcomeMessage) {
    welcomeMessage.remove();
  }

  const messageDiv = document.createElement("div");

  messageDiv.className =
    sender === "user" ? "message user-message" : "message ai-message";

  const label = sender === "user" ? "You" : "EstateAI";

  const contentDiv = document.createElement("div");
  contentDiv.className = "message-content";

  // Display basic Markdown bold formatting safely
  const escapedContent = escapeHTML(content);

  contentDiv.innerHTML = escapedContent.replace(
    /\*\*(.*?)\*\*/g,
    "<strong>$1</strong>",
  );

  const labelDiv = document.createElement("div");
  labelDiv.className = "message-label";
  labelDiv.textContent = label;

  messageDiv.appendChild(labelDiv);
  messageDiv.appendChild(contentDiv);

  // Display source links
  if (sources) {
    const sourceDiv = document.createElement("div");
    sourceDiv.className = "sources";

    const heading = document.createElement("strong");
    heading.textContent = "Sources";

    sourceDiv.appendChild(heading);

    const sourceList = String(sources)
      .split(",")
      .map((source) => source.trim())
      .filter(Boolean);

    sourceList.forEach((source) => {
      try {
        const url = new URL(source);

        if (!["http:", "https:"].includes(url.protocol)) {
          return;
        }

        const link = document.createElement("a");

        link.href = url.href;
        link.textContent = source;
        link.target = "_blank";
        link.rel = "noopener noreferrer";

        sourceDiv.appendChild(link);
      } catch (error) {
        // Ignore invalid source URLs
      }
    });

    if (sourceDiv.querySelector("a")) {
      messageDiv.appendChild(sourceDiv);
    }
  }

  chatMessages.appendChild(messageDiv);

  scrollToBottom();
}

// Helper: Show loading message
function showLoading() {
  const loadingDiv = document.createElement("div");

  loadingDiv.className = "loading-message";
  loadingDiv.id = "loadingMessage";
  loadingDiv.textContent = "EstateAI is thinking...";

  chatMessages.appendChild(loadingDiv);

  scrollToBottom();
}

// Helper: Remove loading message
function removeLoading() {
  const loadingDiv = document.getElementById("loadingMessage");

  if (loadingDiv) {
    loadingDiv.remove();
  }
}

// PROCESS WEBSITES
processBtn.addEventListener("click", async function () {
  const urls = urlInput.value
    .split(/\r?\n/)
    .map((url) => url.trim())
    .filter(Boolean);

  if (urls.length === 0) {
    processStatus.textContent = "Please enter at least one URL.";
    processStatus.className = "process-status error";

    return;
  }

  processBtn.disabled = true;
  processBtn.textContent = "Processing...";

  processStatus.textContent =
    "Loading websites and creating embeddings. Please wait...";

  processStatus.className = "process-status";

  try {
    const response = await fetch("/process-urls", {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        urls: urls,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to process websites.");
    }

    processStatus.textContent = data.status
      ? data.status.join(" ")
      : data.message;

    processStatus.className = "process-status success";
  } catch (error) {
    processStatus.textContent = error.message;
    processStatus.className = "process-status error";
  } finally {
    processBtn.disabled = false;
    processBtn.textContent = "Process Websites";
  }
});

// ASK AI QUESTION
async function askQuestion() {
  const query = questionInput.value.trim();

  if (!query) {
    return;
  }

  // Display user question
  addMessage(query, "user");

  questionInput.value = "";

  sendBtn.disabled = true;
  sendBtn.textContent = "Thinking...";

  showLoading();

  try {
    const response = await fetch("/ask", {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        query: query,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to generate an answer.");
    }

    removeLoading();

    addMessage(data.answer, "ai", data.sources);
  } catch (error) {
    removeLoading();

    addMessage("Sorry, something went wrong: " + error.message, "ai");
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = "Send ➤";

    questionInput.focus();
  }
}

// Send button
sendBtn.addEventListener("click", askQuestion);

// Enter key to send question
questionInput.addEventListener("keydown", function (event) {
  if (event.key === "Enter") {
    askQuestion();
  }
});

// Suggested questions
document.querySelectorAll(".suggestion-btn").forEach((button) => {
  button.addEventListener("click", function () {
    questionInput.value = this.dataset.question;

    askQuestion();
  });
});
