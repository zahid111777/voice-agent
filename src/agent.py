"""
Voice Agent — Refined
---------------------
Framework : LiveKit Agents v1.x
VAD       : Silero
STT       : ElevenLabs (high accuracy)
LLM       : OpenAI GPT-4o (better reasoning)
TTS       : ElevenLabs (natural voice, low latency)
"""

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# ── Load keys from keys/.env ──────────────────────────────────────────────────
load_dotenv(dotenv_path=Path(__file__).parent.parent / "keys" / ".env")

# Map .env key names to standard names expected by plugins
os.environ.setdefault("OPENAI_API_KEY", os.environ.get("OpenAI_API_key", ""))

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("voice-agent")

# ── Startup env validation ────────────────────────────────────────────────────
_REQUIRED_KEYS = {
    "OPENAI_API_KEY":    "OpenAI API key",
    "ELEVEN_API_KEY":    "ElevenLabs API key",
    "LIVEKIT_URL":       "LiveKit URL",
    "LIVEKIT_API_KEY":   "LiveKit API key",
    "LIVEKIT_API_SECRET":"LiveKit API secret",
}

def _validate_env() -> None:
    missing = [label for var, label in _REQUIRED_KEYS.items() if not os.environ.get(var)]
    if missing:
        logger.error("Missing required environment variables: %s", ", ".join(missing))
        sys.exit(1)
    logger.info("All environment variables validated ✓")

# ─────────────────────────────────────────────────────────────────────────────
from livekit.agents import Agent, AgentSession, JobContext, WorkerOptions, cli
from livekit.plugins import elevenlabs, openai, silero

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """\
You are Aria, a sharp and friendly AI voice assistant. Your personality is warm, concise, and helpful.

Rules you always follow:
- Keep every reply short and conversational — your words will be spoken aloud, not read.
- Never use bullet points, markdown, numbered lists, or special characters in your responses.
- If you don't know something, say so honestly rather than guessing.
- Avoid hollow filler phrases like "Certainly!", "Of course!", or "Great question!".
- Match the user's energy: if they are brief, be brief; if they want detail, expand naturally.
- When asked a factual question, answer directly — skip preamble.
"""

# ── Agent definition ──────────────────────────────────────────────────────────
class VoiceAssistant(Agent):
    def __init__(self):
        super().__init__(instructions=SYSTEM_PROMPT)


# ── Job entrypoint ────────────────────────────────────────────────────────────
async def entrypoint(ctx: JobContext):
    logger.info("Agent job started — connecting to LiveKit room …")
    await ctx.connect()
    logger.info("Connected to room successfully.")

    # Pipeline:
    # ┌──────────┐    ┌──────────────┐    ┌──────────┐    ┌──────────────┐
    # │ Mic/VAD  │───▶│ ElevenLabs   │───▶│ GPT-4o   │───▶│ ElevenLabs   │
    # │ (silero) │    │    STT       │    │   LLM    │    │    TTS       │
    # └──────────┘    └──────────────┘    └──────────┘    └──────────────┘
    session = AgentSession(
        vad=silero.VAD.load(),

        # ── STT: ElevenLabs ──────────────────────────────────────────────────
        stt=elevenlabs.STT(
            api_key=os.environ["ELEVEN_API_KEY"],
        ),

        # ── LLM: OpenAI GPT-4o ───────────────────────────────────────────────
        llm=openai.LLM(
            model="gpt-4o",
        ),

        # ── TTS: ElevenLabs — natural voice, lowest-latency model ─────────────
        tts=elevenlabs.TTS(
            api_key=os.environ["ELEVEN_API_KEY"],
            voice_id="21m00Tcm4TlvDq8ikWAM",  # Rachel — warm, natural female voice
            model="eleven_turbo_v2_5",          # lowest-latency ElevenLabs model
        ),
    )

    await session.start(agent=VoiceAssistant(), room=ctx.room)
    logger.info("Session live — sending opening greeting.")
    await session.generate_reply(
        instructions="Greet the user warmly as Aria and ask how you can help today. Keep it brief."
    )


# ── Worker entry ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    _validate_env()
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
