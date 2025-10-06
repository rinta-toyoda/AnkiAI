"""
Text-to-speech tool using Google Cloud Text-to-Speech API.

This module provides text-to-speech functionality for generating audio
from flashcard content using Google Cloud services.
"""

from typing import Callable, Optional

from agents import function_tool
from agents.tool import FunctionTool
from google.api_core.exceptions import GoogleAPIError
from google.cloud import texttospeech_v1
from pydantic import BaseModel, Field, field_validator


class TextToSpeechParam(BaseModel):
    """Parameters for text-to-speech conversion."""

    text: str = Field(
        ..., description="Text to convert to speech", min_length=1
    )

    @field_validator("text")
    @classmethod
    def validate_text(cls, v: str) -> str:
        """Ensure text is not empty or whitespace only."""
        if not v.strip():
            raise ValueError("Text cannot be empty or whitespace only")
        return v


class TextToSpeechTool:
    """Google Cloud Text-to-Speech client wrapper."""

    def __init__(
        self,
        client: texttospeech_v1.TextToSpeechClient,
        audio_encoding: int = texttospeech_v1.AudioEncoding.MP3,
    ) -> None:
        """
        Initialize the TTS client with settings.

        Args:
            client: Google Cloud TTS client instance
            audio_encoding: Audio encoding format (default: MP3)
        """
        self.client = client
        self.audio_encoding = audio_encoding

    def create_tool(
        self,
        language_code: str,
        voice_name: Optional[str] = None,
        speaking_rate: float = 1.0,
        pitch: float = 0.0,
    ) -> FunctionTool:
        """
        Create a text-to-speech conversion function with voice settings.

        Args:
            language_code: BCP-47 language code (e.g., "en-US", "ja-JP")
            voice_name: Specific voice name (e.g., "en-US-Neural2-A")
            speaking_rate: Speech speed (0.25 to 4.0, default: 1.0)
            pitch: Voice pitch (-20.0 to 20.0, default: 0.0)

        Returns:
            FunctionTool that converts text to audio bytes

        Raises:
            ValueError: If parameters are invalid
        """
        # Validate parameters
        if not language_code or len(language_code) < 2:
            raise ValueError(f"Invalid language code: {language_code}")
        if not (0.25 <= speaking_rate <= 4.0):
            raise ValueError(
                f"Speaking rate must be 0.25-4.0, got {speaking_rate}"
            )
        if not (-20.0 <= pitch <= 20.0):
            raise ValueError(f"Pitch must be -20.0 to 20.0, got {pitch}")

        @function_tool(
            description_override=f"Convert text to speech using Google Cloud TTS ({language_code})"
        )
        def text_to_speech(text: str) -> bytes:
            """
            Convert text to speech using Google Cloud TTS.

            Args:
                text: Text to convert to speech

            Returns:
                Audio content as bytes (MP3 format)

            Raises:
                ValueError: If text is invalid
                RuntimeError: If TTS API call fails
            """
            # Validate input
            if not text or not text.strip():
                raise ValueError("Text cannot be empty or whitespace only")

            try:
                # Construct request with dictionary parameters
                # (preferred by protobuf)
                request = texttospeech_v1.SynthesizeSpeechRequest(
                    input={"text": text},
                    voice={
                        "language_code": language_code,
                        "name": voice_name,
                    },
                    audio_config={
                        "audio_encoding": self.audio_encoding,
                        "speaking_rate": speaking_rate,
                        "pitch": pitch,
                    },
                )

                # Make API call
                response = self.client.synthesize_speech(request=request)

                # Return audio content (property, not method)
                return response.audio_content

            except GoogleAPIError as e:
                raise RuntimeError(
                    f"Google Cloud TTS API error: {str(e)}"
                ) from e
            except Exception as e:
                raise RuntimeError(
                    f"Unexpected error during text-to-speech "
                    f"conversion: {str(e)}"
                ) from e

        return text_to_speech

# if __name__ == "__main__":
#     """
#     Simple test script to verify text-to-speech functionality.
#
#     Note: The @function_tool decorator returns a FunctionTool object which is meant
#     to be used within the agents framework. For simple testing, we call the API directly.
#     """
#     import json
#     import os
#     import tempfile
#     from pathlib import Path
#
#     from dotenv import load_dotenv
#     from google.cloud import texttospeech_v1
#
#     # Load environment variables
#     env_path = Path(__file__).parent.parent.parent / ".env"
#     if env_path.exists():
#         load_dotenv(env_path)
#
#     # Handle inline JSON credentials
#     creds = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
#     if creds and creds.strip().startswith("{"):
#         with tempfile.NamedTemporaryFile(
#             mode="w", suffix=".json", delete=False
#         ) as f:
#             json.dump(json.loads(creds), f)
#             os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = f.name
#
#     # Create client (uses GOOGLE_APPLICATION_CREDENTIALS env var)
#     client = texttospeech_v1.TextToSpeechClient()
#
#     # Test directly with the API
#     sample_text = "Greetings. My name is Ajla"
#     tool = TextToSpeechTool(client)  # Just to verify init works
#     created = tool.create_tool("en-US", "en-US-Neural2-A")
#
#     sample_text = created(sample_text)  # Just to verify callable works
#
#     # Save to file
#     with open("output.mp3", "wb") as f:
#         f.write(sample_text)
#
#     print(f"Success! Generated {len(sample_text)} bytes")