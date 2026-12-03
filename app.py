import streamlit as st
from google import genai
from PIL import Image
import io

# Sayfa yapılandırması
st.set_page_config(
    page_title="Süper Zeka AI",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ Süper Zeka Asistanı")
st.write("Sohbet etmek veya yapay zeka ile görsel üretmek için doğru yerdesin!")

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
            if message["type"] == "text":
                st.markdown(message["content"])
            elif message["type"] == "image":
                st.image(message["content"])

    # Kullanıcıdan girdi alma
    if user_input := st.chat_input("Bir şeyler yaz veya görsel üretmek için 'resim: ' yaz..."):
        # Kullanıcı mesajını geçmişe ekle
        st.session_state.messages.append({"role": "user", "content": user_input, "type": "text"})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Görsel üretme komutu kontrolü
        temiz_girdi = user_input.lower().strip()
        if "resim" in temiz_girdi:
            prompt_metni = user_input.replace("resim:", "").replace("Resim:", "").replace("'", "").replace('"', "").strip()
            with st.chat_message("assistant"):
                with st.spinner("🎨 Süper Zeka görseli çiziyor, lütfen bekleyin..."):
                    try:
                        # Sözlük tabanlı yapı ile hata engellendi
                        result = client.models.generate_images(
                            model='imagen-3.0-generate-002',
                            prompt=prompt_metni,
                            config={"number_of_images": 1, "output_mime_type": "image/jpeg"}
                        )
                        image_bytes = result.generated_images[0].image.image_bytes
                        image = Image.open(io.BytesIO(image_bytes))
                        
                        st.image(image, caption=prompt_metni)
                        st.session_state.messages.append({"role": "assistant", "content": image, "type": "image"})
                    except Exception as e:
                        error_msg = f"Görsel üretilirken bir hata oluştu: {e}"
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg, "type": "text"})
        else:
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
                        st.session_state.messages.append({"role": "assistant", "content": bot_yaniti, "type": "text"})
                    else:
                        error_msg = "Şu an sunucularda yoğunluk var. Lütfen bir saniye sonra tekrar dene."
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg, "type": "text"})
