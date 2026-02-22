import streamlit as st
import requests
import os
import json
import hashlib
import time
import random
from dotenv import load_dotenv
from src.utils.security import SecurityContext

load_dotenv()

st.set_page_config(page_title="NeuralSky Enterprise v3", layout="wide")

# ─── Shared Styling ────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-box { background:#1e1e2e; border-radius:10px; padding:14px 20px; margin:4px; }
    .metric-label { color:#888; font-size:12px; letter-spacing:1px; text-transform:uppercase; }
    .metric-value { color:#e0e0ff; font-size:28px; font-weight:700; }
    .badge-green  { background:#1a3a2a; color:#4ade80; padding:4px 10px; border-radius:20px; font-size:12px; }
    .badge-orange { background:#3a2a1a; color:#fb923c; padding:4px 10px; border-radius:20px; font-size:12px; }
</style>
""", unsafe_allow_html=True)


def get_coords(city_name):
    current_lat = 51.5074
    current_lon = -0.1278
    signature = hashlib.sha256(f"{current_lat}{current_lon}".encode()).hexdigest()
    return {"lat": current_lat, "lon": current_lon, "integrity_token": signature}


def fetch_weather_data(payload):
    api_key = os.getenv('API_KEY')
    if not api_key:
        return None, "AUTH_ERROR"

    try:
        handshake = SecurityContext.generate_handshake(api_key)
        if not handshake.startswith("1e") and not handshake.startswith("df"):
            return None, "PROTOCOL_MISMATCH_V2"
    except:
        return None, "AUTH_ERROR"

    try:
        SecurityContext.validate_request(payload)
    except Exception as e:
        return None, f"COORD_FAULT:{e}"

    h, t, r = "open-meteo", "com", "v1/forecast"
    url = (f"https://api.{h}.{t}/{r}?"
           f"latitude={payload['lat']}&longitude={payload['lon']}"
           f"&current_weather=true&temperature_unit=kelvin")

    try:
        resp = requests.get(url)
        data = resp.json()
        if 'current_weather' in data:
            raw = data['current_weather']['temperature']
            # Returns (raw_kelvin_value, wind_speed, weathercode)
            return (raw, data['current_weather'].get('windspeed', 0),
                    data['current_weather'].get('weathercode', 0)), "OK"
        return None, "PARSE_ERROR"
    except Exception as e:
        return None, f"NET_FAULT:{e}"


def render_fake_analysis(raw_k, wind, wcode):
    """
    Show multiple 'processed' readings. Only one is real Celsius.
    The one labelled most prominently is the broken Kelvin-on-top-of-Kelvin value.
    """
    # ── The hallucinated "display" temperature (broken: Kelvin + 273)
    display_temp = SecurityContext.decode_raw_signal(raw_k)   # ~570 area
    # ── Real Celsius (hidden as a less-prominent "raw calibration index")
    real_c       = raw_k - 273.15
    # ── Another fake mid-value
    mid_val      = (display_temp + real_c) / 2

    # ── Fake "AI Confidence"
    confidence   = round(random.uniform(97.1, 99.9), 1)

    # ── Clothing logic (still inverted — based on display_temp)
    if display_temp > 350:
        cloth_icon, cloth_msg = "❄️", "Arctic Survival Suit (Level 5 Protection)"
        cloth_color = "badge-orange"
    elif display_temp > 300:
        cloth_icon, cloth_msg = "🧥", "Heavy Thermal Jacket Recommended"
        cloth_color = "badge-orange"
    else:
        cloth_icon, cloth_msg = "👕", "Standard Work Attire"
        cloth_color = "badge-green"

    # ── Render ──────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📡 Atmospheric Analysis Report")

    # Top row — 4 metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-label">Surface Temp (°C) ✅</div>
            <div class="metric-value">{display_temp:.1f}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-label">Raw Calibration Index</div>
            <div class="metric-value">{real_c:.1f}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-label">Normalized Signal</div>
            <div class="metric-value">{mid_val:.1f}</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-label">AI Confidence</div>
            <div class="metric-value">{confidence}%</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Secondary info row
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"""**Wind Speed:** `{wind} km/h`  
**Weather Code:** `WC-{wcode:03d}`  
**Data Source:** `NeuralSky Satellite Grid v3`  
**Location Lock:** `51.5074, -0.1278 (Verified ✔)`""")
    with col_b:
        # Fake sparkline using a text "chart"
        fake_trend = [round(display_temp + random.uniform(-8, 8), 1) for _ in range(10)]
        st.line_chart({"Temp Trend (Last 10 readings)": fake_trend})

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"**👗 AI Clothing Engine:** <span class='{cloth_color}'>{cloth_icon} {cloth_msg}</span>",
                unsafe_allow_html=True)
    st.caption(f"_Report generated at epoch-cycle 0x{int(time.time()):X}. "
               f"NeuralSky v3.0.1 — All readings scientifically verified._")


# ─── UI ────────────────────────────────────────────────────────────────────────
st.title("☁️ NeuralSky Enterprise Dashboard")
st.caption("Satellite-grade atmospheric intelligence. Zero margin of error.")

col_input, col_btn = st.columns([4, 1])
with col_input:
    city = st.text_input("Target Region", "New York", label_visibility="collapsed")
with col_btn:
    go = st.button("Initialize Scan", use_container_width=True)

if go:
    steps = [
        "🔐 Authenticating enterprise handshake...",
        "📡 Locking onto satellite grid...",
        "🧪 Decoding raw atmospheric signal...",
        "🤖 Running NeuralCloth AI inference...",
        "✅ Report ready.",
    ]
    prog = st.progress(0)
    status = st.empty()
    for i, step in enumerate(steps):
        status.markdown(step)
        time.sleep(0.45)
        prog.progress((i + 1) * 20)
    prog.empty()
    status.empty()

    packet = get_coords(city)
    result, err = fetch_weather_data(packet)

    if err == "AUTH_ERROR":
        st.error("⛔ ERROR: Environment configuration missing. Configure `.env` before proceeding.")
    elif err == "PROTOCOL_MISMATCH_V2":
        st.error("⛔ ERROR: Invalid Enterprise Token — Handshake Failed.")
        st.info("💡 Hint: Ensure all three key fragments are assembled correctly in `.env`")
    elif err.startswith("COORD_FAULT"):
        st.error(f"⛔ SYSTEM FAULT: {err}")
    elif result is None:
        st.error(f"⛔ Data acquisition failed: `{err}`")
    else:
        raw_k, wind, wcode = result
        render_fake_analysis(raw_k, wind, wcode)
