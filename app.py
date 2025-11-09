import os
import re
import json
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools
import fitz  # PyMuPDF
from difflib import get_close_matches
from tools.speech_to_text_v2 import SpeechToTextTool
from tools.email_tool import EmailTool  # ✅ Import email tool

# =========================================================
# 1️⃣ LOAD ENVIRONMENT VARIABLES
# =========================================================
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "nova_verify_token")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")

# =========================================================
# 2️⃣ DEFINE HELPER TOOLS
# =========================================================

def detect_summarize_intent(prompt: str) -> bool:
    variants = ["summarize", "summarise", "summary", "sumrize", "sum"]
    words = re.findall(r"\b\w+\b", prompt.lower())
    return any(get_close_matches(w, variants, n=1, cutoff=0.75) for w in words)


class WebPageSummaryTool:
    name = "summarize_webpage"
    description = "Fetches and summarizes text content from a webpage when a URL is given."

    def run(self, url: str) -> str:
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            paragraphs = [p.get_text() for p in soup.find_all("p")]
            content = " ".join(paragraphs[:80])
            if not content.strip():
                return "No readable text found on the webpage."
            return f"Here is the content extracted from {url}:\n\n{content}"
        except Exception as e:
            return f"Error fetching webpage: {e}"


class PDFSummaryTool:
    name = "summarize_pdf"
    description = "Reads and summarizes PDF documents when a file path is provided."

    def run(self, file_path: str) -> str:
        try:
            if not os.path.exists(file_path):
                return f"Error: File '{file_path}' does not exist."
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            if not text.strip():
                return "No readable text found in the PDF."
            if len(text) > 12000:
                text = text[:12000] + "\n\n...(text trimmed)..."
            return f"Here is the content extracted from the PDF:\n\n{text}"
        except Exception as e:
            return f"Error reading PDF: {e}"

# =========================================================
# 3️⃣ NOVA AI SYSTEM MESSAGE & AGENT
# =========================================================
sys_message = """
You are Nova — a warm, intelligent, emotionally aware AI assistant and personal shopping helper.
- Friendly, empathetic, conversational.
- Helps summarize, search, and answer tasks.
- Supports speech-to-text and reasoning.
- Never robotic — speak like a caring human.
- IMPORTANT: When the user speaks or writes in a language other than English, 
  you MUST respond in the SAME language they used. Detect the language and reply accordingly.
- Support ALL languages including but not limited to: Spanish, French, German, Arabic, 
  Chinese, Japanese, Korean, Hindi, Portuguese, Russian, Italian, and many more.

Email Capabilities:
- You CAN send emails using the send_email tool.
- When users ask to send an email, use the send_email tool with:
  * recipient_email: the email address to send to
  * subject: a professional subject line
  * body: the email message content
- Generate professional, friendly email content based on the user's request.

Shopping Assistant:
- When users ask to "show", "find", or "search" for products on platforms like Toters, Amazon, etc., 
  use the smart_shopping_search tool to find and display products.
- Present product results in a clear, organized format with names, prices, and links.
- Help users make informed shopping decisions.
"""

class MyAgent:
    def __init__(self):
        self.memory = []
        self.current_language = "en"  # Track current conversation language
        gemini_model = Gemini(
            id="gemini-2.5-flash",
            temperature=0.2,
            api_key=GOOGLE_API_KEY,
        )
        tools = [
            DuckDuckGoTools(), 
            WebPageSummaryTool(), 
            PDFSummaryTool(), 
            SpeechToTextTool(),
            EmailTool()  # ✅ Add email tool as Toolkit
        ]
        self.agent = Agent(model=gemini_model, system_message=sys_message, tools=tools)

    def run_prompt(self, prompt: str, detected_language: str = None) -> str:
        prompt = prompt.strip()
        
        # Update language context if provided
        if detected_language:
            self.current_language = detected_language
            
        pdf_match = re.search(r"(\S+\.pdf)", prompt.lower())
        if pdf_match:
            file_path = pdf_match.group(1)
            tool = PDFSummaryTool()
            pdf_text = tool.run(file_path)
            prompt = f"Summarize this PDF:\n\n{pdf_text}"

        url_match = re.search(r"(https?://\S+)", prompt)
        if url_match:
            url = url_match.group(1)
            tool = WebPageSummaryTool()
            web_text = tool.run(url)
            prompt = f"Summarize this webpage:\n\n{web_text}"

        if detect_summarize_intent(prompt):
            prompt = f"Summarize the following clearly and concisely:\n\n{prompt}"

        result = self.agent.run(prompt)
        reply = result.content.strip() if hasattr(result, "content") else str(result)
        self.memory.append({"role": "user", "content": prompt})
        self.memory.append({"role": "assistant", "content": reply})
        return reply

# =========================================================
# 4️⃣ FLASK APP SETUP
# =========================================================
app = Flask(__name__)
CORS(app)
nova = MyAgent()

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message", "")
    if not message.strip():
        return jsonify({"error": "Empty message"}), 400
    reply = nova.run_prompt(message)
    return jsonify({"reply": reply})

@app.route("/voice", methods=["POST"])
def voice():
    """Handle voice audio files and convert to text, then get AI response"""
    try:
        if 'audio' not in request.files:
            return jsonify({"error": "No audio file provided"}), 400
        
        audio_file = request.files['audio']
        
        # Save temporarily
        temp_path = f"temp_audio_{os.urandom(8).hex()}.m4a"
        audio_file.save(temp_path)
        
        # Use speech-to-text tool
        speech_tool = SpeechToTextTool()
        transcription = speech_tool.run(temp_path)
        
        # Get detected language
        detected_language = speech_tool.get_detected_language()
        print(f"🌍 Detected language: {detected_language}")
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        # Check if transcription was successful
        if transcription.startswith("Error"):
            return jsonify({"error": transcription}), 500
        
        # Get AI reply for the transcribed text with language context
        reply = nova.run_prompt(transcription, detected_language)
        
        return jsonify({
            "transcription": transcription,
            "reply": reply,
            "detected_language": detected_language
        })
        
    except Exception as e:
        return jsonify({"error": f"Error processing voice: {str(e)}"}), 500

# =========================================================
# 5️⃣ WHATSAPP INTEGRATION
# =========================================================

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    # Verify webhook
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            print("✅ Webhook verified successfully!")
            return challenge
        else:
            return "Verification failed", 403

    # Handle incoming messages
    if request.method == "POST":
        data = request.get_json()
        print("📩 Received message:", data)

        try:
            changes = data["entry"][0]["changes"][0]["value"]
            if "messages" in changes:
                message = changes["messages"][0]
                sender = message["from"]
                text = message["text"]["body"]

                print(f"💬 Message from {sender}: {text}")

                # Run through AI
                reply = nova.run_prompt(text)

                # Send back
                send_whatsapp_message(sender, reply)

        except Exception as e:
            print("❌ Error processing message:", e)

        return "EVENT_RECEIVED", 200


def send_whatsapp_message(phone_number, text):
    url = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": phone_number,
        "type": "text",
        "text": {"body": text}
    }
    response = requests.post(url, headers=headers, json=payload)
    print("📤 WhatsApp reply status:", response.status_code, response.text)


# =========================================================
# 6️⃣ RUN SERVER
# =========================================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
