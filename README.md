# Voice Agent — Aria

A real-time AI voice assistant built on **LiveKit Agents**, using ElevenLabs for speech-to-text and text-to-speech, OpenAI GPT-4o as the language model, and Silero for voice activity detection.

## Pipeline

```
Microphone → Silero VAD → ElevenLabs STT → GPT-4o LLM → ElevenLabs TTS → Speaker
```

## Project Structure

```
voice agent/
├── keys/
│   └── .env          # API keys (never committed)
├── src/
│   ├── agent.py      # Main agent entrypoint
│   └── requirements.txt
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.10+
- A [LiveKit](https://livekit.io/) cloud project (or self-hosted server)
- API keys for OpenAI, ElevenLabs, and LiveKit

## Setup

**1. Clone the repo and create a virtual environment**

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
```

**2. Install dependencies**

```bash
pip install -r src/requirements.txt
```

**3. Configure environment variables**

Create the file `keys/.env` with the following content:

```env
OpenAI_API_key="your-openai-api-key"
ELEVEN_API_KEY="your-elevenlabs-api-key"
LIVEKIT_URL=wss://your-livekit-url.livekit.cloud
LIVEKIT_API_KEY=your-livekit-api-key
LIVEKIT_API_SECRET=your-livekit-api-secret
```

> `keys/.env` is listed in `.gitignore` and will never be pushed to GitHub.

## Running the Agent

```bash
python src/agent.py dev
```

The agent connects to your LiveKit room and greets users as **Aria**.

## Configuration

| Setting | Location | Default |
|---|---|---|
| LLM model | `src/agent.py` | `gpt-4o` |
| TTS voice | `src/agent.py` | Rachel (`21m00Tcm4TlvDq8ikWAM`) |
| TTS model | `src/agent.py` | `eleven_turbo_v2_5` |
| System prompt | `src/agent.py` | `SYSTEM_PROMPT` constant |

## Tech Stack

| Component | Technology |
|---|---|
| Agent framework | LiveKit Agents v1.x |
| Voice activity detection | Silero VAD |
| Speech-to-text | ElevenLabs STT |
| Language model | OpenAI GPT-4o |
| Text-to-speech | ElevenLabs TTS |
