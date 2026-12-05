
import json
import re

import requests
import streamlit as st
import streamlit.components.v1 as components

from streamlit_mic_recorder import speech_to_text
from api_client import ask_agriculture_ai


# ==========================================
# 1. LANGUAGE SETTINGS
# ==========================================

LANGUAGES = {
    "Kannada": {
        "speech": "kn-IN",
        "tts": "kn-IN"
    },
    "English": {
        "speech": "en-IN",
        "tts": "en-IN"
    },
    "Telugu": {
        "speech": "te-IN",
        "tts": "te-IN"
    },
    "Tamil": {
        "speech": "ta-IN",
        "tts": "ta-IN"
    },
    "Hindi": {
        "speech": "hi-IN",
        "tts": "hi-IN"
    }
}


# ==========================================
# 2. SESSION STATE
# ==========================================

def initialize_state():

    defaults = {
        "agrisathi_question_input": "",
        "ask_ai_result": None,
        "agrisathi_result_language": "Kannada"
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


def clear_ask_ai():

    st.session_state["ask_ai_result"] = None
    st.session_state["agrisathi_question_input"] = ""


# ==========================================
# 3. CLEAN AI ANSWER FOR SPEECH
# ==========================================

def clean_text_for_speech(text):

    if not isinstance(text, str):
        return ""

    # Remove code blocks
    text = re.sub(
        r"```[\s\S]*?```",
        " ",
        text
    )

    # Remove images
    text = re.sub(
        r"!\[.*?\]\(.*?\)",
        " ",
        text
    )

    # Convert links into readable text
    text = re.sub(
        r"\[([^\]]+)\]\([^)]+\)",
        r"\1",
        text
    )

    # Remove common Markdown symbols
    text = re.sub(
        r"[#*_>`]",
        " ",
        text
    )

    # Normalize spaces
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==========================================
# 4. BROWSER-BASED TEXT TO SPEECH
# ==========================================

def speak_answer(answer, language):

    clean_answer = clean_text_for_speech(answer)

    if not clean_answer:

        st.warning("No answer available to speak.")
        return

    speech_language = LANGUAGES.get(
        language,
        LANGUAGES["Kannada"]
    )["tts"]

    # Safely pass AI text to JavaScript
    safe_answer = json.dumps(
        clean_answer,
        ensure_ascii=False
    ).replace("<", "\\u003c")

    html_code = f"""
    <div style="
        padding: 15px;
        background: #f0f7ed;
        border-radius: 12px;
        text-align: center;
        font-family: Arial, sans-serif;
    ">

        <button id="speakButton" style="
            background: #16803c;
            color: white;
            border: none;
            padding: 12px 22px;
            border-radius: 9px;
            cursor: pointer;
            font-size: 15px;
            font-weight: bold;
            margin: 5px;
        ">
            ▶ Play Farming Advice
        </button>

        <button id="stopButton" style="
            background: #dc3545;
            color: white;
            border: none;
            padding: 12px 22px;
            border-radius: 9px;
            cursor: pointer;
            font-size: 15px;
            font-weight: bold;
            margin: 5px;
        ">
            ■ Stop
        </button>

        <p id="voiceStatus" style="
            color: #315b36;
            font-size: 14px;
            margin-top: 12px;
        ">
            Ready to speak
        </p>

    </div>

    <script>

    const answer = {safe_answer};
    const language = "{speech_language}";

    const status = document.getElementById("voiceStatus");

    document.getElementById("speakButton").onclick = function() {{

        if (!("speechSynthesis" in window)) {{

            status.innerText =
                "Speech is not supported in this browser.";

            return;
        }}

        window.speechSynthesis.cancel();

        const speech = new SpeechSynthesisUtterance(answer);

        speech.lang = language;
        speech.rate = 0.9;
        speech.pitch = 1;

        const voices = window.speechSynthesis.getVoices();

        const matchingVoice = voices.find(
            voice =>
                voice.lang.toLowerCase() === language.toLowerCase()
        );

        if (matchingVoice) {{

            speech.voice = matchingVoice;

        }}

        speech.onstart = function() {{

            status.innerText = "Speaking your farming advice...";

        }};

        speech.onend = function() {{

            status.innerText = "Finished speaking.";

        }};

        speech.onerror = function(event) {{

            status.innerText =
                "Speech could not be played. Check browser voice support.";

        }};

        window.speechSynthesis.speak(speech);

    }};


    document.getElementById("stopButton").onclick = function() {{

        window.speechSynthesis.cancel();

        status.innerText = "Speech stopped.";

    }};

    </script>
    """

    components.html(
        html_code,
        height=145,
        scrolling=False
    )


# ==========================================
# 5. PAGE DESIGN
# ==========================================

def apply_design():

    st.markdown(
        """
        <style>

        .stApp {
            background-color: #f6f8f2;
        }

        .block-container {
            padding-top: 1.5rem;
            max-width: 1150px;
        }

        div[data-testid="stMetric"] {
            background: white;
            border: 1px solid #e1eadc;
            padding: 15px;
            border-radius: 14px;
        }

        div[data-testid="stExpander"] {
            background: white;
            border-radius: 12px;
        }

        .stButton > button {
            border-radius: 12px;
            min-height: 43px;
            font-weight: 600;
        }

        .stTextArea textarea {
            border-radius: 12px;
            background: white;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# 6. MAIN ASK AI PAGE
# ==========================================

def show_ask_ai(token, farmer=None):

    initialize_state()
    apply_design()

    farmer = farmer or {}

    # PAGE HEADING

    st.markdown("## 🌱 AgriSathi AI Assistant")

    st.caption(
        "Your intelligent farming companion | "
        "Speak or type in your own language."
    )

    st.divider()

    st.success(
        "🤖 Your AI farming assistant is ready!"
    )

    # ======================================
    # LANGUAGE SELECTION
    # ======================================

    languages = list(LANGUAGES.keys())

    default_language = farmer.get(
        "preferred_language",
        "Kannada"
    )

    if default_language not in languages:
        default_language = "Kannada"

    language = st.selectbox(
        "🌐 Select your language",
        languages,
        index=languages.index(default_language),
        key="agrisathi_chat_language"
    )

    # ======================================
    # VOICE INPUT
    # ======================================

    st.markdown("### 🎤 Speak to AgriSathi AI")

    with st.container(border=True):

        st.markdown(
            "**Ask your question using your voice**"
        )

        st.write(
            "1. Press Start Speaking.\n"
            "2. Speak clearly.\n"
            "3. Press Stop Recording.\n"
            "4. Your words will appear in the question box."
        )

        voice_text = speech_to_text(
            language=LANGUAGES[language]["speech"],
            start_prompt="🎤 Start Speaking",
            stop_prompt="⏹️ Stop Recording",
            just_once=True,
            use_container_width=True,
            key="agrisathi_voice_input"
        )

    if voice_text and voice_text.strip():

        st.session_state[
            "agrisathi_question_input"
        ] = voice_text.strip()

        st.success(
            "Your speech was converted into text!"
        )

    # ======================================
    # QUESTION INPUT
    # ======================================

    st.markdown("### 💬 Your Farming Question")

    question = st.text_area(
        "Speak or type your question",
        placeholder=(
            "Example: My tomato plants have black spots. "
            "What should I do?"
        ),
        height=130,
        max_chars=3000,
        key="agrisathi_question_input"
    )

    st.caption(
        "You can edit your recognized speech before submitting."
    )

    # ======================================
    # SUBMIT QUESTION TO AI
    # ======================================

    if st.button(
        "🌱 Get AI Farming Advice",
        type="primary",
        use_container_width=True
    ):

        if not question or len(question.strip()) < 3:

            st.warning(
                "Please speak or type a valid farming question."
            )

        else:

            try:

                with st.spinner(
                    "🤖 AgriSathi AI is preparing your advice..."
                ):

                    result = ask_agriculture_ai(
                        token=token,
                        question=question.strip(),
                        language=language
                    )

                if (
                    isinstance(result, dict)
                    and result.get("success")
                    and result.get("answer")
                ):

                    st.session_state[
                        "ask_ai_result"
                    ] = result

                    st.session_state[
                        "agrisathi_result_language"
                    ] = language

                    st.success(
                        "Your AI farming advice is ready!"
                    )

                else:

                    st.error(
                        "AI did not return a valid answer."
                    )

                    st.json(result)

            except requests.exceptions.HTTPError as error:

                if (
                    error.response is not None
                    and error.response.status_code == 401
                ):

                    st.error(
                        "Your session has expired. Please log in again."
                    )

                else:

                    st.error(
                        f"AI request failed: {error}"
                    )

            except requests.exceptions.RequestException as error:

                st.error(
                    "Cannot connect to the AI service."
                )

                st.caption(str(error))

            except Exception as error:

                st.error(
                    "Unexpected error occurred."
                )

                st.exception(error)

    # ======================================
    # DISPLAY AI RESPONSE
    # ======================================

    result = st.session_state.get(
        "ask_ai_result"
    )

    if result:

        result_language = st.session_state.get(
            "agrisathi_result_language",
            language
        )

        st.divider()

        st.markdown(
            "### 🌾 AgriSathi AI Response"
        )

        with st.container(border=True):

            st.markdown(
                "#### 🌱 AI Farming Guidance"
            )

            st.markdown(
                result.get("answer", "")
            )

        st.caption(
            f"Request ID: {result.get('request_id', 'N/A')} | "
            f"Model: {result.get('model_used', 'N/A')} | "
            f"Language: {result.get('language', result_language)}"
        )

        # ==================================
        # SPEAK AI RESPONSE
        # ==================================

        st.markdown(
            "### 🔊 Listen to Your Answer"
        )

        st.write(
            "Press Play Farming Advice to listen to "
            "the AI response in your selected language."
        )

        speak_answer(
            result.get("answer", ""),
            result_language
        )

        # ==================================
        # CLEAR ANSWER
        # ==================================

        st.button(
            "🗑️ Clear Answer",
            use_container_width=True,
            on_click=clear_ask_ai
        )

    # ======================================
    # EXAMPLE QUESTIONS
    # ======================================

    st.divider()

    st.markdown(
        "### 🌿 What can you ask AgriSathi AI?"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(border=True):

            st.markdown(
                "#### 🍅 Crop Problems"
            )

            st.caption(
                "Ask about yellow leaves, black spots, "
                "plant growth and crop diseases."
            )

    with col2:

        with st.container(border=True):

            st.markdown(
                "#### 🐛 Pest Problems"
            )

            st.caption(
                "Ask about insects, crop damage "
                "and pest prevention."
            )

    with col3:

        with st.container(border=True):

            st.markdown(
                "#### 🌱 Farming Advice"
            )

            st.caption(
                "Ask about soil, irrigation, fertilizers "
                "and farming practices."
            )

    # ======================================
    # FOOTER
    # ======================================

    st.divider()

    st.markdown(
        "**🌱 AgriSathi AI**  \n"
        "Smart Farming • Better Decisions • Better Future"
    )

    st.caption(
        "For uncertain crop diseases or pesticide decisions, "
        "consult a qualified local agriculture expert."
    )
