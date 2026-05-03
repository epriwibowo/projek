import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import os
import time
from datetime import datetime
import base64
from streamlit_js_eval import get_geolocation

# ===============================
# BASE CLASS
# ===============================
class HalamanAplikasi:
    def __init__(self, data_handler=None):
        self.data_handler = data_handler

    def tampilkan(self):
        raise NotImplementedError()

# ===============================
# LOGIN
# ===============================
class Login:
    users = {
        "admin": {"password": "admin", "role": "admin"},
        "aisa": {"password": "aisa", "role": "pegawai"},
    }

    def main(self):
        st.title("alooo ini aplikasi untuk aisa situkang tidurrrr")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = self.users.get(username.lower())
            if user and password == user["password"]:
                st.session_state["login"] = True
                st.session_state["username"] = username
                st.session_state["role"] = user["role"]
                st.rerun()
            else:
                st.error("Login gagal")

# ===============================
# DATA HANDLER
# ===============================
class DataHandler:
    def __init__(self, file_path="data/kehadiran.csv"):
        self.file_path = file_path
        self.init_file()

    def init_file(self):
        if not os.path.exists("data"):
            os.makedirs("data")

        if not os.path.isfile(self.file_path):
            df = pd.DataFrame(columns=[
                "Nama", "Waktu", "Jenis", "Foto", "Lokasi", "Cerita"
            ])
            df.to_csv(self.file_path, index=False)

    def simpan_data(self, nama, jenis, waktu, foto="", lokasi="", cerita=""):
        df = pd.DataFrame([[nama, waktu, jenis, foto, lokasi, cerita]],
                          columns=["Nama", "Waktu", "Jenis", "Foto", "Lokasi", "Cerita"])
        df.to_csv(self.file_path, mode='a', index=False, header=not os.path.isfile(self.file_path))

    def baca_data(self):
        try:
            return pd.read_csv(self.file_path)
        except:
            return pd.DataFrame(columns=["Nama","Waktu","Jenis","Foto","Lokasi","Cerita"])

# ===============================
# FORM ABSENSI
# ===============================
class FormAbsensi(HalamanAplikasi):
    def encode_img(self, file):
        if file:
            return base64.b64encode(file.read()).decode()
        return ""

    def tampilkan(self):
        st.subheader("💌 Absensi Aisa")

        nama = st.text_input("Nama", value=st.session_state.get("username",""))
        jenis = st.selectbox("Aktivitas", ["Bangun", "Tidur"])
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        foto = st.camera_input("📸 Foto")

        lokasi_data = get_geolocation()
        lat = lon = None
        if lokasi_data and lokasi_data.get("coords"):
            lat = lokasi_data["coords"]["latitude"]
            lon = lokasi_data["coords"]["longitude"]

        maps = f"https://maps.google.com/?q={lat},{lon}" if lat else ""

        cerita = st.text_area("💖 Cerita Hari Ini", placeholder="Tulis perasaanmu hari ini...")

        if st.button("Kirim"):
            if not nama:
                st.warning("Nama wajib diisi")
                return
            if foto is None:
                st.warning("Foto wajib")
                return

            foto_b64 = self.encode_img(foto)

            self.data_handler.simpan_data(
                nama, jenis, waktu, foto_b64, maps, cerita
            )

            st.success("Berhasil disimpan 💕")
            time.sleep(1)
            st.rerun()

# ===============================
# RIWAYAT
# ===============================
class RiwayatAbsensi(HalamanAplikasi):
    def tampilkan(self):
        st.subheader("📖 Riwayat")

        df = self.data_handler.baca_data()
        if df.empty:
            st.info("Belum ada data")
            return

        for _, row in df[::-1].iterrows():
            with st.expander(f"{row['Nama']} - {row['Jenis']}"):
                st.write(f"🕒 {row['Waktu']}")

                if row["Lokasi"]:
                    st.markdown(f"[📍 Lokasi]({row['Lokasi']})")

                if row["Foto"]:
                    st.image(base64.b64decode(row["Foto"]))

                if row["Cerita"]:
                    st.markdown(f"💖 {row['Cerita']}")

# ===============================
# TENTANG
# ===============================
class Tentang(HalamanAplikasi):
    def tampilkan(self):
        st.markdown("""
### 💕 Tentang Aplikasi

Aplikasi ini untuk mencatat  
tidur & bangun + cerita harian Aisa.

> "Hal kecil juga pantas dikenang."
""")

# ===============================
# MAIN
# ===============================
def main():
    st.set_page_config(layout="centered")

    # 🌸 CSS FEMINIS
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg,#ffe6f0,#fff0f5);
    }
    h1,h2,h3 {color:#d63384;}
    .stButton>button {
        background:linear-gradient(45deg,#ff9a9e,#fecfef);
        color:white;
        border-radius:20px;
        border:none;
    }
    textarea {
        background:#fffafa !important;
        border-radius:10px;
    }
    </style>
    """, unsafe_allow_html=True)

    if "login" not in st.session_state:
        st.session_state["login"] = False

    if not st.session_state["login"]:
        Login().main()
        return

    st.sidebar.write(f"👤 {st.session_state['username']}")

    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    menu = option_menu(
        "Menu",
        ["Home","Data","Riwayat","Tentang"],
        icons=["house","pencil","book","info"]
    )

    handler = DataHandler()

    pages = {
        "Home": lambda: st.write("💖 Selamat datang"),
        "Data": FormAbsensi(handler),
        "Riwayat": RiwayatAbsensi(handler),
        "Tentang": Tentang()
    }

    halaman = pages[menu]
    if callable(halaman):
        halaman()
    else:
        halaman.tampilkan()

if __name__ == "__main__":
    main()