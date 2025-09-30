"""
Text-to-speech tool using Google Cloud Text-to-Speech API.

This module provides text-to-speech functionality for generating audio
from flashcard content using Google Cloud services.
"""

from typing import Callable
from google.cloud import texttospeech_v1
from pydantic import BaseModel, Field


class TextToSpeechParam(BaseModel):
    text: str = Field(..., description="Text to convert to speech")


class TextToSpeechTool:
    """Google Cloud Text-to-Speech client wrapper."""

    def __init__(self, client: texttospeech_v1.TextToSpeechClient) -> None:
        """Initialize the TTS client with settings."""
        self.client = client

    def search_tool(self, language_code: str) -> Callable:
        """Return the text-to-speech function."""
        @function_tool(pydantic_schema=TextToSpeechParam, description="Search Google Cloud Text-to-Speech API")
        def text_to_speech(text: str) -> bytes:
            """Convert text to speech using Google Cloud TTS."""
            input = texttospeech_v1.SynthesisInput()
            input.text = text

            voice = texttospeech_v1.VoiceSelectionParams()
            voice.language_code = language_code

            audio_config = texttospeech_v1.AudioConfig()
            audio_config.audio_encoding = texttospeech_v1.AudioEncoding.MP3
            request = texttospeech_v1.SynthesizeSpeechRequest(
                input=input,
                voice=voice,
                audio_config=audio_config
            )
            response = self.client.synthesize_speech(request=request)
            return response.audio_content()

        return text_to_speech