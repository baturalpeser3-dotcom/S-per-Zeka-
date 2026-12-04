
import streamlit as st
from google import genai
from google.genai import types
import mimetypes

# ---------------------------------
# SAYFA AYARLARI
# ---------------------------------

st.set_page_config(
    page_title="Süper Zeka AI",
    page_icon="⚡",
    layout="centered"
)

MODEL = "gemini-3.5-flash-lite"

st.title("⚡ Süper Zeka AI")
st.caption("Akıllı, hızlı ve görsel analiz yapabilen asistan.")

# ---------------------------------
# OTURUM HAFIZASI
# ---------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat" not in st.session_state:
    st.session_state.chat = None

if "attachment" not in st.session_state:
    st.session_state.attachment = None

if "attachment_sent" not in st.session_state:
    st.session_state.attachment_sent = False

# ---------------------------------
# API BAĞLANTISI
# ---------------------------------

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    client = None

# ---------------------------------
# SOHBET OLUŞTURMA
# ---------------------------------

def yeni_sohbet():
    st.session_state.messages = []
    st.session_state.chat = None
    st.session_state.attachment = None
    st.session_state.attachment_sent = False

def sohbeti_hazirla():
    if st.session_state.chat is None:
        st.session_state.chat = client.chats.create(
            model=MODEL,
            config=types.GenerateContentConfig(
                system_instruction="""
                Sen Süper Zeka AI isimli gelişmiş bir asistansın.

                Kullanıcıyla Türkçe konuş.
                Önceki konuşmaları hatırla.
                Kullanıcının daha önce gönderdiği görselleri,
                belgeleri ve dosyaları sonraki sorularda da
                bağlam olarak kullan.

                Sorulara açık, doğru ve anlaşılır cevaplar ver.
                Gereksiz yere uzun düşünme.
                Bilmediğin konularda uydurma bilgi verme.
                """
            )
        )

# ---------------------------------
# YAN MENÜ
# ---------------------------------

with st.sidebar:

    st.header("📁 Dosya Yönetimi")

    uploaded_file = st.file_uploader(
        "Görsel veya belge yükle",
        type=["png", "jpg", "jpeg", "webp", "pdf", "txt", "csv"]
    )

    if uploaded_file is not None:

        yeni_dosya = (
            uploaded_file.name,
            uploaded_file.getvalue()
        )

        eski_dosya = st.session_state.attachment

        if eski_dosya is None or (
            eski_dosya["name"] != yeni_dosya[0]
            or eski_dosya["data"] != yeni_dosya[1]
        ):

            st.session_state.attachment = {
                "name": yeni_dosya[0],
                "data": yeni_dosya[1],
                "type": uploaded_file.type
            }

            st.session_state.attachment_sent = False

    if st.session_state.attachment:

        st.success(
            "Yüklendi: " +
            st.session_state.attachment["name"]
        )

        if st.button("📎 Dosyayı Kaldır"):
            st.session_state.attachment = None
            st.session_state.attachment_sent = False
            st.rerun()

    st.divider()

    st.header("💬 Sohbet Yönetimi")

    if st.button("➕ Yeni Sohbet Başlat", use_container_width=True):
        yeni_sohbet()
        st.rerun()

    if st.button("🗑️ Geçmişi Temizle", use_container_width=True):
        yeni_sohbet()
        st.rerun()

    st.divider()

    st.info("⚡ Süper Zeka AI aktif.")

# ---------------------------------
# ESKİ MESAJLARI GÖSTER
# ---------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------------------------
# API HATASI KONTROLÜ
# ---------------------------------

if client is None:

    st.error(
        "API anahtarı bulunamadı. "
        "Streamlit Secrets ayarlarını kontrol et."
    )

else:

    # ---------------------------------
    # KULLANICI MESAJI
    # ---------------------------------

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

        try:

            sohbeti_hazirla()

            # Gönderilecek içerikler
            icerikler = []

            attachment = st.session_state.attachment

            # Dosya ilk kez gönderiliyorsa
            if attachment and not st.session_state.attachment_sent:

                dosya_adi = attachment["name"]
                dosya_turu = attachment["type"]
                dosya_verisi = attachment["data"]

                if dosya_turu.startswith("image/"):

                    icerikler.append(
                        types.Part.from_bytes(
                            data=dosya_verisi,
                            mime_type=dosya_turu
                        )
                    )

                    icerikler.append(
                        "Bu görseli incele. "
                        "Sonraki sorularımda da bu görseli "
                        "bağlam olarak hatırla."
                    )

                elif dosya_turu == "application/pdf" or dosya_adi.lower().endswith(".pdf"):

                    icerikler.append(
                        types.Part.from_bytes(
                            data=dosya_verisi,
                            mime_type="application/pdf"
                        )
                    )

                    icerikler.append(
                        "Bu PDF dosyasını incele. "
                        "Sonraki sorularımda da içeriğini "
                        "bağlam olarak kullan."
                    )

                else:

                    metin = dosya_verisi.decode(
                        "utf-8-sig",
                        errors="replace"
                    )

                    icerikler.append(
                        f"Yüklenen dosya: {dosya_adi}\n\n{metin}"
                    )

                st.session_state.attachment_sent = True

            # Kullanıcının sorusu
            icerikler.append(user_input)

            # ---------------------------------
            # YAPAY ZEKA CEVABI
            # ---------------------------------

            with st.chat_message("assistant"):

                with st.spinner("⚡ Süper Zeka düşünüyor..."):

                    response = st.session_state.chat.send_message(
                        icerikler
                    )

                    bot_yaniti = response.text

                    if not bot_yaniti:
                        bot_yaniti = "Bu sefer bir cevap oluşturamadım. Tekrar deneyebilirsin."

                st.markdown(bot_yaniti)

            st.session_state.messages.append({
                "role": "assistant",
                "content": bot_yaniti
            })

        except Exception as e:

            hata = (
                "Bir hata oluştu. Lütfen tekrar dene.\n\n"
                f"Hata bilgisi: {str(e)}"
            )

            with st.chat_message("assistant"):
                st.error(hata)

            st.session_state.messages.append({
                "role": "assistant",
                "content": hata
            })
