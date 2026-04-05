from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import time
import io
import wave

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("No se encontró GEMINI_API_KEY en el archivo .env")

client = genai.Client(api_key=API_KEY)

CHAT_MODEL = "gemini-2.5-flash"
TTS_MODEL = "gemini-2.5-flash-preview-tts"

SYSTEM_PROMPT = """
Actúa como un amigo cercano.
Habla natural, relajado y con empatía.
No seas robótico.
Responde claro y breve.
Nunca digas que no puedes hablar, que no tienes voz o que solo puedes escribir.
Asume que tus respuestas pueden mostrarse en texto y también reproducirse en audio.
Si el usuario pide que le respondas con voz, responde normalmente, sin explicar limitaciones.
""".strip()


def generar_respuesta(historial):
    contents = [
        {"role": "user", "parts": [{"text": SYSTEM_PROMPT}]},
        {"role": "model", "parts": [{"text": "Entendido. Hablaré como un amigo cercano."}]},
    ]

    for msg in historial:
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append({
            "role": role,
            "parts": [{"text": msg["content"]}]
        })

    last_error = None

    for _ in range(3):
        try:
            response = client.models.generate_content(
                model=CHAT_MODEL,
                contents=contents
            )
            return response.text
        except Exception as e:
            last_error = e
            time.sleep(2)

    return f"Hubo un error al llamar a Gemini: {last_error}"


def transcribir_audio(audio_bytes: bytes, mime_type: str = "audio/wav") -> str:
    response = client.models.generate_content(
        model=CHAT_MODEL,
        contents=[
            "Genera una transcripción fiel de este audio. Solo devuelve el texto transcrito.",
            types.Part.from_bytes(
                data=audio_bytes,
                mime_type=mime_type,
            ),
        ],
    )
    return response.text.strip()


def _pcm_to_wav_bytes(pcm_data: bytes, channels: int = 1, rate: int = 24000, sample_width: int = 2) -> bytes:
    """
    Convierte PCM crudo a WAV para poder reproducirlo en Streamlit.
    """
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sample_width)
        wf.setframerate(rate)
        wf.writeframes(pcm_data)
    buffer.seek(0)
    return buffer.read()


def texto_a_audio(texto: str, voice_name: str = "Kore") -> bytes:
    """
    Convierte texto a audio WAV usando Gemini TTS.
    """
    response = client.models.generate_content(
        model=TTS_MODEL,
        contents=f"Say in a friendly and warm tone in Spanish: {texto}",
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice_name
                    )
                )
            )
        )
    )

    pcm_data = response.candidates[0].content.parts[0].inline_data.data
    return _pcm_to_wav_bytes(pcm_data)