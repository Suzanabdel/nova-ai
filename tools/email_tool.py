import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from typing import Optional
from agno.tools import Toolkit

load_dotenv()


class EmailTool(Toolkit):
    """Gmail email sending tool for Nova"""
    
    def __init__(self):
        super().__init__(name="email_tool", tools=[self.send_email])
        self.sender_email = os.getenv("EMAIL_ADDRESS")
        self.sender_password = os.getenv("EMAIL_PASSWORD")
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587

    def send_email(self, recipient_email: str, subject: str, body: str) -> str:
        """
        Use this tool to send a professional email via Gmail.
        
        Args:
            recipient_email: The email address to send to
            subject: The email subject line
            body: The email message content
            
        Returns:
            A success or error message
        """
        print(f"📤 Attempting to send email to {recipient_email}")
        print(f"📌 Subject: {subject}")
        
        try:
            if not self.sender_email or not self.sender_password:
                return "❌ Email credentials not configured. Please set EMAIL_ADDRESS and EMAIL_PASSWORD in .env file."
            
            # Create email
            msg = MIMEMultipart()
            msg["From"] = self.sender_email
            msg["To"] = recipient_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            print("✅ Email sent successfully.")
            return f"✅ Email successfully sent to {recipient_email} with subject '{subject}'."
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return f"❌ Error sending email: {e}"

