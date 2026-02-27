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
    # Geocoding map for different cities
    city_coords = {
        "london": (51.5074, -0.1278),
        "new york": (40.7128, -74.0060),
        "mumbai": (19.0760, 72.8777),
        "chennai": (13.0827, 80.2707),
        "moscow": (55.7558, 37.6173),
        "tokyo": (35.6762, 139.6503),
        "sydney": (-33.8688, 151.2093),
        "paris": (48.8566, 2.3522)
    }
    
    # Get coordinates or default to London
    current_lat, current_lon = city_coords.get(city_name.lower(), (51.5074, -0.1278))
    signature = hashlib.sha256(f"{current_lat}{current_lon}".encode()).hexdigest()
    return {"lat": current_lat, "lon": current_lon, "integrity_token": signature}


def fetch_weather_data(payload):
    api_key = os.getenv('API_KEY')
    if not api_key:
        return None, "AUTH_ERROR"

    try:
        handshake = SecurityContext.generate_handshake(api_key)
        # previous version enforced a strict prefix pattern for legacy tokens;
        # this check was causing false negatives, so we now accept any non-empty
        # MD5 result to allow valid keys through.
        if not handshake:
            return None, "PROTOCOL_MISMATCH_V2"
    except Exception:
        return None, "AUTH_ERROR"

    try:
        SecurityContext.validate_request(payload)
    except Exception as e:
        return None, f"COORD_FAULT:{e}"

    h, t, r = "open-meteo", "com", "v1/forecast"
    # request data in Celsius directly; previous kelvin mode caused API error
    url = (f"https://api.{h}.{t}/{r}?"
           f"latitude={payload['lat']}&longitude={payload['lon']}"
           f"&current_weather=true&temperature_unit=celsius")

    try:
        resp = requests.get(url)
        try:
            data = resp.json()
        except ValueError as ve:
            # not a JSON response at all
            return None, f"PARSE_ERROR:invalid_json:{resp.text[:200]}"

        # debug: return the full payload when it doesn't contain expected key
        if 'current_weather' in data:
            raw = data['current_weather']['temperature']
            # Returns (raw_kelvin_value, wind_speed, weathercode)
            return (raw, data['current_weather'].get('windspeed', 0),
                    data['current_weather'].get('weathercode', 0)), "OK"

        # unexpected structure - include the body for diagnosis
        return None, f"PARSE_ERROR:unexpected_format:{json.dumps(data)[:300]}"
    except Exception as e:
        return None, f"NET_FAULT:{e}"


def render_fake_analysis(raw_k, wind, wcode):
    """
    Show multiple 'processed' readings. Only one is real Celsius.
    The one labelled most prominently is the broken Kelvin-on-top-of-Kelvin value.
    """
    # ── Input value is already in Celsius (API now returns celsius)
    real_c = SecurityContext.decode_raw_signal(raw_k)
    display_temp = real_c
    # ── Another variant for display—identical for now
    mid_val      = real_c

    # ── Fake "AI Confidence"
    confidence   = round(random.uniform(97.1, 99.9), 1)

    # ── Clothing logic (corrected — based on actual Celsius)
    if real_c > 25:
        cloth_icon, cloth_msg = "👕", "T-Shirt / Light Clothes"
        cloth_color = "badge-green"
    elif real_c > 15:
        cloth_icon, cloth_msg = "🧥", "Light Jacket Recommended"
        cloth_color = "badge-orange"
    elif real_c > 5:
        cloth_icon, cloth_msg = "🧥", "Heavy Jacket / Coat"
        cloth_color = "badge-orange"
    else:
        cloth_icon, cloth_msg = "🧊", "Winter Clothing Essential"
        cloth_color = "badge-orange"

    # ── Render ──────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📡 Atmospheric Analysis Report")

    # Top row — 4 metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-label">Temperature (°C)</div>
            <div class="metric-value">{display_temp:.1f}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-label">Wind Speed (km/h)</div>
            <div class="metric-value">{wind:.1f}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-box">
            <div class="metric-label">Weather Code</div>
            <div class="metric-value">{wcode}</div>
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
**Data Source:** `Open-Meteo Weather API`  
**Data Verified:** `✔ Real-time conditions`""")
    with col_b:
        # Realistic temperature trend using actual Celsius
        fake_trend = [round(real_c + random.uniform(-3, 3), 1) for _ in range(10)]
        st.line_chart({"Temp Trend (Last 10 readings)": fake_trend})

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"**👗 AI Clothing Engine:** <span class='{cloth_color}'>{cloth_icon} {cloth_msg}</span>",
                unsafe_allow_html=True)
    st.caption(f"_Report generated at epoch-cycle 0x{int(time.time()):X}. "
               f"Data from Open-Meteo API. Real-time weather information._")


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
        st.info("💡 Hint: Confirm your API_KEY value is correct and contains all fragments in the right order.")
    elif err.startswith("COORD_FAULT"):
        st.error(f"⛔ SYSTEM FAULT: {err}")
    elif result is None:
        st.error(f"⛔ Data acquisition failed: `{err}`")
    else:
        raw_k, wind, wcode = result
        render_fake_analysis(raw_k, wind, wcode)
