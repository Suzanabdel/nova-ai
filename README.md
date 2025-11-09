# Nova AI Assistant 🤖✨

Nova is a warm, intelligent, emotionally aware AI assistant with email capabilities, voice transcription, web summarization, and shopping assistance.

## Features 🚀

- **🎤 Voice Recognition**: Transcribe audio and detect language automatically
- **📧 Email Sending**: Compose and send professional emails via Gmail
- **🌐 Web Summarization**: Extract and summarize content from any webpage
- **📄 PDF Processing**: Read and summarize PDF documents
- **🛍️ Shopping Assistant**: Search and compare products
- **🌍 Multi-language Support**: Responds in the same language you use
- **💬 Natural Conversation**: Friendly, empathetic, human-like responses

## Tech Stack 🛠️

- **Backend**: Python, Flask
- **AI Model**: Google Gemini 2.5 Flash (via Agno framework)
- **Frontend**: Flutter (Web/Mobile)
- **Email**: SMTP (Gmail)
- **Search**: DuckDuckGo

## Installation 📦

### Prerequisites
- Python 3.8+
- Flutter SDK (for mobile app)
- Gmail account with App Password

### Backend Setup

1. Clone the repository:
```bash
git clone https://github.com/Suzanabdel/nova-ai.git
cd nova-ai
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_google_api_key
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
```

5. Run the Flask server:
```bash
python app.py
```

The server will start on `http://localhost:5000`

### Flutter App Setup

1. Navigate to the Flutter project:
```bash
cd "flutter ai/nova_flutter"
```

2. Get dependencies:
```bash
flutter pub get
```

3. Run the app:
```bash
flutter run -d chrome  # For web
flutter run            # For mobile
```

## Usage 💡

### Sending Emails
```
"send an email to john@example.com saying I'll be late to the meeting"
"compose an email to test@example.com with subject 'Hello' and say hi"
```

### Summarizing Content
```
"summarize https://example.com/article"
"summarize document.pdf"
```

### Voice Input
```
Use the microphone button to speak your request in any language
```

### Shopping
```
"find laptops on Amazon under $1000"
"show me the best headphones"
```

## API Endpoints 🔌

### POST `/chat`
Send a message to Nova and get a response.

**Request:**
```json
{
  "message": "send an email to test@example.com saying hello"
}
```

**Response:**
```json
{
  "reply": "✅ Email successfully sent to test@example.com..."
}
```

## Project Structure 📁

```
nova-ai/
├── agent.py                 # Standalone agent implementation
├── app.py                   # Flask server
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (create this)
├── tools/
│   ├── email_tool.py        # Email sending functionality
│   ├── speech_to_text_v2.py # Voice transcription
│   └── ...
└── flutter ai/
    └── nova_flutter/        # Flutter mobile/web app
        ├── lib/
        │   └── main.dart    # Main Flutter app
        └── ...
```

## Configuration ⚙️

### Gmail App Password Setup
1. Go to your Google Account settings
2. Enable 2-Factor Authentication
3. Generate an App Password for "Mail"
4. Use this password in your `.env` file

### Google API Key
1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Create a new API key
3. Add it to your `.env` file

## Contributing 🤝

Contributions are welcome! Please feel free to submit a Pull Request.

## License 📄

This project is open source and available under the MIT License.

## Author ✍️

Created by Suzanabdel

## Acknowledgments 🙏

- Google Gemini AI
- Agno Framework
- Flutter Community
- Open Source Contributors

---

⭐ If you find this project helpful, please give it a star!
