import os
import re
import json
import requests
import fitz  # PyMuPDF
from bs4 import BeautifulSoup
from difflib import get_close_matches
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools
from tools.speech_to_text_v2 import SpeechToTextTool
from tools.email_tool import EmailTool  # ✅ Email sender tool


# =========================================================
# Helper Functions
# =========================================================
def detect_summarize_intent(prompt: str) -> bool:
    """Detect whether user wants a summary."""
    variants = ["summarize", "summarise", "summary", "sumrize", "sum"]
    words = re.findall(r"\b\w+\b", prompt.lower())
    return any(get_close_matches(w, variants, n=1, cutoff=0.75) for w in words)


class WebPageSummaryTool:
    """Fetches and summarizes webpage text content."""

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
    """Reads and summarizes PDF documents."""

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
# System Message
# =========================================================
sys_message = """
You are Nova — a warm, emotionally intelligent AI assistant and personal helper.
Style:
- Friendly, conversational, and natural.
- Always reply in the same language the user used.
- Capable of summarizing, shopping, sending emails, and reasoning.

Special Skills:
- Summarize webpages and PDFs.
- Transcribe and understand voice.
- Search and compare online products.
- **Write and send professional emails automatically using the send_email tool.**
- When the user asks to send an email, use the send_email tool with these parameters:
  * recipient_email: the email address to send to
  * subject: a professional subject line
  * body: the email message content
- Never sound robotic or overly formal.
"""


# =========================================================
# MyAgent Class
# =========================================================
class MyAgent:
    def __init__(self):
        load_dotenv()

        self.memory = []
        self.current_language = "en"
        self.email_tool = EmailTool()

        gemini_model = Gemini(
            id="gemini-2.5-flash",
            temperature=0.3,
            api_key=os.getenv("GOOGLE_API_KEY"),
        )

        tools = [
            DuckDuckGoTools(),
            WebPageSummaryTool(),
            PDFSummaryTool(),
            SpeechToTextTool(),
            EmailTool(),  # ✅ Include email tool as Toolkit
        ]

        self.agent = Agent(model=gemini_model, system_message=sys_message, tools=tools)

    # --------------------------
    # MAIN PROMPT HANDLER
    # --------------------------
    def run_prompt(self, prompt: str, detected_language: str = None) -> str:
        prompt = prompt.strip()

        # Track spoken language
        if detected_language:
            self.current_language = detected_language

        # ✅ Detect PDF file path
        pdf_match = re.search(r"(\S+\.pdf)", prompt.lower())
        if pdf_match:
            file_path = pdf_match.group(1)
            tool = PDFSummaryTool()
            pdf_text = tool.run(file_path)
            prompt = f"Summarize this PDF:\n\n{pdf_text}"

        # ✅ Detect webpage URL
        url_match = re.search(r"(https?://\S+)", prompt)
        if url_match:
            url = url_match.group(1)
            tool = WebPageSummaryTool()
            web_text = tool.run(url)
            prompt = f"Summarize this webpage:\n\n{web_text}"

        # ✅ Detect summarization intent
        if detect_summarize_intent(prompt):
            prompt = f"Summarize the following clearly and concisely:\n\n{prompt}"

        # Run through Gemini with tools
        result = self.agent.run(prompt)
        reply = result.content.strip() if hasattr(result, "content") else str(result)

        # Save to memory
        self.memory.append({"role": "user", "content": prompt})
        self.memory.append({"role": "assistant", "content": reply})

        return reply

    # --------------------------
    # EMAIL HANDLING
    # --------------------------
    def _handle_email_intent(self, prompt: str) -> str:
        """
        Detects and processes email sending requests.
        Generates a professional email and sends it.
        """
        email_tool = self.email_tool

        # Extract name after “to”
        recipient_match = re.search(r"\bto\s+([A-Za-z0-9_.+-]+@[A-Za-z0-9.-]+\.[A-Za-z]+|\w+)", prompt, re.IGNORECASE)
        recipient_value = recipient_match.group(1) if recipient_match else "Recipient"

        # Detect if it's an email address or name
        if "@" in recipient_value:
            recipient_email = recipient_value
            recipient_name = recipient_value.split("@")[0]
        else:
            recipient_name = recipient_value
            recipient_email = f"{recipient_name.lower()}@example.com"

        # Ask Gemini to generate an email draft
        email_prompt = f"""
        Write a short, professional email to {recipient_name}.
        The user said: "{prompt}".
        Include a realistic subject and polite tone.
        Respond ONLY in JSON with keys "subject" and "body".
        """

        result = self.agent.run(email_prompt)
        raw_content = result.content.strip() if hasattr(result, "content") else str(result)

        # Extract JSON safely
        try:
            json_match = re.search(r"\{.*\}", raw_content, re.DOTALL)
            json_text = json_match.group(0) if json_match else raw_content
            email_data = json.loads(json_text)
            subject = email_data.get("subject", "No Subject")
            body = email_data.get("body", "")
        except Exception as e:
            print("⚠️ JSON parse failed:", e)
            subject = "Professional Email"
            body = raw_content

        # ✅ Send email
        send_result = email_tool.run(recipient_email, subject, body)

        # ✅ Return confirmation
        return (
            f"{send_result}\n\n"
            f"📧 To: {recipient_email}\n"
            f"📌 Subject: {subject}\n\n"
            f"{body}"
        )
