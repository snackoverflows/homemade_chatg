import base64
import hashlib
import streamlit as st

from chatbot import generar_respuesta, transcribir_audio, texto_a_audio
from voice_component import one_click_mic

st.set_page_config(page_title="AmigoBot", page_icon="💬")
st.title("💬 AmigoBot")


def autoplay_audio(audio_bytes: bytes, playback_rate: float):
    audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
    st.html(
        f"""
        <audio id="autoplay-audio" autoplay style="display:none;">
            <source src="data:audio/wav;base64,{audio_base64}" type="audio/wav">
        </audio>
        <script>
        const audio = document.getElementById("autoplay-audio");
        if (audio) {{
            audio.defaultPlaybackRate = {playback_rate};
            audio.playbackRate = {playback_rate};
            audio.play().catch(() => {{}});
        }}
        </script>
        """,
        unsafe_allow_javascript=True,
    )


defaults = {
    "messages": [],
    "last_audio_reply": None,
    "last_played_audio_hash": None,
    "text_box": "",
    "audio_speed": 1.15,
    "last_audio_payload_hash": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


with st.sidebar:
    st.subheader("Opciones")

    st.session_state.audio_speed = st.slider(
        "Velocidad de voz",
        min_value=0.8,
        max_value=1.5,
        value=st.session_state.audio_speed,
        step=0.05,
    )

    if st.button("Limpiar chat"):
        st.session_state.messages = []
        st.session_state.last_audio_reply = None
        st.session_state.last_played_audio_hash = None
        st.session_state.last_audio_payload_hash = None
        st.session_state.text_box = ""
        st.rerun()


# ---------- HISTORIAL ----------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Este placeholder queda dentro del área del chat, arriba de la barra
chat_status_placeholder = st.empty()

st.markdown("---")


# ---------- BARRA DE ENTRADA ----------
col_left, col_right = st.columns([10, 1], vertical_alignment="bottom")

with col_left:
    with st.form("text_form", clear_on_submit=True):
        input_col, send_col = st.columns([8, 1], vertical_alignment="bottom")

        with input_col:
            user_text = st.text_input(
                "Escribe tu mensaje",
                key="text_box",
                label_visibility="collapsed",
                placeholder="Escribe algo..."
            )

        with send_col:
            send_clicked = st.form_submit_button("➤", use_container_width=True)

with col_right:
    mic_result = one_click_mic(key="main_mic")


# ---------- TEXTO: enviar solo con Enter o botón ----------
if send_clicked and user_text.strip():
    user_text = user_text.strip()

    st.session_state.messages.append({
        "role": "user",
        "content": user_text
    })

    with chat_status_placeholder.container():
        with st.chat_message("assistant"):
            status = st.empty()
            status.markdown("_Pensando..._")

    respuesta = generar_respuesta(st.session_state.messages)

    with chat_status_placeholder.container():
        with st.chat_message("assistant"):
            st.markdown(respuesta)

    st.session_state.messages.append({
        "role": "assistant",
        "content": respuesta
    })

    st.session_state.last_audio_reply = None
    chat_status_placeholder.empty()
    st.rerun()


# ---------- ERRORES DEL MIC ----------
if mic_result["error"]:
    with chat_status_placeholder.container():
        with st.chat_message("assistant"):
            st.markdown(f"❌ Error del micrófono: {mic_result['error']}")


# ---------- AUDIO DEL COMPONENTE ----------
payload = mic_result["payload"]
if payload:
    payload_signature = hashlib.sha256(
        f"{payload.get('mime_type', '')}|{payload.get('data_base64', '')}".encode("utf-8")
    ).hexdigest()

    if payload_signature != st.session_state.last_audio_payload_hash:
        st.session_state.last_audio_payload_hash = payload_signature

        try:
            audio_bytes = base64.b64decode(payload["data_base64"])
            mime_type = payload.get("mime_type", "audio/webm")
        except Exception as e:
            with chat_status_placeholder.container():
                with st.chat_message("assistant"):
                    st.markdown(f"❌ No se pudo leer el audio grabado: {e}")
            st.stop()

        with chat_status_placeholder.container():
            with st.chat_message("assistant"):
                status = st.empty()
                status.markdown("_Transcribiendo audio..._")

        try:
            transcripcion = transcribir_audio(audio_bytes, mime_type).strip()
        except Exception as e:
            transcripcion = None
            with chat_status_placeholder.container():
                with st.chat_message("assistant"):
                    st.markdown(f"❌ Error al transcribir: {e}")

        if transcripcion:
            st.session_state.messages.append({
                "role": "user",
                "content": f"🎤 {transcripcion}"
            })

            with chat_status_placeholder.container():
                with st.chat_message("assistant"):
                    status = st.empty()
                    status.markdown("_Pensando..._")

            respuesta = generar_respuesta(st.session_state.messages)

            with chat_status_placeholder.container():
                with st.chat_message("assistant"):
                    status = st.empty()
                    status.markdown("_Generando voz..._")

            try:
                generated_audio = texto_a_audio(respuesta)
            except Exception:
                generated_audio = None

            with chat_status_placeholder.container():
                with st.chat_message("assistant"):
                    st.markdown(respuesta)

            st.session_state.messages.append({
                "role": "assistant",
                "content": respuesta
            })

            st.session_state.last_audio_reply = generated_audio
            chat_status_placeholder.empty()
            st.rerun()


# ---------- AUTOPLAY ----------
if st.session_state.last_audio_reply:
    current_hash = hashlib.sha256(st.session_state.last_audio_reply).hexdigest()

    if current_hash != st.session_state.last_played_audio_hash:
        autoplay_audio(
            st.session_state.last_audio_reply,
            st.session_state.audio_speed
        )
        st.session_state.last_played_audio_hash = current_hash