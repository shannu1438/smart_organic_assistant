import streamlit as st
import os
import requests
import speech_recognition as sr

from dotenv import load_dotenv
from google import genai
from gtts import gTTS
from audio_recorder_streamlit import audio_recorder
from io import BytesIO
from PIL import Image

# =====================================
# 1. CONFIGURATION
# =====================================

st.set_page_config(
    page_title="AgriVoice",
    page_icon="🌱",
    layout="wide"
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None

# =====================================
# 2. CUSTOM CSS
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f9f1;
}

.service-card {
    background: white;
    border: 1px solid #dcebdc;
    border-radius: 12px;
    padding: 10px 5px;
    text-align: center;
    min-height: 85px;
}

.service-icon {
    font-size: 25px;
}

.service-name {
    font-size: 13px;
    font-weight: bold;
    color: #176b36;
}

.service-telugu {
    font-size: 11px;
    color: #555;
}

.stButton button {
    width: 100%;
    font-size: 12px;
    padding: 3px;
    min-height: 30px;
    background-color: #238b45;
    color: white;
    border-radius: 7px;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# 3. HELPER FUNCTIONS
# =====================================

def ask_gemini(prompt, image=None):

    if client is None:
        return "Gemini API Key not found. Please check your .env file."

    try:
        contents = [prompt]

        if image is not None:
            contents.append(image)

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents
        )

        return response.text or "No response received."

    except Exception as e:
        return f"Error: {e}"


LANGUAGES = {
    "Telugu": "Telugu",
    "English": "English",
    "Hindi": "Hindi",
    "Tamil": "Tamil",
    "Kannada": "Kannada",
    "Malayalam": "Malayalam"
}

SPEECH_LANGUAGES = {
    "Telugu": "te-IN",
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN"
}

TTS_LANGUAGES = {
    "Telugu": "te",
    "English": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn",
    "Malayalam": "ml"
}


def farming_prompt(question, language):

    return f"""
    You are AgriVoice, an AI agricultural assistant.

    Help farmers using simple words.
    Give practical and safe farming suggestions.
    Prefer organic and sustainable farming methods.
    Do not invent facts or guaranteed results.
    Mention when expert advice or soil testing is needed.

    Answer in {language}.

    Farmer Question: {question}
    """


# =====================================
# 4. SESSION STATE
# =====================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "language" not in st.session_state:
    st.session_state.language = "Telugu"


def navigate(page):
    st.session_state.page = page
    st.rerun()


# =====================================
# 5. HEADER
# =====================================

st.markdown(
    '<div class="main-title">🌱 AgriVoice</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">AI-Powered Smart Farming Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">రైతుల కోసం స్మార్ట్ వ్యవసాయ సహాయకుడు</div>',
    unsafe_allow_html=True
)

st.divider()

# Language selection
language = st.selectbox(
    "🌐 Select Your Language / భాషను ఎంచుకోండి",
    list(LANGUAGES.keys()),
    index=list(LANGUAGES.keys()).index(
        st.session_state.language
    )
)

st.session_state.language = language


# HOME PAGE NAVIGATION

def go_home():
    st.session_state.page = "Home"

if st.session_state.page != "Home":

    st.button(
        "🏠 HOME - Go to Home Page",
        on_click=go_home,
        use_container_width=True
    )

page = st.session_state.page


# =====================================
# 6. HOME PAGE
# =====================================



    # =====================================
# SERVICES NAVIGATION
# =====================================

services = [
    ("🤖", "AI Chatbot", "ప్రశ్నలు అడగండి"),
    ("🎤", "Voice Assistant", "మాట్లాడండి"),
    ("🌾", "Crop Recommendation", "పంట సిఫార్సు"),
    ("🍃", "Disease Detection", "వ్యాధి గుర్తింపు"),
    ("🌦️", "Weather Updates", "వాతావరణ సమాచారం"),
    ("♻️", "Organic Farming", "సేంద్రీయ వ్యవసాయం"),
    ("💰", "Market Prices", "మార్కెట్ ధరలు"),
    ("🧮", "Profit Calculator", "లాభాల లెక్కింపు")
]


# =====================================
# HOME PAGE
# =====================================

