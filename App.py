

import os
from flask import Flask, render_template_string, request, jsonify
from google import genai

# Secure Gemini API connection
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key is missing!")

client = genai.Client(api_key=API_KEY)
MODEL = "gemini-3.5-flash-lite"

chat = client.chats.create(model=MODEL)

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Tani's AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: #212121;
    color: #ececec;
    font-family: Arial, sans-serif;
    display: flex;
    height: 100vh;
}

/* Sidebar */
.sidebar {
    width: 260px;
    background: #171717;
    padding: 20px;
    display: flex;
    flex-direction: column;
}

.logo {
    font-size: 21px;
    font-weight: bold;
    margin-bottom: 30px;
}

.new-chat {
    padding: 13px;
    border: 1px solid #444;
    background: transparent;
    color: white;
    border-radius: 10px;
    cursor: pointer;
    text-align: left;
}

.new-chat:hover {
    background: #303030;
}

.creator {
    margin-top: auto;
    color: #999;
    font-size: 12px;
}

/* Main area */
.main {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
}

.header {
    padding: 20px;
    font-size: 18px;
    font-weight: bold;
    border-bottom: 1px solid #333;
}

.messages {
    flex: 1;
    overflow-y: auto;
    padding: 30px 15%;
}

.welcome {
    text-align: center;
    margin-top: 15vh;
}

.welcome h1 {
    font-size: 32px;
}

.message {
    padding: 15px 20px;
    margin: 15px 0;
    border-radius: 15px;
    line-height: 1.6;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.user {
    background: #303030;
    margin-left: 15%;
}

.ai {
    background: #252525;
    margin-right: 15%;
}

/* Input */
.input-area {
    padding: 20px;
    display: flex;
    justify-content: center;
}

.input-box {
    width: 75%;
    display: flex;
    background: #303030;
    border: 1px solid #555;
    border-radius: 25px;
    padding: 8px;
}

input {
    flex: 1;
    min-width: 0;
    background: transparent;
    border: none;
    outline: none;
    color: white;
    padding: 12px;
    font-size: 15px;
}

.send {
    background: white;
    color: black;
    border: none;
    border-radius: 50%;
    width: 42px;
    height: 42px;
    cursor: pointer;
    font-size: 18px;
}

.send:disabled {
    opacity: 0.5;
}

@media (max-width: 700px) {
    .sidebar {
        width: 75px;
        padding: 10px;
    }

    .logo {
        font-size: 12px;
    }

    .new-chat {
        font-size: 11px;
        padding: 9px 5px;
    }

    .creator {
        display: none;
    }

    .messages {
        padding: 20px;
    }

    .input-box {
        width: 100%;
    }

    .welcome h1 {
        font-size: 24px;
    }
}
</style>
</head>

<body>

<div class="sidebar">
    <div class="logo">🤖 Tani's AI</div>

    <button class="new-chat" onclick="newChat()">
        ＋ New Chat
    </button>

    <div class="creator">
        Created by Mr Taneesh Reddy
    </div>
</div>

<div class="main">

    <div class="header">Tani's AI</div>

    <div class="messages" id="messages">
        <div class="welcome" id="welcome">
            <h1>How can I help you today?</h1>
            <p>Ask Tani anything! ✨</p>
        </div>
    </div>

    <div class="input-area">
        <div class="input-box">

            <input
                id="message"
                placeholder="Message Tani's AI..."
                onkeydown="if(event.key==='Enter') sendMessage()"
            >

            <button
                class="send"
                id="send"
                onclick="sendMessage()"
            >↑</button>

        </div>
    </div>

</div>

<script>
async function sendMessage() {

    const input = document.getElementById("message");
    const messages = document.getElementById("messages");
    const send = document.getElementById("send");

    const message = input.value.trim();

    if (!message || send.disabled) return;

    const welcome = document.getElementById("welcome");

    if (welcome) welcome.remove();

    const userBubble = document.createElement("div");
    userBubble.className = "message user";
    userBubble.textContent = message;

    messages.appendChild(userBubble);

    input.value = "";
    send.disabled = true;

    const aiBubble = document.createElement("div");
    aiBubble.className = "message ai";
    aiBubble.textContent = "Tani is thinking...";

    messages.appendChild(aiBubble);

    messages.scrollTop = messages.scrollHeight;

    try {

        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Request failed");
        }

        aiBubble.textContent = data.reply;

    } catch (error) {

        aiBubble.textContent =
            "Sorry! Something went wrong: " + error.message;

    }

    send.disabled = false;
    input.focus();
    messages.scrollTop = messages.scrollHeight;
}

async function newChat() {

    try {

        const response = await fetch("/new_chat", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Could not start a new chat");
        }

        document.getElementById("messages").innerHTML = `
            <div class="welcome" id="welcome">
                <h1>How can I help you today?</h1>
                <p>Ask Tani anything! ✨</p>
            </div>
        `;

    } catch (error) {
        alert(error.message);
    }
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat_route():

    global chat

    try:
        message = request.json.get("message", "").strip()

        if not message:
            return jsonify({"error": "Please type a message."}), 400

        response = chat.send_message(message)

        return jsonify({"reply": response.text})

    except Exception:
        app.logger.exception("Chat request failed")
        return jsonify({
            "error": "Tani couldn't respond. Please try again."
        }), 500


@app.route("/new_chat", methods=["POST"])
def new_chat():

    global chat

    try:
        chat = client.chats.create(model=MODEL)
        return jsonify({"success": True})

    except Exception:
        app.logger.exception("New chat failed")
        return jsonify({"error": "Could not start a new chat"}), 500


if __name__ == "__main__":
    app.run(debug=False)
