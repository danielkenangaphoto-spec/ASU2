import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import folium
from streamlit_folium import st_folium
from streamlit_js_eval import get_geolocation
import datetime

st.set_page_config(page_title="Monitoring Air", layout="wide")

st.title("🌊 Sistem Monitoring Kualitas Air")

# -----------------------
# 1. Koneksi ke Google Sheets
# -----------------------
scope = ["https://spreadsheets.google.com/feeds",
         "https://www.googleapis.com/auth/spreadsheets",
         "https://www.googleapis.com/auth/drive.file",
         "https://www.googleapis.com/auth/drive"]

creds = ServiceAccountCredentials.from_json_keyfile_dict(
    st.secrets["gcp_service_account"], scope
)

client = gspread.authorize(creds)

# Pastikan nama sheet sesuai dengan Google Sheets kamu
SHEET_NAME = "Monitoring Air"
try:
    sheet = client.open(SHEET_NAME).sheet1
except:
    st.error(f"Tidak bisa membuka Google Sheet dengan nama **{SHEET_NAME}**. Pastikan sudah dibuat dan dishare ke: {st.secrets['gcp_service_account']['client_email']}")
    st.stop()

# -----------------------
# 2. Form Input Data
# -----------------------
st.subheader("📌 Input Data Kualitas Air")

with st.form("data_form", clear_on_submit=True):
    ph = st.number_input("Nilai pH", min_value=0.0, max_value=14.0, step=0.1)
    suhu = st.number_input("Suhu Air (°C)", min_value=0.0, step=0.1)
    tds = st.number_input("TDS (ppm)", min_value=0.0, step=0.1)
    kekeruhan = st.number_input("Kekeruhan (NTU)", min_value=0.0, step=0.1)

    # Default koordinat kosong
    if "latitude" not in st.session_state:
        st.session_state["latitude"] = None
    if "longitude" not in st.session_state:
        st.session_state["longitude"] = None

    # Tombol ambil lokasi otomatis
    if st.form_submit_button("📍 Ambil Lokasi Otomatis"):
        loc = get_geolocation()
        if loc:
            st.session_state["latitude"] = loc["coords"]["latitude"]
            st.session_state["longitude"] = loc["coords"]["longitude"]
            st.success(f"Lokasi terdeteksi ✅: {st.session_state['latitude']}, {st.session_state['longitude']}")
        else:
            st.warning("Lokasi tidak terdeteksi. Coba ulang atau aktifkan GPS.")

    # Jika sudah ada koordinat
    if st.session_state["latitude"] and st.session_state["longitude"]:
        st.map(data={"lat": [st.session_state["latitude"]],
                     "lon": [st.session_state["longitude"]]})

    submitted = st.form_submit_button("✅ Simpan Data")

    if submitted:
        if not st.session_state["latitude"] or not st.session_state["longitude"]:
            st.error("Lokasi belum terdeteksi, silakan klik 'Ambil Lokasi Otomatis'.")
        else:
            waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            data = [waktu, ph, suhu, tds, kekeruhan,
                    st.session_state["latitude"], st.session_state["longitude"]]
            sheet.append_row(data)
            st.success("Data berhasil disimpan ke Google Sheets ✅")

# -----------------------
# 3. Menampilkan Peta Lokasi Terakhir
# -----------------------
st.subheader("🗺️ Lokasi Terakhir")

if st.session_state["latitude"] and st.session_state["longitude"]:
    m = folium.Map(location=[st.session_state["latitude"], st.session_state["longitude"]], zoom_start=15)
    folium.Marker(
        [st.session_state["latitude"], st.session_state["longitude"]],
        tooltip="Lokasi Pengambilan Sampel"
    ).add_to(m)

    st_folium(m, width=700, height=500)
else:
    st.info("Belum ada lokasi yang terdeteksi.")
