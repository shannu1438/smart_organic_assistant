import streamlit as st
import os
import requests
import speech_recognition as sr

from gtts import gTTS
from io import BytesIO
from urllib.parse import quote
from dotenv import load_dotenv
from google import genai
from audio_recorder_streamlit import audio_recorder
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
    background: linear-gradient(135deg, #f3fff5, #e8f5e9, #ffffff);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

h1, h2, h3 {
    color: #14532d;
    font-weight: 800;
}

.service-card {
    background: white;
    border: 1px solid #d5ead9;
    border-radius: 18px;
    padding: 15px 8px;
    text-align: center;
    min-height: 105px;
    box-shadow: 0 4px 14px rgba(20,83,45,0.07);
    transition: all 0.25s ease;
}

.service-icon {
    font-size: 30px;
    margin-bottom: 5px;
}

.service-name {
    font-size: 14px;
    font-weight: bold;
    color: #14532d;
}

.service-telugu {
    font-size: 11px;
    color: #64748b;
    margin-top: 4px;
}

.stButton > button {
    background: linear-gradient(135deg, #15803d, #22a05a);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    transition: all 0.25s ease;
}

.stButton > button:hover {
    background: #166534;
    color: white;
    transform: translateY(-2px);
    border: none;
}

.stTextInput input,
.stTextArea textarea {
    border-radius: 10px;
}

.stImage img {
    border-radius: 16px;
}

[data-testid="stDecoration"] {
    background: #15803d;
}

footer {
    visibility: hidden;
}

.farming-icon {
    font-size: 55px;
    text-align: center;
    padding: 10px;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# 3. HELPER FUNCTIONS
# =====================================

def ask_gemini(prompt, image=None):

    if client is None:
        return "Gemini API Key not found. Check your .env file."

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

if "selected_farming_crop" not in st.session_state:
    st.session_state.selected_farming_crop = 0


def go_home():
    st.session_state.page = "Home"


# =====================================
# 5. LANGUAGE SELECTION
# =====================================

language = st.selectbox(
    "🌐 Select Your Language / భాషను ఎంచుకోండి",
    list(LANGUAGES.keys()),
    index=list(LANGUAGES.keys()).index(
        st.session_state.language
    )
)

st.session_state.language = language


# =====================================
# 6. BACK TO HOME BUTTON
# =====================================

if st.session_state.page != "Home":

    st.button(
        "🏠 Back to Home",
        on_click=go_home,
        use_container_width=True
    )

page = st.session_state.page


# =====================================
# 7. SERVICES LIST
# =====================================

services = [
    ("🤖", "AI Chatbot", "ప్రశ్నలు అడగండి"),
    ("🎤", "Voice Assistant", "మాట్లాడండి"),
    ("🌾", "Crop Recommendation", "పంట సిఫార్సు"),
    ("🍃", "Disease Detection", "వ్యాధి గుర్తింపు"),
    ("🌦️", "Weather Updates", "వాతావరణ సమాచారం"),
    ("♻️", "Organic Farming", "సేంద్రీయ వ్యవసాయం"),
    ("💰", "Market Prices", "మార్కెట్ ధరలు"),
    ("🧮", "Profit Calculator", "లాభాల లెక్కింపు"),
    ("🌱", "Step-by-Step Farming Guide", "వ్యవసాయ మార్గదర్శిని")
]


# =====================================
# 8. HOME PAGE
# =====================================

if page == "Home":

    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #14532d, #16a34a);
        padding: 30px 22px;
        border-radius: 20px;
        color: white;
        margin-bottom: 22px;
        box-shadow: 0 8px 22px rgba(20,83,45,0.18);
    ">
        <h1 style="color:white !important; margin:0;">
            🌱 AgriVoice
        </h1>
        <p style="color:#ecfdf5; font-size:16px; margin-top:8px;">
            Smart Farming • Better Crops • Brighter Future
        </p>
        <p style="color:#dcfce7; font-size:14px;">
            Welcome to your AI-powered farming assistant.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🌿 Explore Our Farming Services")

    st.caption(
        "Choose a service to make your farming smarter and easier."
    )

    # Show 4 services in each row

    for start in range(0, len(services), 4):

        cols = st.columns(4)

        for i in range(start, min(start + 4, len(services))):

            icon, name, telugu = services[i]

            with cols[i - start]:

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

    st.divider()

    st.success(
        "🌱 One Platform – Every Farmer – Every Language"
    )


# =====================================
# 9. AI CHATBOT
# =====================================

elif page == "AI Chatbot":

    st.header("🤖 AI Farming Chatbot")

    prompt = st.chat_input(
        "Ask your farming question..."
    )

    if prompt:

        with st.spinner("AgriVoice is thinking..."):

            answer = ask_gemini(
                farming_prompt(prompt, language)
            )

        st.write("🌱 AgriVoice Answer")
        st.write(answer)


# =====================================
# 10. VOICE ASSISTANT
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
                output.seek(0)

                st.audio(
                    output.getvalue(),
                    format="audio/mp3"
                )

        except Exception as e:

            st.error(f"Voice Error: {e}")


# =====================================
# 11. CROP RECOMMENDATION
# =====================================

elif page == "Crop Recommendation":

    st.header("🌾 Crop Recommendation")

    nitrogen = st.number_input(
        "Nitrogen (N)", min_value=0
    )

    phosphorus = st.number_input(
        "Phosphorus (P)", min_value=0
    )

    potassium = st.number_input(
        "Potassium (K)", min_value=0
    )

    ph = st.number_input(
        "Soil pH",
        min_value=0.0,
        max_value=14.0,
        value=7.0
    )

    rainfall = st.number_input(
        "Rainfall (mm)", min_value=0.0
    )

    temperature = st.number_input(
        "Temperature (°C)", value=25.0
    )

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
# 12. DISEASE DETECTION
# =====================================

elif page == "Disease Detection":

    st.header("🍃 Crop Disease Detection")

    uploaded_file = st.file_uploader(
        "Upload Crop Leaf Image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file:

        image = Image.open(uploaded_file).convert("RGB")

        st.image(
            image,
            use_container_width=True
        )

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

            st.warning(
                "AI analysis is preliminary. Confirm serious crop problems "
                "with an agricultural expert."
            )


# =====================================
# 13. WEATHER UPDATES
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

                    st.error(
                        f"Weather API Error: {response.status_code}"
                    )

            except Exception as e:

                st.error(str(e))


# =====================================
# 14. ORGANIC FARMING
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

    question = st.text_area(
        "Describe your farming problem"
    )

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
# 15. MARKET PRICES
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
# 16. PROFIT CALCULATOR
# =====================================

elif page == "Profit Calculator":

    st.header("🧮 Farm Profit Calculator")

    area = st.number_input(
        "Land Area (Acres)",
        min_value=0.0,
        value=1.0
    )

    yield_per_acre = st.number_input(
        "Yield per Acre (Quintals)",
        min_value=0.0
    )

    selling_price = st.number_input(
        "Selling Price per Quintal (₹)",
        min_value=0.0
    )

    seeds = st.number_input(
        "Seeds Cost (₹)", min_value=0.0
    )

    fertilizer = st.number_input(
        "Fertilizer Cost (₹)", min_value=0.0
    )

    labour = st.number_input(
        "Labour Cost (₹)", min_value=0.0
    )

    irrigation = st.number_input(
        "Irrigation Cost (₹)", min_value=0.0
    )

    other = st.number_input(
        "Other Expenses (₹)", min_value=0.0
    )

    if st.button("Calculate Profit"):

        income = area * yield_per_acre * selling_price

        expenses = (
            seeds + fertilizer + labour + irrigation + other
        )

        profit = income - expenses

        st.metric(
            "Total Income",
            f"₹{income:,.2f}"
        )

        st.metric(
            "Total Expenses",
            f"₹{expenses:,.2f}"
        )

        st.metric(
            "Estimated Profit / Loss",
            f"₹{profit:,.2f}"
        )


# =====================================
# 17. STEP-BY-STEP FARMING GUIDE
# =====================================



elif page == "Step-by-Step Farming Guide":

    st.title("🌱 Step-by-Step Farming Guide")

    # LANGUAGE SELECTION

    languages = {
        "తెలుగు": "te",
        "English": "en",
        "हिन्दी": "hi"
    }

    language = st.selectbox(
        "🌐 Select Your Language",
        list(languages.keys()),
        key="farming_language"
    )

    # FARMING CONTENT

    content = {

        "తెలుగు": {
            "heading": "రైతులకు వ్యవసాయ మార్గదర్శిని",
            "crop_title": "మీ పంటను ఎంచుకోండి",
            "steps_title": "వ్యవసాయం చేసే 5 ముఖ్యమైన దశలు",
            "materials": "కావలసిన వస్తువులు",
            "video": "వ్యవసాయ వీడియో",
            "listen": "🔊 వినండి",

            "crops": [
                "వరి",
                "పత్తి",
                "మిరప",
                "మొక్కజొన్న"
            ],

            "steps": [
                (
                    "🚜",
                    "పొలం దున్నడం",
                    "కలుపు మొక్కలను తొలగించి నేలను సిద్ధం చేయాలి.",
                    ["🚜 ట్రాక్టర్", "🔧 నాగలి", "🌿 సేంద్రియ ఎరువు"]
                ),

                (
                    "🌱",
                    "విత్తనాల ఎంపిక",
                    "మన ప్రాంతానికి సరిపోయే నాణ్యమైన విత్తనాలను ఎంచుకోవాలి.",
                    ["🌾 విత్తనాలు", "🛍️ విత్తనాల సంచి", "📋 విత్తనాల సమాచారం"]
                ),

                (
                    "🌾",
                    "విత్తనాలు నాటడం",
                    "సరైన దూరంతో విత్తనాలు నాటాలి.",
                    ["🌱 విత్తనాలు", "🚜 విత్తనాలు వేసే పరికరం", "💧 నీరు"]
                ),

                (
                    "💧",
                    "పంట సంరక్షణ",
                    "పంటకు అవసరమైన నీరు అందించి చీడపీడలను గమనించాలి.",
                    ["💧 నీరు", "🌿 సేంద్రియ ఎరువు", "🧰 పనిముట్లు"]
                ),

                (
                    "🌾",
                    "పంట కోత",
                    "పంట పక్వానికి వచ్చినప్పుడు కోసి సురక్షితంగా నిల్వ చేయాలి.",
                    ["🔪 కోత పనిముట్లు", "🚜 హార్వెస్టర్", "🛍️ నిల్వ సంచులు"]
                )
            ]
        },

        "English": {
            "heading": "Farmer's Farming Guide",
            "crop_title": "Select Your Crop",
            "steps_title": "5 Important Farming Steps",
            "materials": "Required Materials",
            "video": "Farming Video",
            "listen": "🔊 Listen",

            "crops": [
                "Rice",
                "Cotton",
                "Chilli",
                "Maize"
            ],

            "steps": [
                (
                    "🚜",
                    "Land Preparation",
                    "Remove weeds and prepare the soil properly.",
                    ["🚜 Tractor", "🔧 Plough", "🌿 Organic manure"]
                ),

                (
                    "🌱",
                    "Seed Selection",
                    "Choose quality seeds suitable for your area.",
                    ["🌾 Seeds", "🛍️ Seed bag", "📋 Seed information"]
                ),

                (
                    "🌾",
                    "Sowing",
                    "Sow seeds using the correct method and spacing.",
                    ["🌱 Seeds", "🚜 Seed drill", "💧 Water"]
                ),

                (
                    "💧",
                    "Crop Maintenance",
                    "Provide water and monitor weeds and pests.",
                    ["💧 Water", "🌿 Organic manure", "🧰 Farming tools"]
                ),

                (
                    "🌾",
                    "Harvesting",
                    "Harvest when mature and store safely.",
                    ["🔪 Harvesting tools", "🚜 Harvester", "🛍️ Storage bags"]
                )
            ]
        },

        "हिन्दी": {
            "heading": "किसानों के लिए खेती की जानकारी",
            "crop_title": "अपनी फसल चुनें",
            "steps_title": "खेती के 5 महत्वपूर्ण चरण",
            "materials": "आवश्यक सामग्री",
            "video": "खेती का वीडियो",
            "listen": "🔊 सुनें",

            "crops": [
                "धान",
                "कपास",
                "मिर्च",
                "मक्का"
            ],

            "steps": [
                (
                    "🚜",
                    "खेत की तैयारी",
                    "खरपतवार हटाकर मिट्टी तैयार करें।",
                    ["🚜 ट्रैक्टर", "🔧 हल", "🌿 जैविक खाद"]
                ),

                (
                    "🌱",
                    "बीज का चयन",
                    "अपने क्षेत्र के लिए अच्छे बीज चुनें।",
                    ["🌾 बीज", "🛍️ बीज की थैली", "📋 बीज की जानकारी"]
                ),

                (
                    "🌾",
                    "बुवाई",
                    "फसल के अनुसार सही तरीके से बीज बोएँ।",
                    ["🌱 बीज", "🚜 बीज मशीन", "💧 पानी"]
                ),

                (
                    "💧",
                    "फसल की देखभाल",
                    "फसल को पानी दें और कीटों पर ध्यान दें।",
                    ["💧 पानी", "🌿 जैविक खाद", "🧰 खेती के औजार"]
                ),

                (
                    "🌾",
                    "कटाई",
                    "फसल पकने पर कटाई करें और सुरक्षित रखें।",
                    ["🔪 कटाई के औजार", "🚜 हार्वेस्टर", "🛍️ भंडारण की थैलियाँ"]
                )
            ]
        }
    }

    # SELECT LANGUAGE CONTENT

    data = content[language]

    st.subheader(data["heading"])
    st.divider()

    # =================================
    # CROP SELECTION
    # =================================

    st.subheader("🌾 " + data["crop_title"])

    crop_icons = ["🌾", "☁️", "🌶️", "🌽"]

    crop_columns = st.columns(4)

    for i, crop in enumerate(data["crops"]):

        with crop_columns[i]:

            st.markdown(
                f"""
                <div style="
                    text-align:center;
                    font-size:32px;
                    padding:8px;
                ">
                    {crop_icons[i]}
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                crop,
                key=f"farming_crop_{i}",
                use_container_width=True
            ):

                st.session_state.selected_farming_crop = i

    # SELECTED CROP

    crop_index = st.session_state.selected_farming_crop

    if not isinstance(crop_index, int) or not 0 <= crop_index < 4:

        crop_index = 0
        st.session_state.selected_farming_crop = 0

    selected_crop = data["crops"][crop_index]

    st.success(f"🌱 Selected Crop: {selected_crop}")

    st.divider()

    # =================================
    # FIVE FARMING STEPS
    # =================================

    st.subheader("📚 " + data["steps_title"])

    for index, step in enumerate(data["steps"]):

        icon, title, description, materials = step

        with st.expander(
            f"{index + 1}. {icon} {title}",
            expanded=(index == 0)
        ):

            st.markdown(f"### {icon} {title}")

            st.write(description)

            st.markdown(
                "#### 🧰 " + data["materials"]
            )

            for item in materials:

                st.write("• " + item)

            # AUDIO BUTTON

            if st.button(
                data["listen"],
                key=f"listen_step_{index}"
            ):

                try:

                    audio = gTTS(
                        text=title + ". " + description,
                        lang=languages[language]
                    )

                    audio_file = BytesIO()

                    audio.write_to_fp(audio_file)

                    audio_file.seek(0)

                    st.audio(
                        audio_file,
                        format="audio/mp3"
                    )

                except Exception as e:

                    st.warning(
                        f"Audio unavailable: {e}"
                    )

    st.divider()

    # =================================
    # FARMING VIDEOS
    # =================================

    st.subheader("🎥 " + data["video"])

    video_queries = {

        "తెలుగు": [
            "వరి సాగు పూర్తి విధానం తెలుగు",
            "పత్తి సాగు విధానం తెలుగు",
            "మిరప సాగు విధానం తెలుగు",
            "మొక్కజొన్న సాగు విధానం తెలుగు"
        ],

        "English": [
            "Rice farming complete guide",
            "Cotton farming complete guide",
            "Chilli farming complete guide",
            "Maize farming complete guide"
        ],

        "हिन्दी": [
            "धान की खेती पूरी जानकारी",
            "कपास की खेती की जानकारी",
            "मिर्च की खेती की जानकारी",
            "मक्का की खेती की जानकारी"
        ]
    }

    video_url = (
        "https://www.youtube.com/results?search_query="
        + quote(video_queries[language][crop_index])
    )

    st.write(
        "🎬 " + selected_crop + " - Farming Videos"
    )

    st.link_button(
        "▶️ Watch Farming Videos",
        video_url,
        use_container_width=True
    )

    # FINAL INFORMATION

    st.info(
        "🌱 Farming information is for general guidance. "
        "Follow local agricultural experts and soil-test recommendations."
    )