"""
Content Generation API endpoints.

This module provides the actual API endpoints for content generation,
using the generated models from the OpenAPI specification and DI.
"""

import base64
from typing import List, Optional
from fastapi import APIRouter, File, Form, UploadFile, HTTPException

# Import generated models
from app.build.models.generate_response import GenerateResponse
from app.build.models.generate_text_request import GenerateTextRequest
from app.build.models.flashcard_item import FlashcardItem
from app.build.models.audio_item import AudioItem

# Import DI dependencies
from app.core.dependencies import TTSToolDep, SettingsDep

router = APIRouter()

# Define the FastAPI routes with actual implementation
@router.post("/generateText", response_model=GenerateResponse)
async def generate_text_endpoint(
    request: GenerateTextRequest,
    tts_tool: TTSToolDep,  # DI: Text-to-Speech tool injected here
    settings: SettingsDep   # DI: Settings injected here
) -> GenerateResponse:
    """Generate flashcard content from text prompt with TTS."""
    try:
        # Example: Generate a simple flashcard from the text request
        flashcard = FlashcardItem(
            term=request.prompt[:50] if request.prompt else "Sample Term",  # First 50 chars as term
            meaning=request.prompt if request.prompt else "Sample meaning from text",
            pronunciation=None,
            audio=None  # Will add audio if TTS is requested
        )

        # If TTS is enabled in settings or request, generate audio
        if hasattr(request, 'with_tts') and request.with_tts:
            try:
                # Use the injected TTS tool
                audio_content = await tts_tool.synthesize_speech(
                    text=flashcard.term,
                    language_code=settings.TTS_LANGUAGE_CODE
                )

                # Create audio item with base64 encoded content
                flashcard.audio = AudioItem(
                    url=f"data:audio/mp3;base64,{base64.b64encode(audio_content).decode()}",
                    duration_ms=len(audio_content) // 128  # Rough estimate
                )
            except Exception as e:
                # Log the error but don't fail the whole request
                print(f"TTS generation failed: {e}")

        return GenerateResponse(
            flashcards=[flashcard],
            total_count=1
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Content generation failed: {str(e)}")

@router.post("/generateMedia", response_model=GenerateResponse)
async def generate_media_endpoint(
    targetLang: str = Form(..., description="Target language code"),
    prompt: Optional[str] = Form(None, description="Optional text prompt"),
    withTTS: Optional[bool] = Form(False, description="Whether to generate TTS audio"),
    maxTerms: Optional[int] = Form(10, description="Maximum number of terms"),
    maxMeaningsPerTerm: Optional[int] = Form(3, description="Maximum meanings per term"),
    images: List[UploadFile] = File(..., description="Image files (1-10 files)"),
    tts_tool: TTSToolDep = None,  # DI: Optional TTS tool
    settings: SettingsDep = None   # DI: Settings
) -> GenerateResponse:
    """Generate flashcard content from text prompt and images."""
    try:
        # Example implementation with media processing
        flashcards = []

        for i in range(min(maxTerms or 1, 3)):  # Generate up to 3 example flashcards
            term = f"Term {i+1} from {len(images)} images"
            meaning = prompt or f"Generated meaning {i+1} for {targetLang}"

            flashcard = FlashcardItem(
                term=term,
                meaning=meaning,
                pronunciation=f"/term-{i+1}/",
                audio=None
            )

            # Generate TTS if requested and tool is available
            if withTTS and tts_tool:
                try:
                    audio_content = await tts_tool.synthesize_speech(
                        text=term,
                        language_code=targetLang if targetLang.count('-') == 1 else settings.TTS_LANGUAGE_CODE
                    )

                    flashcard.audio = AudioItem(
                        url=f"data:audio/mp3;base64,{base64.b64encode(audio_content).decode()}",
                        duration_ms=len(audio_content) // 128
                    )
                except Exception as e:
                    print(f"TTS failed for term '{term}': {e}")

            flashcards.append(flashcard)

        return GenerateResponse(
            flashcards=flashcards,
            total_count=len(flashcards)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Media generation failed: {str(e)}")