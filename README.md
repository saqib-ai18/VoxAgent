# VoxAgent

A browser-based, voice-powered AI assistant that listens to your voice, understands your request, executes tools when needed, and responds with streaming text and speech.

## Features

- **Speech Recognition:** Converts microphone audio into text using Faster Whisper.
- **GPU Acceleration:** Uses NVIDIA CUDA for speech recognition.
- **LLM Integration:** Uses Groq API with `openai/gpt-oss-20b`.
- **AI Tool Calling:** Allows the LLM to invoke Python tools, currently including a calculator.
- **Streaming Responses:** Displays AI responses progressively as they are generated.
- **Voice Responses:** Uses the browser's Web Speech API to speak responses.
- **Web Interface:** Built with React, TypeScript, and Vite.
- **Backend API:** Built with FastAPI.

## Architecture

```text
Browser Microphone
       |
       v
React + TypeScript
       |
       v
FastAPI Backend
       |
       v
Faster Whisper (CUDA)
       |
       v
Groq LLM
       |
       +---- Calculator Tool (Python)
       |
       v
Streaming AI Response
       |
       v
Browser SpeechSynthesis
```

## Tech Stack

**Backend**
- Python 3.11
- FastAPI
- Uvicorn
- Faster Whisper
- OpenAI Python SDK
- Groq API
- Python AST for safe calculator evaluation

**Frontend**
- React
- TypeScript
- Vite
- Web Speech API

**AI and Infrastructure**
- NVIDIA CUDA
- Groq `openai/gpt-oss-20b`

## Project Structure

```text
VoxAgent/
|
|-- backend/
|   |-- app/
|       |-- main.py
|       |-- speech.py
|       |-- llm.py
|       |-- tools.py
|
|-- frontend/
|   |-- src/
|   |-- package.json
|
|-- tests/
|-- .env
|-- .gitignore
|-- requirements.txt
|-- README.md
```

## Prerequisites

- Python 3.11
- Node.js and npm
- NVIDIA GPU with a compatible CUDA environment for the current speech recognition configuration
- Groq API key

**Note:** The current Faster Whisper implementation is configured for CUDA and FP16. CPU-only execution requires changing the model configuration.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/saqib-ai18/VoxAgent.git
cd VoxAgent
```

### 2. Create a Python virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your `.env` file or expose your API key.

### 5. Install frontend dependencies

```powershell
cd frontend
npm install
```

## Running the Application

Start the backend:

```powershell
cd VoxAgent
.venv\Scripts\Activate.ps1
python -m uvicorn backend.app.main:app --reload --reload-dir backend
```

Start the frontend in another terminal:

```powershell
cd VoxAgent\frontend
npm run dev
```

Open the frontend at:

```text
http://localhost:5173
```

Backend API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend health |
| POST | `/transcribe` | Converts uploaded audio into text |
| POST | `/chat` | Generates an AI response |
| POST | `/chat/stream` | Streams an AI response |

## Running Tests

From the project root:

```powershell
python -m unittest discover -s tests -v
```

## Future Improvements

- Conversation context and memory
- Additional AI tools
- Improved error handling
- Deployment and production configuration

## Author

**Mohammed Saqib**

GitHub: [saqib-ai18](https://github.com/saqib-ai18)