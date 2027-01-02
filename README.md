# VoxAgent

A browser-based, voice-powered AI assistant that listens to your voice, understands your requests, executes tools through the Model Context Protocol (MCP), and responds with streaming text and speech.

## Features

- **Speech Recognition:** Converts microphone audio into text using Faster Whisper.
- **GPU Acceleration:** Uses NVIDIA CUDA for GPU-accelerated speech recognition.
- **LLM Integration:** Uses Groq API with `openai/gpt-oss-20b`.
- **MCP Integration:** Uses the Model Context Protocol (MCP) for structured communication between the LLM and external tools.
- **AI Tool Calling:** Allows the LLM to discover and execute tools through an MCP client-server architecture.
- **Calculator Tool:** Evaluates mathematical expressions using a restricted Python AST-based evaluator.
- **Weather Tool:** Retrieves current weather information for a specified city using the Open-Meteo API.
- **Time Tool:** Retrieves the current date and time for a specified IANA timezone.
- **Streaming Responses:** Displays AI responses progressively as they are generated.
- **Voice Responses:** Uses the browser's Web Speech API to speak AI responses.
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
       +---- Faster Whisper (CUDA)
       |          |
       |          v
       |      Transcribed Text
       |          |
       v          v
       Groq LLM (GPT-OSS-20B)
                |
                v
             MCP Client
                |
                v
             MCP Server
                |
        +-------+-------+
        |       |       |
        v       v       v
    Calculator Weather  Time
      Tool     Tool     Tool
        |       |       |
        v       v       v
    Python   Open-Meteo ZoneInfo
     AST       API     Timezones
                |
                v
          Tool Results
                |
                v
          Groq LLM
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
- MCP Python SDK
- Python AST for safe calculator evaluation
- Python `zoneinfo` for timezone handling

**Frontend**
- React
- TypeScript
- Vite
- Web Speech API

**AI and Infrastructure**
- Groq API
- `openai/gpt-oss-20b`
- NVIDIA CUDA
- Open-Meteo Weather API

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
|       |-- mcp_server.py
|
|-- frontend/
|   |-- src/
|   |-- package.json
|
|-- tests/
|   |-- test_llm.py
|   |-- test_mcp_server.py
|   |-- test_tools.py
|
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

```powershell
git clone https://github.com/saqib-ai18/VoxAgent.git
cd VoxAgent
```

### 2. Create a Python virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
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

### Start the backend

From the project root:

```powershell
cd VoxAgent
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.app.main:app --reload --reload-dir backend
```

The backend starts at:

```text
http://127.0.0.1:8000
```

The MCP server is launched automatically by the backend during application startup.

### Start the frontend

Open another terminal:

```powershell
cd VoxAgent\frontend
npm run dev
```

Open the application at:

```text
http://localhost:5173
```

Backend API documentation:

```text
http://127.0.0.1:8000/docs
```

## Available MCP Tools

| Tool | Description |
|---|---|
| `calculate_expression` | Safely evaluates mathematical expressions. |
| `get_weather` | Retrieves current weather conditions for a city. |
| `get_time` | Retrieves the current date and time for an IANA timezone. |

The LLM determines when a tool is needed, requests its execution through the MCP client, and uses the returned result to generate a response.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend health. |
| POST | `/transcribe` | Converts uploaded audio into text. |
| POST | `/chat` | Generates an AI response. |
| POST | `/chat/stream` | Streams an AI response. |

## Running Tests

The project uses Python's built-in `unittest` framework.

From the project root:

```powershell
python -m unittest discover -s tests -v
```

The test suite covers:
- Mathematical expression evaluation.
- Weather and timezone functionality.
- MCP tool registration and execution.
- LLM tool-calling behavior.
- Streaming and non-streaming responses.

## Future Improvements

- PDF document upload and Retrieval-Augmented Generation (RAG).
- Conversation context and memory.
- Additional integrations and AI tools.
- Improved error handling.
- Deployment and production configuration.

## Author

**Mohammed Saqib**

GitHub: [saqib-ai18](https://github.com/saqib-ai18)