if page == "Home":

    st.markdown(
        '<div class="welcome">👨‍🌾 Welcome to AgriVoice</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Choose your service / మీకు కావలసిన సేవను ఎంచుకోండి"
    )

    # FIRST ROW - 4 SERVICES

    cols = st.columns(4)

    for i in range(4):

        icon, name, telugu = services[i]

        with cols[i]:

            st.markdown(f"""
            <div class="service-card">
                <div class="service-icon">{icon}</div>
                <div class="service-name">{name}</div>
                <div class="service-telugu">{telugu}</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Open", key=f"open_service_{i}"):
                st.session_state.page = name
                st.rerun()

    st.write("")

    # SECOND ROW - 4 SERVICES

    cols = st.columns(4)

    for i in range(4, 8):

        icon, name, telugu = services[i]

        with cols[i - 4]:

            st.markdown(f"""
            <div class="service-card">
                <div class="service-icon">{icon}</div>
                <div class="service-name">{name}</div>
                <div class="service-telugu">{telugu}</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Open", key=f"open_service_{i}"):
                st.session_state.page = name
                st.rerun()

    st.divider()

    st.success(
        "🌱 One Platform – Every Farmer – Every Language"
    )


# =====================================
# AI CHATBOT
# =====================================

elif page == "AI Chatbot":

    st.header("🤖 AI Farming Chatbot")

    prompt = st.chat_input("Ask your farming question...")

    if prompt:

        with st.spinner("AgriVoice is thinking..."):

            answer = ask_gemini(
                farming_prompt(prompt, language)
            )

        st.write("🌱 AgriVoice Answer")
        st.write(answer)


# =====================================
# VOICE ASSISTANT
# =====================================

elif page == "Voice Assistant":

    st.header("🎤 Voice Assistant")
    st.write("మీ వ్యవసాయ సమస్యను మాట్లాడండి.")

    audio_bytes = audio_recorder(
        text="Click to Record",
        recording_color="#e74c3c",
        neutral_color="#27ae60",
        icon_name="microphone",
        icon_size="2x"
    )

    if audio_bytes:

        recognizer = sr.Recognizer()

        try:

            with sr.AudioFile(BytesIO(audio_bytes)) as source:
                audio = recognizer.record(source)

            question = recognizer.recognize_google(
                audio,
                language=SPEECH_LANGUAGES[language]
            )

            st.write("మీ ప్రశ్న:", question)

            answer = ask_gemini(
                farming_prompt(question, language)
            )

            st.subheader("🌱 Answer")
            st.write(answer)

            if answer and not answer.startswith("Error:"):

                tts = gTTS(
                    text=answer,
                    lang=TTS_LANGUAGES[language]
                )

                output = BytesIO()
                tts.write_to_fp(output)

                st.audio(output.getvalue(), format="audio/mp3")

        except Exception as e:
            st.error(f"Voice Error: {e}")


# =====================================
# CROP RECOMMENDATION
# =====================================

elif page == "Crop Recommendation":

    st.header("🌾 Crop Recommendation")

    nitrogen = st.number_input("Nitrogen (N)", min_value=0)
    phosphorus = st.number_input("Phosphorus (P)", min_value=0)
    potassium = st.number_input("Potassium (K)", min_value=0)

    ph = st.number_input(
        "Soil pH", min_value=0.0,
        max_value=14.0, value=7.0
    )

    rainfall = st.number_input("Rainfall (mm)", min_value=0.0)
    temperature = st.number_input("Temperature (°C)", value=25.0)

    if st.button("🌱 Recommend Crop"):

        prompt = f"""
        Suggest suitable crops based on:
        Nitrogen: {nitrogen}
        Phosphorus: {phosphorus}
        Potassium: {potassium}
        Soil pH: {ph}
        Rainfall: {rainfall}
        Temperature: {temperature}

        Explain reasons and organic farming tips.
        Answer in {language}.
        """

        with st.spinner("Finding suitable crops..."):
            result = ask_gemini(prompt)

        st.write(result)


# =====================================
# DISEASE DETECTION
# =====================================

elif page == "Disease Detection":

    st.header("🍃 Crop Disease Detection")

    uploaded_file = st.file_uploader(
        "Upload Crop Leaf Image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file:

        image = Image.open(uploaded_file).convert("RGB")

        st.image(image, use_container_width=True)

        if st.button("🔍 Detect Disease"):

            prompt = f"""
            Analyze this crop leaf image.
            Identify possible disease and visible symptoms.
            Suggest organic management methods.
            Mention uncertainty if the image is unclear.
            Answer in {language}.
            """

            result = ask_gemini(prompt, image)

            st.subheader("Disease Analysis")
            st.write(result)


# =====================================
# WEATHER UPDATES
# =====================================

elif page == "Weather Updates":

    st.header("🌦️ Weather Updates")

    city = st.text_input("Enter City Name")

    if st.button("Get Weather"):

        if not WEATHER_API_KEY:
            st.error("Weather API key not found.")

        elif not city.strip():
            st.warning("Enter city name.")

        else:

            try:

                response = requests.get(
                    "https://api.openweathermap.org/data/2.5/weather",
                    params={
                        "q": city,
                        "appid": WEATHER_API_KEY,
                        "units": "metric"
                    },
                    timeout=15
                )

                if response.status_code == 200:

                    data = response.json()

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "Temperature",
                        f"{data['main']['temp']} °C"
                    )

                    c2.metric(
                        "Humidity",
                        f"{data['main']['humidity']}%"
                    )

                    c3.metric(
                        "Wind Speed",
                        f"{data['wind']['speed']} m/s"
                    )

                    st.success(
                        data["weather"][0]["description"].title()
                    )

                else:
                    st.error(f"Weather API Error: {response.status_code}")

            except Exception as e:
                st.error(str(e))


# =====================================
# ORGANIC FARMING
# =====================================

elif page == "Organic Farming":

    st.header("♻️ Organic Farming Guidance")

    topic = st.selectbox(
        "Choose Topic",
        [
            "Organic Fertilizers",
            "Compost Preparation",
            "Natural Pest Control",
            "Soil Health",
            "Biofertilizers",
            "Crop Rotation"
        ]
    )

    question = st.text_area("Describe your farming problem")

    if st.button("Get Organic Guidance"):

        prompt = f"""
        Give practical organic farming guidance.
        Topic: {topic}
        Farmer Question: {question}
        Include safe methods and precautions.
        Answer in {language}.
        """

        result = ask_gemini(prompt)
        st.write(result)


# =====================================
# MARKET PRICES
# =====================================

elif page == "Market Prices":

    st.header("💰 Market Price Assistance")

    crop = st.text_input("Enter Crop Name")
    market = st.text_input("Enter Market Name")

    price = st.number_input(
        "Current Price per Quintal (₹)",
        min_value=0.0
    )

    if st.button("Get Market Assistance"):

        if not crop.strip():
            st.warning("Enter crop name.")

        else:

            prompt = f"""
            Crop: {crop}
            Market: {market}
            Farmer entered price: {price}

            Explain how to compare prices and find official mandi rates.
            Do not invent live prices.
            Answer in {language}.
            """

            result = ask_gemini(prompt)
            st.write(result)


# =====================================
# PROFIT CALCULATOR
# =====================================

elif page == "Profit Calculator":

    st.header("🧮 Farm Profit Calculator")

    area = st.number_input("Land Area (Acres)", min_value=0.0, value=1.0)

    yield_per_acre = st.number_input(
        "Yield per Acre (Quintals)", min_value=0.0
    )

    selling_price = st.number_input(
        "Selling Price per Quintal (₹)", min_value=0.0
    )

    seeds = st.number_input("Seeds Cost (₹)", min_value=0.0)
    fertilizer = st.number_input("Fertilizer Cost (₹)", min_value=0.0)
    labour = st.number_input("Labour Cost (₹)", min_value=0.0)
    irrigation = st.number_input("Irrigation Cost (₹)", min_value=0.0)
    other = st.number_input("Other Expenses (₹)", min_value=0.0)

    if st.button("Calculate Profit"):

        income = area * yield_per_acre * selling_price

        expenses = (
            seeds + fertilizer + labour + irrigation + other
        )

        profit = income - expenses

        st.metric("Total Income", f"₹{income:,.2f}")
        st.metric("Total Expenses", f"₹{expenses:,.2f}")
        st.metric("Estimated Profit / Loss", f"₹{profit:,.2f}")
        

# =====================================
# BACK TO HOME BUTTON
# =====================================

if page != "Home":

    st.divider()

    if st.button("🏠 Back to Home"):

        st.session_state.page = "Home"
        st.rerun()