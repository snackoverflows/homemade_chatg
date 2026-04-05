import streamlit as st

VOICE_HTML = """
<div class="mic-wrap">
  <button id="mic-btn" class="mic-btn" title="Grabar audio">🎤</button>
  <span id="rec-dot" class="rec-dot hidden"></span>
</div>
"""

VOICE_CSS = """
.mic-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 38px;
}

.mic-btn {
  width: 38px;
  height: 38px;
  border: none;
  border-radius: 10px;
  background: var(--st-emotion-cache-1r6slb0, #262730);
  color: white;
  font-size: 18px;
  cursor: pointer;
  transition: transform 0.1s ease, opacity 0.2s ease;
}

.mic-btn:hover {
  opacity: 0.9;
}

.mic-btn:active {
  transform: scale(0.96);
}

.rec-dot {
  width: 8px;
  height: 8px;
  margin-left: 8px;
  border-radius: 50%;
  background: #ff4b4b;
  animation: pulse 1s infinite;
}

.hidden {
  display: none;
}

@keyframes pulse {
  0% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.35; transform: scale(1.15); }
  100% { opacity: 1; transform: scale(1); }
}
"""

VOICE_JS = """
export default function(component) {
    const { parentElement, setTriggerValue, setStateValue } = component;

    const root = parentElement;
    const btn = root.querySelector("#mic-btn");
    const dot = root.querySelector("#rec-dot");

    let mediaRecorder = null;
    let stream = null;
    let chunks = [];
    let recording = false;

    function bytesToBase64(bytes) {
        let binary = "";
        const chunkSize = 0x8000;
        for (let i = 0; i < bytes.length; i += chunkSize) {
            const sub = bytes.subarray(i, i + chunkSize);
            binary += String.fromCharCode.apply(null, sub);
        }
        return btoa(binary);
    }

    async function startRecording() {
        stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        chunks = [];

        mediaRecorder.ondataavailable = (event) => {
            if (event.data && event.data.size > 0) {
                chunks.push(event.data);
            }
        };

        mediaRecorder.onstop = async () => {
            const mimeType = mediaRecorder.mimeType || "audio/webm";
            const blob = new Blob(chunks, { type: mimeType });
            const buffer = await blob.arrayBuffer();
            const bytes = new Uint8Array(buffer);
            const dataBase64 = bytesToBase64(bytes);

            if (stream) {
                stream.getTracks().forEach(track => track.stop());
            }

            recording = false;
            btn.textContent = "🎤";
            dot.classList.add("hidden");
            setStateValue("recording", false);

            setTriggerValue("audio_payload", {
                mime_type: mimeType,
                data_base64: dataBase64
            });
        };

        mediaRecorder.start();
        recording = true;
        btn.textContent = "⏹";
        dot.classList.remove("hidden");
        setStateValue("recording", true);
    }

    async function toggleRecording() {
        try {
            if (!recording) {
                await startRecording();
            } else if (mediaRecorder) {
                mediaRecorder.stop();
            }
        } catch (err) {
            setTriggerValue("error", String(err));
        }
    }

    btn.onclick = toggleRecording;

    return () => {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
        }
    };
}
"""

_mic_component = st.components.v2.component(
    "one_click_mic_component",
    html=VOICE_HTML,
    css=VOICE_CSS,
    js=VOICE_JS,
)


def one_click_mic(key: str):
    result = _mic_component(
        key=key,
        on_audio_payload_change=lambda: None,
        on_error_change=lambda: None,
    )

    payload = getattr(result, "audio_payload", None)
    error = getattr(result, "error", None)
    recording = getattr(result, "recording", False)

    return {
        "payload": payload,
        "error": error,
        "recording": recording,
    }