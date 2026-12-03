import streamlit as st
from google import genai

# Sayfa yapılandırması
st.set_page_config(
    page_title="Süper Zeka AI",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ Süper Zeka Asistanı")
st.write("Yapay zeka ile sohbet etmek için doğru yerdesin!")

# Yan menüden API anahtarı alma
with st.sidebar:
    st.header("⚙️ Ayarlar")
    api_key = st.text_input("Google Gemini API Anahtarınız:", type="password")
    st.markdown("---")
    st.info("API anahtarınızı Google AI Studio'dan ücretsiz alabilirsiniz.")

if not api_key:
    st.warning("Lütfen devam etmek için sol menüden Google Gemini API anahtarınızı girin.")
else:
    # Google GenAI İstemcisini Başlatma
    client = genai.Client(api_key=api_key)

    # Sohbet geçmişini başlatma
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Eski mesajları ekranda gösterme
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Kullanıcıdan girdi alma (Sadece sohbet alanı)
    if user_input := st.chat_input("Bir şeyler yaz..."):
        # Kullanıcı mesajını geçmişe ekle
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Otomatik model değiştiren akıllı sohbet sistemi
        with st.chat_message("assistant"):
            with st.spinner("Düşünüyor..."):
                denenecek_modeller = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash"]
                bot_yaniti = None
                basarili = False

                for model_adi in denenecek_modeller:
                    try:
                        response = client.models.generate_content(
                            model=model_adi,
                            contents=user_input
                        )
                        bot_yaniti = response.text
                        basarili = True
                        break
                    except Exception:
                        continue
                
                if basarili and bot_yaniti:
                    st.markdown(bot_yaniti)
                    st.session_state.messages.append({"role": "assistant", "content": bot_yaniti})
                else:
                    error_msg = "Şu an sunucularda yoğunluk var. Lütfen bir saniye sonra tekrar dene."
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
