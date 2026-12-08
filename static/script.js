document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chat-form");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");
    const chatMessages = document.getElementById("chat-messages");
    const errorBanner = document.getElementById("error-banner");
    const errorText = document.getElementById("error-text");
    const closeErrorBtn = document.getElementById("close-error");
    const newChatBtn = document.getElementById("new-chat-btn");
    const mobileResetBtn = document.getElementById("mobile-reset-btn");
    const promptChips = document.querySelectorAll(".prompt-chip");

    // Generate unique session ID per browser session
    let sessionId = "session_" + Math.random().toString(36).substring(2, 11);
    let conversationHistory = [];

    function showError(message) {
        errorText.textContent = message;
        errorBanner.classList.remove("hidden");
    }

    function hideError() {
        errorBanner.classList.add("hidden");
    }

    closeErrorBtn.addEventListener("click", hideError);

    function getCurrentTime() {
        return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    }

    // Lightweight safe formatter for bold text and bullet lists
    function formatMessageText(text) {
        const escaped = text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");

        const boldFormatted = escaped.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
        const lines = boldFormatted.split("\n");
        let html = "";
        let inList = false;

        lines.forEach((line) => {
            const trimmed = line.trim();
            if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
                if (!inList) {
                    html += "<ul>";
                    inList = true;
                }
                html += `<li>${trimmed.substring(2)}</li>`;
            } else {
                if (inList) {
                    html += "</ul>";
                    inList = false;
                }
                if (trimmed.length > 0) {
                    html += `<p>${trimmed}</p>`;
                }
            }
        });

        if (inList) html += "</ul>";
        return html || `<p>${boldFormatted}</p>`;
    }

    function appendMessage(role, text) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `message ${role === "user" ? "user-message" : "assistant-message"}`;

        const avatar = document.createElement("div");
        avatar.className = "avatar";
        avatar.textContent = role === "user" ? "YOU" : "AI";

        const bubble = document.createElement("div");
        bubble.className = "bubble";
        bubble.innerHTML = `${formatMessageText(text)}<span class="timestamp">${getCurrentTime()}</span>`;

        msgDiv.appendChild(avatar);
        msgDiv.appendChild(bubble);
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showTypingIndicator() {
        const typingDiv = document.createElement("div");
        typingDiv.id = "typing-indicator";
        typingDiv.className = "message assistant-message";
        typingDiv.innerHTML = `
            <div class="avatar">AI</div>
            <div class="bubble">
                <div class="typing-indicator">
                    <span></span><span></span><span></span>
                </div>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function removeTypingIndicator() {
        const indicator = document.getElementById("typing-indicator");
        if (indicator) indicator.remove();
    }

    async function sendMessage(messageText) {
        const cleanText = messageText.trim();
        if (!cleanText) {
            showError("Please type a message before sending.");
            return;
        }

        hideError();
        appendMessage("user", cleanText);
        userInput.value = "";
        userInput.style.height = "auto";
        sendBtn.disabled = true;
        showTypingIndicator();

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    message: cleanText,
                    session_id: sessionId,
                    history: conversationHistory
                })
            });

            const data = await response.json();
            removeTypingIndicator();

            if (!response.ok) {
                throw new Error(data.detail || "Failed to connect to AI support service.");
            }

            appendMessage("assistant", data.reply);
            conversationHistory.push({ role: "user", content: cleanText });
            conversationHistory.push({ role: "assistant", content: data.reply });

        } catch (err) {
            removeTypingIndicator();
            showError(err.message);
        } finally {
            sendBtn.disabled = false;
            userInput.focus();
        }
    }

    async function resetConversation() {
        hideError();
        conversationHistory = [];
        try {
            await fetch("/api/reset", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ session_id: sessionId })
            });
        } catch (_) {}

        sessionId = "session_" + Math.random().toString(36).substring(2, 11);
        chatMessages.innerHTML = `
            <div class="message assistant-message">
                <div class="avatar">AI</div>
                <div class="bubble">
                    <p>Conversation history cleared. How else can <strong>AuraTech Support</strong> assist you today?</p>
                    <span class="timestamp">${getCurrentTime()}</span>
                </div>
            </div>
        `;
    }

    chatForm.addEventListener("submit", (e) => {
        e.preventDefault();
        sendMessage(userInput.value);
    });

    // Send on Enter, newline on Shift+Enter
    userInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendMessage(userInput.value);
        }
    });

    // Auto-resize textarea
    userInput.addEventListener("input", () => {
        userInput.style.height = "auto";
        userInput.style.height = Math.min(userInput.scrollHeight, 120) + "px";
    });

    promptChips.forEach((chip) => {
        chip.addEventListener("click", () => {
            const prompt = chip.getAttribute("data-prompt");
            sendMessage(prompt);
        });
    });

    newChatBtn.addEventListener("click", resetConversation);
    mobileResetBtn.addEventListener("click", resetConversation);
});
