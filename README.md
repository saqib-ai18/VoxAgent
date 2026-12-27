# VoxAgent 🎙️

**An AI-powered voice assistant built with React, FastAPI, Whisper, and NVIDIA Nemotron.**

VoxAgent converts spoken questions into text, processes them using a Large Language Model (LLM), and displays intelligent responses through a web interface.

The goal is to build a lightweight, extensible voice assistant that can eventually support tool calling, conversational memory, and natural voice responses.

## ✨ Features

- 🎤 **Voice Input:** Record audio directly through the browser microphone.
- 📝 **Speech-to-Text:** Transcribe voice recordings using Faster Whisper.
- 🧠 **AI Intelligence:** Generate responses using NVIDIA Nemotron through NVIDIA NIM.
- ⚡ **FastAPI Backend:** Handle audio transcription and AI response generation.
- 💻 **Interactive UI:** React-based interface for voice interactions.
- 🔊 **Text-to-Speech:** Local TTS module using pyttsx3 (integration in progress).

## 🛠️ Tech Stack

| Category           | Technology              |
| ------------------ | ----------------------- |
| Frontend           | React, TypeScript, Vite |
| Backend            | Python, FastAPI         |
| Speech Recognition | Faster Whisper          |
| LLM                | NVIDIA Nemotron         |
| LLM API            | NVIDIA NIM              |
| Text-to-Speech     | pyttsx3                 |
| HTTP Client        | OpenAI Python SDK       |

## 🏗️ Architecture

```text
User
 │
 ▼
React Frontend
 │
 ▼
Browser Microphone
 │
 ▼
FastAPI Backend
 │
 ▼
Faster Whisper
(Speech-to-Text)
 │
 ▼
NVIDIA Nemotron
(LLM Processing)
 │
 ▼
AI-Generated Response
 │
 ▼
React Frontend
```

## 📂 Project Structure

```text
VoxAgent/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── recorder.py
│       ├── speech.py
│       ├── voice.py
│       ├── llm.py
│       └── tts.py
│
├── frontend/
│   └── src/
│       ├── App.tsx
│       ├── App.css
│       ├── index.css
│       └── main.tsx
│
├── .gitignore
├── README.md
└── requirements.txt
```

## ⚙️ Getting Started

### Prerequisites

- Python 3.11+
- Node.js and npm
- NVIDIA API key

### 1. Clone the Repository

```bash
git clone https://github.com/saqib-ai18/VoxAgent.git
cd VoxAgent
```

### 2. Backend Setup

Create and activate a virtual environment:

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Set your NVIDIA API key:

```powershell
$env:NVIDIA_API_KEY="your_api_key"
```

Start the backend:

```powershell
python -m uvicorn backend.app.main:app --reload --reload-dir backend
```

Backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend runs at:

`http://localhost:5173`

## 🔐 Environment Variables

| Variable         | Description                           |
| ---------------- | ------------------------------------- |
| `NVIDIA_API_KEY` | API key required to access NVIDIA NIM |

Get an API key from [NVIDIA Developer](https://build.nvidia.com/).

**Security:** Never commit API keys or `.env` files to GitHub.

## 🚀 Future Improvements

- [ ] Integrate Text-to-Speech into the web interface.
- [ ] Implement conversational memory.
- [ ] Add tool calling and external API integrations.
- [ ] Support real-time audio streaming.
- [ ] Implement voice activity detection.
- [ ] Add interruption handling.
- [ ] Improve response latency and error handling.

## 🎯 Project Goal

VoxAgent is being developed as a practical exploration of voice-based AI systems, combining speech recognition, LLM reasoning, backend APIs, and frontend development into one application.

The long-term goal is to evolve it into an extensible AI voice agent capable of understanding natural language, interacting with external tools, and responding naturally.

## 👨‍💻 Author

**Mohammed Saqib**

- GitHub: [@saqib-ai18](https://github.com/saqib-ai18)
- Portfolio: [saqib-portfolio-psi.vercel.app](https://saqib-portfolio-psi.vercel.app)
