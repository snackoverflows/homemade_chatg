# AmigoBot

## Requisitos

* Python 3.10 o superior
* Cuenta en Google AI Studio
* API Key de Gemini

---

## Instalación

1. Clonar el repositorio

```bash
git clone <url-del-repositorio>
cd <nombre-del-proyecto>
```

2. Crear entorno virtual

```bash
python -m venv venv
```

Activar entorno:

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

3. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## Configuración

Crear un archivo `.env` en la raíz del proyecto:

```env
GEMINI_API_KEY=tu_api_key_aqui
```

---

## Ejecución

Aplicación web:

```bash
streamlit run app.py
```

Versión consola:

```bash
python main.py
```

---

## Tecnologías

* Python
* Streamlit
* Google Gemini API (google-genai)
* JavaScript (MediaRecorder API)
* HTML/CSS
* python-dotenv
