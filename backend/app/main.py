import os
import sys
import tempfile
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from mcp import Client, StdioServerParameters
from pydantic import BaseModel, Field

from backend.app.llm import LLMService
from backend.app.speech import SpeechToText


BASE_DIR = Path(__file__).resolve().parents[2]


@asynccontextmanager
async def lifespan(app: FastAPI):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "backend.app.mcp_server"],
        cwd=str(BASE_DIR),
    )

    async with Client(server_params) as mcp_client:
        llm_service = LLMService(mcp_client)
        await llm_service.initialize()

        app.state.llm_service = llm_service

        yield


app = FastAPI(
    title="VoxAgent",
    description="A real-time voice-powered AI assistant",
    version="0.1.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


speech_service = SpeechToText()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "app": "VoxAgent"}


@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):

    content_type = (file.content_type or "").split(";")[0].strip().lower()

    if content_type not in ("audio/webm", "audio/wav", "audio/x-wav"):
        raise HTTPException(status_code=415, detail="Unsupported audio format")

    suffix = ".webm" if content_type == "audio/webm" else ".wav"

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(await file.read())
            temp_path = temp_file.name

        start_time = time.perf_counter()
        transcription = speech_service.transcribe(temp_path)

        print(
            f"Transcription time: "
            f"{time.perf_counter() - start_time:.2f} seconds"
        )

        return {"text": transcription}

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Audio transcription failed",
        ) from exc

    finally:
        if "temp_path" in locals() and os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/chat")
async def chat(request: ChatRequest, http_request: Request):

    if not request.message.strip():
        raise HTTPException(status_code=422, detail="Message cannot be empty")

    try:
        start_time = time.perf_counter()

        response = await http_request.app.state.llm_service.generate_response(
            request.message
        )

        print(
            f"LLM response time: "
            f"{time.perf_counter() - start_time:.2f} seconds"
        )

        return {"response": response}

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="AI response generation failed",
        ) from exc


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest, http_request: Request):

    if not request.message.strip():
        raise HTTPException(
            status_code=422,
            detail="Message cannot be empty",
        )

    return StreamingResponse(
        http_request.app.state.llm_service.stream_response(request.message),
        media_type="text/plain",
    )