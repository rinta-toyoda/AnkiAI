"""
Dependency injection container for AnkiAI backend.

This module provides centralized dependency management using FastAPI's
dependency injection system with proper lifecycle management.
"""
import json
from functools import lru_cache
from typing import Annotated
from fastapi import Depends
from google.cloud import texttospeech_v1

from app.core.config import Settings, settings
from app.tools.text_to_speech import TextToSpeechTool


# Settings dependency (singleton)
@lru_cache()
def get_settings() -> Settings:
    """Get application settings (cached singleton)."""
    return settings


# Text-to-Speech Tool dependency
def get_tts_tool(
    app_settings: Annotated[Settings, Depends(get_settings)]
) -> TextToSpeechTool:
    """
    Get Text-to-Speech tool instance.

    This creates a new instance for each request, but the Google Cloud client
    inside will be lazy-loaded and reused within the same instance.
    """
    client = texttospeech_v1.TextToSpeechClient(
        credentials=json.loads(app_settings.GOOGLE_APPLICATION_CREDENTIALS)
    )
    return TextToSpeechTool(client)


# Type aliases for easier imports
SettingsDep = Annotated[Settings, Depends(get_settings)]
TTSToolDep = Annotated[TextToSpeechTool, Depends(get_tts_tool)]