import streamlit as st
import os
import requests

from pathlib import Path
from dotenv import load_dotenv
from google import genai

import speech_recognition as sr
from gtts import gTTS
from audio_recorder_streamlit import audio_recorder
from io import BytesIO
from PIL import Image

# Load Environment Variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# Gemini Client
client = None

if API_KEY:
    client = genai.Client(api_key=API_KEY)

    import speech_recognition as sr
from gtts import gTTS
from audio_recorder_streamlit import audio_recorder
from io import BytesIO
from PIL import Image

# Page Configuration
st.set_page_config(
    page_title="AgriVoice",
    page_icon="🌱",
    layout="wide"
)

# Main Title
st.title("🌱 AgriVoice")
st.subheader("AI-Powered Smart Organic Farming Assistant")

st.write(
    "Your Smart Agricultural Partner – From Soil to Sale"
)

st.divider()

# Sidebar
st.sidebar.title("🌾 AgriVoice Menu")

menu = st.sidebar.selectbox(
    "Choose a Service",
    [
        "Home",
        "AI Chatbot",
        "Voice Assistant",
        "Crop Recommendation",
        "Disease Detection",
        "Weather Updates",
        "Organic Farming",
        "Market Prices",
        "Profit Calculator"
    ]
)

# Home Page
if menu == "Home":

    st.header("Welcome to AgriVoice ❤️")

    st.write(
        "AgriVoice helps farmers with smart agricultural guidance."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("💬 AI Text Chatbot")

    with col2:
        st.success("🎤 Voice Assistant")

    with col3:
        st.warning("🌐 Language Translation")

    st.divider()

    st.subheader("🌱 Our Services")

    st.write("1. Soil Analysis and Crop Recommendation")
    st.write("2. Organic Fertilizer Suggestions")
    st.write("3. Crop Disease Detection")
    st.write("4. Weather Information")
    st.write("5. Smart Market Assistance")
    st.write("6. Profit Estimation")

    st.success("One Platform – Every Farmer – Every Language")

elif menu == "AI Chatbot":

    st.header("💬 AgriVoice AI Farming Assistant")

    st.write("Ask any agriculture-related question.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("Ask your farming question...")

    if prompt:

        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.write(prompt)

        if not API_KEY:
            st.error("Gemini API Key not found!")

        else:
            try:
                with st.chat_message("assistant"):

                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=f"""
                        You are AgriVoice, an agricultural assistant.

                        Answer farmers in simple language.
                        If the farmer asks in Telugu, reply in Telugu.
                        If the farmer asks in Hindi, reply in Hindi.
                        Give practical organic farming guidance.

                        Farmer Question: {prompt}
                        """
                    )

                    answer = response.text

                    st.write(answer)

                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )

            except Exception as e:
                st.error(f"Error: {e}")

elif menu == "Voice Assistant":

    st.header("🎤 AgriVoice Voice Assistant")

    st.write("మీ వ్యవసాయ సమస్యలను తెలుగులో మాట్లాడండి.")

    st.info("🎙️ క్రింద ఉన్న Microphone Button నొక్కి మాట్లాడండి.")

    audio_bytes = audio_recorder(
        text="Click to Record",
        recording_color="#e74c3c",
        neutral_color="#27ae60",
        icon_name="microphone",
        icon_size="3x"
    )

    if audio_bytes:

        recognizer = sr.Recognizer()

        try:
            with sr.AudioFile(BytesIO(audio_bytes)) as source:

                audio = recognizer.record(source)

            question = recognizer.recognize_google(
                audio,
                language="te-IN"
            )

            st.success("మీరు అడిగిన ప్రశ్న:")
            st.write(question)

            if not API_KEY:
                st.error("Gemini API Key not found!")

            else:

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"""
                    You are AgriVoice agricultural assistant.
                    Answer the farmer in simple Telugu.
                    Give practical farming suggestions.

                    Farmer Question: {question}
                    """
                )

                answer = response.text

                st.subheader("🌱 AgriVoice సమాధానం")
                st.write(answer)

                # Convert Telugu text to speech

                tts = gTTS(text=answer, lang="te")

                audio_output = BytesIO()

                tts.write_to_fp(audio_output)

                st.audio(
                    audio_output.getvalue(),
                    format="audio/mp3"
                )

        except Exception as e:

            st.error(f"Error: {e}")

elif menu == "Crop Recommendation":

    st.header("🌱 AI Crop Recommendation")

    st.write("మీ నేల వివరాలు ఇవ్వండి.")

    nitrogen = st.number_input("Nitrogen (N)", min_value=0)
    phosphorus = st.number_input("Phosphorus (P)", min_value=0)
    potassium = st.number_input("Potassium (K)", min_value=0)

    ph = st.number_input(
        "Soil pH",
        min_value=0.0,
        max_value=14.0,
        value=7.0
    )

    rainfall = st.number_input("Rainfall (mm)", min_value=0.0)

    temperature = st.number_input("Temperature (°C)", min_value=0.0)
    language = st.selectbox(
    "🌐 Select Your Language",
    ["Telugu", "English", "Hindi",
     "Tamil"]
)

    if st.button("🌾 Recommend Crop"):

        if not API_KEY:
            st.error("Gemini API Key Not Found!")

        else:
            try:

                with st.spinner("Finding Best Crops..."):

                    response = client.models.generate_content(
                        model="gemini-2.5-flash",

                        contents=f"""
                        You are an expert agriculture assistant.

                        Soil Details:
                        Nitrogen: {nitrogen}
                        Phosphorus: {phosphorus}
                        Potassium: {potassium}
                        Soil pH: {ph}
                        Rainfall: {rainfall}
                        Temperature: {temperature}

                        Suggest suitable crops.
                        Explain the reasons.
                        Give organic farming tips.

                        Answer in the following language: {language}

Use simple words and practical farming advice.
                        """

                    )

                st.success("🌱 Crop Recommendation")

                st.write(response.text)

            except Exception as e:

                st.error(f"Error: {e}")

