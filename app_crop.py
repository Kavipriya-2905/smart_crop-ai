import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression
import pyttsx3

#voice
import threading
def speak(text):
    def run():
        engine = pyttsx3.init('sapi5')
        engine.say(text)
        engine.runAndWait()
    t = threading.Thread(target=run)
    t.start()
# page configuration
st.set_page_config(page_title="Smart Crop AI", page_icon="🌱")

# background
st.markdown("""
<style>
.result-card {
    background: rgba(0, 0, 0, 0.6);
    color: white;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 10px;
}
/* Main background */
.stApp {
    background-image: linear-gradient(
        rgba(0,0,0,0.45),
        rgba(0,0,0,0.45)
    ),
    url("https://www.baltana.com/files/wallpapers-23/Grass-Field-Wallpaper-1920x1080-56685.jpg");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
}

/* Content card */
.block-container {
    background-color:light green;
    padding: 2.5rem;
    border-radius: 18px;
    margin-top: 40px;
}

/* Hide streamlit header */
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)
# language toggle
language = st.selectbox("🌐 Language / மொழி", ["English", "தமிழ்"])

def t(en, ta):
    return en if language == "English" else ta

# title
st.title(t("🌾 Smart Crop AI Assistant", "🌾 ஸ்மார்ட் பயிர் AI உதவியாளர்"))
st.caption(t(
    "AI based crop, fertilizer & yield advisor",
    "AI அடிப்படையிலான பயிர், உரம் மற்றும் விளைச்சல் ஆலோசனை"
))

# load data
data = pd.read_csv("Crop_recommendation.csv")

X = data.drop("label", axis=1)
y = data["label"]

crop_model = RandomForestClassifier(n_estimators=120, random_state=42)
crop_model.fit(X, y)

# Yield model (simple demo)
yield_model = LinearRegression()
yield_model.fit(X, np.random.randint(2000, 6000, len(X)))

# inputs
st.subheader(t("🌱 Enter Soil & Weather Details", "🌱 மண் மற்றும் வானிலை விவரங்கள்"))

col1, col2 = st.columns(2)

with col1:
    N = st.number_input("Nitrogen (N)", 0, 150, 60)
    P = st.number_input("Phosphorus (P)", 0, 150, 40)
    K = st.number_input("Potassium (K)", 0, 200, 40)
    ph = st.number_input(t("Soil pH", "மண் pH"), 0.0, 14.0, 6.5)

with col2:
    temperature = st.number_input(t("Temperature °C", "வெப்பநிலை °C"), 0.0, 50.0, 27.0)
    humidity = st.number_input(t("Humidity %", "ஈரப்பதம் %"), 0.0, 100.0, 70.0)
    rainfall = st.number_input(t("Rainfall mm", "மழை அளவு mm"), 0.0, 300.0, 120.0)

# prediction
if st.button(t("🌾 Get Recommendation", "🌾 பரிந்துரை பெறுக")):
    input_df = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]],columns=X.columns)

    crop = crop_model.predict(input_df)[0]
    predicted_yield = int(yield_model.predict(input_df)[0])

    # Result Card - Crop
    st.subheader(t("🌾 Recommended Crop", "🌾 பரிந்துரைக்கப்பட்ட பயிர்"))
    st.markdown(f"""
    <div class="result-card">
    {crop.upper()}
    </div>
    """, unsafe_allow_html=True)

    # Result Card - Yield
    st.subheader(t("📊 Expected Yield", "📊 எதிர்பார்க்கப்படும் விளைச்சல்"))
    st.markdown(f"""
    <div class="result-card">
    {predicted_yield} kg / acre
    </div>
    """, unsafe_allow_html=True)

    # Fertilizer logic
    if N < 40:
        fert = t("Urea", "யூரியா")
    elif P < 40:
        fert = t("DAP", "டிஏபி")
    else:
        fert = t("NPK (Balanced)", "என்.பி.கே (சமநிலை)")

    st.subheader(t("🌿 Fertilizer Recommendation", "🌿 உரம் பரிந்துரை"))
    st.markdown(f"""
    <div class="result-card">
    🌿 {fert}
    </div>
    """, unsafe_allow_html=True)


    # Irrigation
    st.subheader(t("💧 Irrigation Advice", "💧 பாசன ஆலோசனை"))
    irrigation_text = t("No irrigation needed now", "தற்போது பாசனம் தேவையில்லை") if rainfall > 150 else t("Moderate irrigation required", "மிதமான பாசனம் தேவை")
    st.markdown(f"""
    <div class="result-card">
    💧 {irrigation_text}
    </div>
    """, unsafe_allow_html=True)


    # Pest risk
    st.subheader(t("🐛 Pest Risk", "🐛 பூச்சி அபாயம்"))
    pest_text = t("High pest risk – use neem oil", "அதிக பூச்சி அபாயம் – வேப்ப எண்ணெய் பயன்படுத்தவும்") if humidity > 80 else t("Low pest risk", "குறைந்த பூச்சி அபாயம்")
    st.markdown(f"""
    <div class="result-card">
    🐛 {pest_text}
    </div>
    """, unsafe_allow_html=True)

    # voice output
    voice_text = t(
        f"The recommended crop is {crop}. Expected yield is {predicted_yield} kilograms per acre.",
        f"பரிந்துரைக்கப்பட்ட பயிர் {crop}. எதிர்பார்க்கப்படும் விளைச்சல் {predicted_yield} கிலோ."
    )
    st.markdown("### 🔊 Voice Assistant")
    if st.button("🔊 Speak Result", "🔊 குரல் வெளியீடு"):
        speak(voice_text)