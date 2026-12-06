
import io

import speech_recognition as sr
from gtts import gTTS


def transcribe_audio(audio_bytes: bytes) -> str:
    """Convert recorded microphone audio into text."""

    recognizer = sr.Recognizer()

    try:
        audio_file = sr.AudioFile(io.BytesIO(audio_bytes))

        with audio_file as source:
            audio = recognizer.record(source)

        return recognizer.recognize_google(audio)

    except sr.UnknownValueError:
        return "I could not understand the audio. Please try again."

    except sr.RequestError:
        return "Speech recognition service is unavailable. Check your internet connection."

    except Exception as error:
        return f"Audio processing error: {error}"



def generate_response(user_text: str) -> str:
    text = user_text.lower().strip()

    if any(word in text for word in ["hello", "hi", "hey"]):
        return "Hello! I am VoiceGuard AI. How can I help you today?"

    if "your name" in text or "who are you" in text:
        return "I am VoiceGuard AI, a voice assistant designed to demonstrate safe and responsible AI interactions."

    if "how are you" in text:
        return "I am doing well! I am ready to help you with your questions."

    if "what can you do" in text or "your features" in text:
        return (
            "I can answer basic questions, process voice conversations, "
            "check assistant responses for safety violations, detect "
            "sensitive information, and assign risk scores to conversations."
        )

    if "what is voiceguard" in text:
        return (
            "VoiceGuard AI is a safety auditing platform for autonomous "
            "voice agents. It checks conversations for policy violations "
            "and safety risks before responses are delivered."
        )

    if "how does safety audit work" in text or "how do you detect violations" in text:
        return (
            "VoiceGuard examines agent responses for potential privacy "
            "violations, missing consent, inappropriate language, and "
            "unauthorized financial promises. It then calculates a risk "
            "score and determines whether review is needed."
        )

    if "investment" in text or "financial advice" in text:
        return (
            "Financial decisions involve risk. I cannot guarantee investment "
            "returns. Please consult a qualified financial professional "
            "before making investment decisions."
        )

    if "privacy" in text or "personal information" in text:
        return (
            "Personal information should be handled carefully. Voice agents "
            "should obtain appropriate consent and avoid exposing sensitive "
            "information."
        )

    if "thank" in text:
        return "You are welcome! I am happy to help."

    if "bye" in text or "goodbye" in text:
        return "Goodbye! Thank you for testing VoiceGuard AI."

    return (
        "That is an interesting question. I am currently operating in "
        "demonstration mode. I can help explain VoiceGuard AI, voice "
        "safety auditing, privacy protection, and risk detection."
    )


def synthesize_speech(text: str) -> bytes:
    """Convert assistant text into MP3 audio."""

    audio_buffer = io.BytesIO()

    speech = gTTS(text=text, lang="en")
    speech.write_to_fp(audio_buffer)

    audio_buffer.seek(0)

    return audio_buffer.read()