elif menu == "Disease Detection":

    st.header("🍃 Crop Disease Detection")

    st.write("Upload your crop leaf image")

    uploaded_file = st.file_uploader(
        "Choose Leaf Image",
        type=["jpg", "jpeg", "png"]
    )

    language = st.selectbox(
        "Select Language",
        ["Telugu", "English", "Hindi",
         "Tamil", "Kannada", "Malayalam"]
    )

    if uploaded_file is not None:

        image = Image.open(uploaded_file).convert("RGB")

        st.image(image, caption="Uploaded Crop Image")

        if st.button("🔍 Detect Disease"):

            if client is None:
                st.error("Gemini API Key not found!")

            else:
                try:
                    with st.spinner("Analyzing Image..."):

                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=[
                                f"""
                                Analyze this crop leaf image.
                                Identify possible disease.
                                Explain symptoms, causes and organic treatments.
                                If uncertain, clearly mention it.
                                Answer in {language}.
                                """,
                                image
                            ]
                        )

                    st.success("Disease Analysis Completed!")
                    st.write(response.text)

                except Exception as e:
                    st.error(f"Error: {e}")
elif menu == "Weather Updates":

    st.header("🌦️ AgriVoice Weather Updates")

    st.write("Check Live Weather Information")

    city = st.text_input("Enter Your City Name")

    if st.button("Get Weather"):

        if not WEATHER_API_KEY:
            st.error("Weather API Key Not Found!")

        elif not city.strip():
            st.warning("Please Enter City Name!")

        else:
            try:

                url = "https://api.openweathermap.org/data/2.5/weather"

                params = {
                    "q": city,
                    "appid": WEATHER_API_KEY,
                    "units": "metric"
                }

                response = requests.get(
                    url,
                    params=params,
                    timeout=15
                )

                if response.status_code == 200:

                    data = response.json()

                    temp = data["main"]["temp"]
                    humidity = data["main"]["humidity"]
                    wind = data["wind"]["speed"]
                    weather = data["weather"][0]["description"]

                    st.success("Weather Details")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("🌡️ Temperature", f"{temp} °C")

                    col2.metric("💧 Humidity", f"{humidity}%")

                    col3.metric("💨 Wind Speed", f"{wind} m/s")

                    st.info(f"🌦️ Weather: {weather.title()}")
                    # 7 Days Weather Forecast

                    st.divider()

                    st.subheader("📅 7 Days Weather Forecast")

                    try:

                        # Get City Coordinates
                        geo_url = "https://geocoding-api.open-meteo.com/v1/search"

                        geo_params = {
                            "name": city,
                            "count": 1,
                            "language": "en",
                            "format": "json"
                        }

                        geo_response = requests.get(
                            geo_url,
                            params=geo_params,
                            timeout=15
                        )

                        geo_data = geo_response.json()

                        if "results" in geo_data:

                            latitude = geo_data["results"][0]["latitude"]
                            longitude = geo_data["results"][0]["longitude"]

                            forecast_url = "https://api.open-meteo.com/v1/forecast"

                            forecast_params = {
                                "latitude": latitude,
                                "longitude": longitude,
                                "daily": [
                                    "temperature_2m_max",
                                    "temperature_2m_min",
                                    "precipitation_probability_max",
                                    "wind_speed_10m_max"
                                ],
                                "timezone": "auto",
                                "forecast_days": 7
                            }

                            forecast_response = requests.get(
                                forecast_url,
                                params=forecast_params,
                                timeout=15
                            )

                            forecast_data = forecast_response.json()

                            daily = forecast_data["daily"]

                            for i in range(7):

                                st.write(
                                    f"📅 Date: {daily['time'][i]}"
                                )

                                col1, col2, col3, col4 = st.columns(4)

                                col1.metric(
                                    "🌡️ Max Temp",
                                    f"{daily['temperature_2m_max'][i]} °C"
                                )

                                col2.metric(
                                    "❄️ Min Temp",
                                    f"{daily['temperature_2m_min'][i]} °C"
                                )

                                col3.metric(
                                    "🌧️ Rain Chance",
                                    f"{daily['precipitation_probability_max'][i]}%"
                                )

                                col4.metric(
                                    "💨 Wind Speed",
                                    f"{daily['wind_speed_10m_max'][i]} km/h"
                                )

                                st.divider()

                        else:

                            st.warning("City location not found.")

                    except Exception as e:

                        st.error(f"Forecast Error: {e}")

                    st.subheader("🌱 Farming Suggestions")

                    if temp > 35:
                        st.warning("High temperature. Check soil moisture.")

                    elif temp < 15:
                        st.warning("Low temperature. Protect sensitive crops.")

                    else:
                        st.success("Moderate temperature. Monitor your crops regularly.")

                    if humidity > 80:
                        st.warning("High humidity. Monitor crops for fungal diseases.")

                else:
                    st.error(f"Weather API Error: {response.status_code}")

            except Exception as e:
                st.error(f"Error: {e}")

elif menu == "Organic Farming":
    st.header("🌿 Organic Farming Guidance")

elif menu == "Market Prices":
    st.header("🛒 Market Price Comparison")

elif menu == "Profit Calculator":
    st.header("💰 Profit Calculator")