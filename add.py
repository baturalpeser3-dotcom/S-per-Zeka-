
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO

# =====================================
# SAYFA AYARLARI
# =====================================

st.set_page_config(
    page_title="Süper Zeka AI",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ Süper Zeka AI")
st.write("Akıllı sohbet, görsel tanıma ve belge analizi.")

# =====================================
# MODEL SIRALAMASI
# =====================================

MODELLER = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite"
]

# =====================================
# OTURUM HAFIZASI
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "attachment" not in st.session_state:
    st.session_state.attachment = None

if "file_uploader" not in st.session_state:
    st.session_state.file_uploader = None

# =====================================
# YENİ SOHBET
# =====================================

def yeni_sohbet():
    st.session_state.messages = []
    st.session_state.attachment = None
    st.session_state.file_uploader = None

# =====================================
# API BAĞLANTISI
# =====================================

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    client = None

# =====================================
# SİSTEM TALİMATI
# =====================================

SISTEM_TALIMATI = """
Sen Süper Zeka AI isimli gelişmiş bir yapay zekâsın.

- Türkçe konuş.
- Önceki konuşmaları dikkate al.
- Kullanıcının gönderdiği görselleri analiz et.
- Aynı görsel hakkında sonraki soruları da cevapla.
- PDF ve metin belgelerini incele.
- Açık, doğru ve anlaşılır cevaplar ver.
- Bilmediğin bilgileri uydurma.
- Yardımcı, hızlı ve nazik ol.
"""

# =====================================
# YAN MENÜ
# =====================================

with st.sidebar:

    st.header("📁 Dosya ve Görsel Yükleme")

    uploaded_file = st.file_uploader(
        "Görsel veya belge seç",
        type=[
            "png", "jpg", "jpeg", "webp",
            "pdf", "txt", "csv"
        ],
        key="file_uploader"
    )

    if uploaded_file is not None:

        yeni_veri = uploaded_file.getvalue()

        eski = st.session_state.attachment

        if (
            eski is None
            or eski["name"] != uploaded_file.name
            or eski["data"] != yeni_veri
        ):

            st.session_state.attachment = {
                "name": uploaded_file.name,
                "data": yeni_veri,
                "type": uploaded_file.type
            }

    if st.session_state.attachment:

        dosya = st.session_state.attachment

        st.success("📎 " + dosya["name"])

        if dosya["type"].startswith("image/"):

            try:
                resim = Image.open(
                    BytesIO(dosya["data"])
                )

                st.image(
                    resim,
                    caption="Yüklenen görsel",
                    use_container_width=True
                )

            except Exception:
                st.error("Görsel açılamadı.")

        if st.button("📎 Dosyayı kaldır"):
            st.session_state.attachment = None
            st.session_state.file_uploader = None
            st.rerun()

    st.divider()

    st.header("💬 Sohbet Yönetimi")

    if st.button("➕ Yeni Sohbet", use_container_width=True):
        yeni_sohbet()
        st.rerun()

    if st.button("🗑️ Geçmişi Temizle", use_container_width=True):
        yeni_sohbet()
        st.rerun()

    st.divider()

    st.info("⚡ Süper Zeka AI hazır!")

# =====================================
# MESAJ GEÇMİŞİNİ MODELE HAZIRLA
# =====================================

def gecmisi_hazirla():

    icerikler = []

    for i, mesaj in enumerate(st.session_state.messages):

        rol = (
            "user"
            if mesaj["role"] == "user"
            else "model"
        )

        parcalar = []

        # Aktif dosyayı son kullanıcı mesajına ekle
        son_mesaj = (
            mesaj["role"] == "user"
            and i == len(st.session_state.messages) - 1
        )

        if son_mesaj and st.session_state.attachment:

            dosya = st.session_state.attachment

            parcalar.append(
                types.Part(
                    text="Aktif dosya: " + dosya["name"]
                )
            )

            if dosya["type"].startswith("image/"):

                parcalar.append(
                    types.Part.from_bytes(
                        data=dosya["data"],
                        mime_type=dosya["type"]
                    )
                )

            elif (
                dosya["type"] == "application/pdf"
                or dosya["name"].lower().endswith(".pdf")
            ):

                parcalar.append(
                    types.Part.from_bytes(
                        data=dosya["data"],
                        mime_type="application/pdf"
                    )
                )

            else:

                metin = dosya["data"].decode(
                    "utf-8-sig",
                    errors="replace"
                )

                parcalar.append(
                    types.Part(text=metin)
                )

        parcalar.append(
            types.Part(text=mesaj["content"])
        )

        icerikler.append(
            types.Content(
                role=rol,
                parts=parcalar
            )
        )

    return icerikler

# =====================================
# ESKİ MESAJLARI GÖSTER
# =====================================

for mesaj in st.session_state.messages:

    with st.chat_message(mesaj["role"]):
        st.markdown(mesaj["content"])

# =====================================
# SOHBET ALANI
# =====================================

if client is None:

    st.error(
        "API bağlantısı kurulamadı. "
        "Streamlit Secrets bölümündeki GEMINI_API_KEY "
        "ayarını kontrol et."
    )

else:

    user_input = st.chat_input(
        "Süper Zeka'ya bir şey sor..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):

            st.markdown(user_input)

            if st.session_state.attachment:
                st.caption(
                    "📎 " +
                    st.session_state.attachment["name"]
                )

        yanit = None
        son_hata = None
        kullanilan_model = None

        # =================================
        # OTOMATİK YEDEK MODEL SİSTEMİ
        # =================================

        with st.chat_message("assistant"):

            for model in MODELLER:

                try:

                    with st.spinner(
                        "⚡ Süper Zeka düşünüyor..."
                    ):

                        icerikler = gecmisi_hazirla()

                        response = client.models.generate_content(
                            model=model,
                            contents=icerikler,
                            config=types.GenerateContentConfig(
                                system_instruction=SISTEM_TALIMATI,
                                temperature=0.7,
                                max_output_tokens=4096
                            )
                        )

                        if response.text:

                            yanit = response.text
                            kullanilan_model = model
                            break

                except Exception as hata:

                    son_hata = hata
                    continue

            # =============================
            # CEVAP GÖSTERME
            # =============================

            if yanit:

                st.markdown(yanit)

                st.caption(
                    "⚡ Model: " + kullanilan_model
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": yanit
                })

            else:

                st.error(
                    "Şu anda modellerin hiçbirine "
                    "ulaşılamıyor. Biraz sonra tekrar dene."
                )

                if son_hata:
                    st.caption(str(son_hata))

                # Başarısız mesajı geçmişten kaldır
                st.session_state.messages.pop()
