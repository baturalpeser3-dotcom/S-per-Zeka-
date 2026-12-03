import streamlit as st
from google import genai

# Sayfa yapılandırması
st.set_page_config(
    page_title="Süper Zeka AI",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ Süper Zeka Asistanı")
st.write("Yapay zeka ile sohbet etmek ve dosyalarınızı analiz etmek için doğru yerdesin!")

# API Anahtarını Streamlit Secrets kasasından otomatik alma (Kimse anahtar görmez)
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = None

# Yan menüden Dosya Yükleme ve Sohbet Yönetimi alanı (Artık API kutusu yok)
with st.sidebar:
    st.header("📁 Dosya Yükleme")
    uploaded_file = st.file_uploader("Bir belge veya görsel seçin", type=["png", "jpg", "jpeg", "pdf", "txt", "csv"])
    
    st.markdown("---")
    st.header("💬 Sohbet Yönetimi")
    
    if st.button("➕ Yeni Sohbet Başlat"):
        st.session_state.messages = []
        st.rerun()
        
    if st.button("🗑️ Sohbet Geçmişini Temizle"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.info("Süper Zeka Asistanı hazır ve aktif.")

if not api_key:
    st.error("⚠️ Sistem yapılandırma hatası: API anahtarı gizli kasada (Secrets) bulunamadı. Lütfen Streamlit ayarlarından anahtarınızı ekleyin.")
else:
    # Google GenAI İstemcisini Başlatma
    client = genai.Client(api_key=api_key)

    # Sohbet geçmişini başlatma (Oturum boyunca kalıcı)
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Eski mesajları ekranda gösterme
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message.get("type") == "image":
                st.image(message["content"])
            else:
                st.markdown(message["content"])

    # Yüklenen dosyayı işleme hazırlığı
    file_content = None
    file_prompt_prefix = ""
    
    if uploaded_file is not None:
        if "image" in uploaded_file.type:
            from PIL import Image as PILImage
            file_content = PILImage.open(uploaded_file)
            st.sidebar.image(file_content, caption="Yüklenen Görsel", use_container_width=True)
            file_prompt_prefix = "[Yüklenen Görsel Hakkında Soru] "
        elif "text" in uploaded_file.type or uploaded_file.name.endswith(('.txt', '.csv', '.py')):
            file_content = uploaded_file.getvalue().decode("utf-8")
            file_prompt_prefix = f"[Yüklenen Dosya ({uploaded_file.name}) İçeriği]:\n{file_content}\n\nSoru: "
        elif "pdf" in uploaded_file.type:
            file_prompt_prefix = f"[Yüklenen Dosya: {uploaded_file.name}] Soru: "

    # Kullanıcıdan girdi alma (Sohbet alanı)
    if user_input := st.chat_input("Bir şeyler yaz veya dosya hakkında soru sor..."):
        full_prompt = file_prompt_prefix + user_input if file_content or uploaded_file else user_input
        
        # Kullanıcı mesajını geçmişe ekle
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
            if uploaded_file is not None and "image" in uploaded_file.type:
                st.image(file_content, width=200)

        # Hız odaklı model sıralaması ve dosya analizi
        with st.chat_message("assistant"):
            with st.spinner("Düşünüyor..."):
                denenecek_modeller = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash"]
                bot_yaniti = None
                basarili = False

                for model_adi in denenecek_modeller:
                    try:
                        if file_content is not None and "image" in uploaded_file.type:
                            response = client.models.generate_content(
                                model=model_adi,
                                contents=[file_content, user_input]
                            )
                        else:
                            response = client.models.generate_content(
                                model=model_adi,
                                contents=full_prompt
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
                    error_msg = "Şu an sunucularda yoğunluk var veya dosya işlenirken hata oluştu. Lütfen tekrar dene."
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
