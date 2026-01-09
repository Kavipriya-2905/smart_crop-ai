import streamlit as st
import pandas as pd
import numpy as np
import requests
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression
import pyttsx3
import threading

# VOICE
def speak(text):
    def run():
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run).start()

# PAGE CONFIG
st.set_page_config(page_title="Smart Crop AI", page_icon="🌱", layout="centered")

# SESSION STATE
if "temperature" not in st.session_state:
    st.session_state.temperature = None
    st.session_state.humidity = None
    st.session_state.rainfall = None

# STYLE
st.markdown("""
<style>
.result-card {
    background: rgba(0, 0, 0, 0.6);
    color: #ffffff;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 10px;
    font-size: 18px;
}g

/* Background */
.stApp {
    background-image: linear-gradient(rgba(0,0,0,0.45), rgba(0,0,0,0.45)),
    url("https://www.baltana.com/files/wallpapers-23/Grass-Field-Wallpaper-1920x1080-56685.jpg");
    background-size: cover;
    background-position: center;
}

/* Hide Streamlit header */
header {visibility: hidden;}

/* 🔥 FIX ALERT VISIBILITY */
div[data-testid="stAlert"] {
    background-color: rgba(0,0,0,0.75) !important;
    border-radius: 12px !important;
    border: none !important;
}

/* Force alert text to bright white */
div[data-testid="stAlert"] * {
    color: #ffffff !important;
    font-weight: 500;
}

/* Optional: icons brighter */
div[data-testid="stAlert"] svg {
    fill: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)


# LANGUAGE
language = st.selectbox("🌐 Language / மொழி", ["English", "தமிழ்"])

def t(en, ta):
    return en if language == "English" else ta

#TAMIL CROP NAMES
crop_tamil = {
    "rice": "அரிசி",
    "maize": "மக்காச்சோளம்",
    "chickpea": "கொண்டைக்கடலை",
    "kidneybeans": "ராஜ்மா",
    "pigeonpeas": "துவரம்பருப்பு",
    "mothbeans": "மொத் பயறு",
    "mungbean": "பாசிப்பயறு",
    "blackgram": "உளுந்து",
    "lentil": "பருப்பு",
    "pomegranate": "மாதுளை",
    "banana": "வாழைப்பழம்",
    "mango": "மாம்பழம்",
    "grapes": "திராட்சை",
    "watermelon": "தர்பூசணி",
    "muskmelon": "முலாம்பழம்",
    "apple": "ஆப்பிள்",
    "orange": "ஆரஞ்சு",
    "papaya": "பப்பாளி",
    "coconut": "தேங்காய்",
    "cotton": "பருத்தி",
    "jute": "சணல்",
    "coffee": "காபி"
}

#TITLE
st.title(t("🌾 Smart Crop AI Assistant", "🌾 ஸ்மார்ட் பயிர் AI உதவியாளர்"))
st.caption(t(
    "AI based crop, fertilizer & yield advisor",
    "AI அடிப்படையிலான பயிர், உரம் மற்றும் விளைச்சல் ஆலோசனை"
))

#WEATHER API
API_KEY = "95c7b84cf6f7e1a35486424db30991a6"

def get_weather(city):
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        res = requests.get(url, timeout=10)
        data = res.json()
        if data.get("cod") != 200:
            return None
        return (
            float(data["main"]["temp"]),
            float(data["main"]["humidity"]),
            float(data.get("rain", {}).get("1h", 0))
        )
    except:
        return None

#LOCATION
st.subheader(t("📍 Enter Location", "📍 இடத்தை உள்ளிடுக"))
city = st.text_input(t("City / District Name", "நகரம் / மாவட்டம்"))

if st.button(t("🌦 Fetch Real-Time Weather", "🌦 நேரடி வானிலை பெறுக")):
    weather = get_weather(city)
    if weather:
        st.session_state.temperature, st.session_state.humidity, st.session_state.rainfall = weather
        st.success(t("Weather data fetched successfully!", "வானிலை தரவு பெறப்பட்டது!"))
    else:
        st.error(t("Invalid location or API issue!", "தவறான இடம் அல்லது API பிழை!"))

# LOAD DATA
data = pd.read_csv("Crop_recommendation.csv")
X = data.drop("label", axis=1)
y = data["label"]

crop_model = RandomForestClassifier(n_estimators=120, random_state=42)
crop_model.fit(X, y)

yield_model = LinearRegression()
yield_model.fit(X, np.random.randint(2000, 6000, len(X)))

# INPUTS
st.subheader(t("🌱 Soil & Weather Details", "🌱 மண் மற்றும் வானிலை விவரங்கள்"))
st.info(t(
    "Enter soil values manually. Fetch weather to auto-fill climate data.",
    "மண் மதிப்புகளை கைமுறையாக உள்ளிடவும். வானிலைக்கு Fetch பயன்படுத்தவும்."
))

col1, col2 = st.columns(2)

# Soil Inputs
with col1:
    N = st.number_input(t("Nitrogen (N)", "நைட்ரஜன் (N)"), min_value=0, max_value=150)
    P = st.number_input(t("Phosphorus (P)", "பாஸ்பரஸ் (P)"), min_value=0, max_value=150)
    K = st.number_input(t("Potassium (K)", "பொட்டாசியம் (K)"), min_value=0, max_value=200)
    ph = st.number_input(t("Soil pH", "மண் pH"), min_value=0.0, max_value=14.0, step=0.1)

# Weather Inputs
with col2:
    temperature = st.number_input(
        t("Temperature °C", "வெப்பநிலை °C"),
        0.0, 50.0,
        value=st.session_state.temperature if st.session_state.temperature is not None else 0.0,
        step=0.1
    )
    humidity = st.number_input(
        t("Humidity %", "ஈரப்பதம் %"),
        0.0, 100.0,
        value=st.session_state.humidity if st.session_state.humidity is not None else 0.0,
        step=0.1
    )
    rainfall = st.number_input(
        t("Rainfall mm", "மழை அளவு mm"),
        0.0, 300.0,
        value=st.session_state.rainfall if st.session_state.rainfall is not None else 0.0,
        step=0.1
    )

# PREDICTION
if st.button(t("🌾 Get Recommendation", "🌾 பரிந்துரை பெறுக")):

    if N == 0 or P == 0 or K == 0 or ph == 0:
        st.warning(t(
            "Please enter all soil values before prediction.",
            "கணிப்பிற்கு முன் அனைத்து மண் மதிப்புகளையும் உள்ளிடவும்."
        ))
        st.stop()

    input_df = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]], columns=X.columns)
    crop = crop_model.predict(input_df)[0]
    predicted_yield = int(yield_model.predict(input_df)[0])

    display_crop = crop.upper() if language == "English" else crop_tamil.get(crop.lower(), crop)

    st.subheader(t("🌾 Recommended Crop", "🌾 பரிந்துரைக்கப்பட்ட பயிர்"))
    st.markdown(f"<div class='result-card'>{display_crop}</div>", unsafe_allow_html=True)

    st.subheader(t("📊 Expected Yield", "📊 எதிர்பார்க்கப்படும் விளைச்சல்"))
    st.markdown(f"<div class='result-card'>{predicted_yield} kg / acre</div>", unsafe_allow_html=True)

    fert = t("Urea", "யூரியா") if N < 40 else t("DAP", "டிஏபி") if P < 40 else t("NPK (Balanced)", "என்.பி.கே (சமநிலை)")
    st.subheader(t("🌿 Fertilizer Recommendation", "🌿 உரம் பரிந்துரை"))
    st.markdown(f"<div class='result-card'>🌿 {fert}</div>", unsafe_allow_html=True)

    irrigation = t("Moderate irrigation required", "மிதமான பாசனம் தேவை") if rainfall < 150 else t("No irrigation needed", "தற்போது பாசனம் தேவையில்லை")
    st.subheader(t("💧 Irrigation Advice", "💧 பாசன ஆலோசனை"))
    st.markdown(f"<div class='result-card'>💧 {irrigation}</div>", unsafe_allow_html=True)

    pest = t("High pest risk – use neem oil", "அதிக பூச்சி அபாயம் – வேப்ப எண்ணெய் பயன்படுத்தவும்") if humidity > 80 else t("Low pest risk", "குறைந்த பூச்சி அபாயம்")
    st.subheader(t("🐛 Pest Risk", "🐛 பூச்சி அபாயம்"))
    st.markdown(f"<div class='result-card'>🐛 {pest}</div>", unsafe_allow_html=True)

    st.subheader("🔊 Voice Assistant")
    if st.button("🔊 Speak Result"):
        speak(display_crop)
