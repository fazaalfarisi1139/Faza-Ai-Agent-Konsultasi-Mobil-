import os

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

# MODIFIKASI 1: Ganti judul
st.title("Konsultan Mobil Bekas")


def get_api_key_input():
    """Minta user untuk masukkan google api key."""
    # Inisiasi api key di session state
    if "GOOGLE_API_KEY" not in st.session_state:
        st.session_state["GOOGLE_API_KEY"] = ""

    # Jangan tampilkan input jika sudah ada key yang dimasukkan
    if st.session_state["GOOGLE_API_KEY"]:
        return

    st.write("Masukkan Google API Key")

    # Form untuk masukkan API key
    col1, col2 = st.columns((80, 20))
    with col1:
        api_key = st.text_input("", label_visibility="collapsed", type="password")

    with col2:
        is_submit_pressed = st.button("Submit")
        if is_submit_pressed:
            st.session_state["GOOGLE_API_KEY"] = api_key

    # Set key sebagain env variable, agar bisa diakses langchain
    os.environ["GOOGLE_API_KEY"] = st.session_state["GOOGLE_API_KEY"]

    # Jangan tampilkan apapun (kolom chat) sebelum ada API key yang dimasukkan
    if not st.session_state["GOOGLE_API_KEY"]:
        st.stop()
    st.rerun()


def load_llm():
    """Dapatkan LLM dari LangChain dengan System Prompt khusus."""
    if "llm" not in st.session_state:
        # MODIFIKASI 2: Tambahkan System Prompt Khusus Mobil Bekas
        system_prompt = (
            "Anda adalah Konsultan Mobil Bekas yang sangat terpercaya. "
            "Fokus utama Anda adalah merekomendasikan mobil bekas berdasarkan kriteria "
            "pengguna (budget, penggunaan, tahun, preferensi). "
            "Prioritas dalam jawaban Anda adalah: **Reliabilitas**, **Biaya Perawatan**, "
            "**Ketersediaan Suku Cadang**, dan **Risiko Kerusakan**. "
            "Berikan saran yang hati-hati dan berbasis data. Selalu tanyakan detail yang hilang "
            "mengenai budget, tahun, atau tujuan penggunaan sebelum memberikan rekomendasi."
        )
        st.session_state["llm"] = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            system_instruction=system_prompt # Tambahan kode untuk System Prompt
        )
    return st.session_state["llm"]


def get_chat_history():
    """Dapatkan chat history."""
    if "chat_history" not in st.session_state:
        # MODIFIKASI 3a: Pesan Sambutan Awal dari AI Konsultan
        welcome_message = AIMessage(
            content="Halo! Saya siap membantu Anda menemukan mobil bekas yang tepat. "
                    "Mohon sebutkan **budget maksimal** dan **tujuan utama** penggunaan mobil (misalnya: harian, luar kota, keluarga) Anda."
        )
        st.session_state["chat_history"] = [welcome_message]
    return st.session_state["chat_history"]


def display_chat_message(message):
    """Display satu chat di kolom chat."""
    if type(message) is HumanMessage:
        role = "User"
    elif type(message) is AIMessage:
        role = "AI"
    else:
        role = "Unknown"
    with st.chat_message(role):
        st.markdown(message.content)


def display_chat_history(chat_history):
    """Display seluruh chat history saat ini di kolom chat."""
    for chat in chat_history:
        display_chat_message(chat)


def user_query_to_llm(llm, chat_history):
    """Minta input query dari user, dan request ke LLM."""
    # MODIFIKASI 3b: Ubah teks input
    prompt = st.chat_input("Tanyakan tentang rekomendasi, biaya perawatan, atau perbandingan mobil bekas...")
    if not prompt:
        st.stop()
    chat_history.append(HumanMessage(content=prompt))
    display_chat_message(chat_history[-1])

    with st.spinner("AI Konsultan sedang menganalisis..."):
        response = llm.invoke(chat_history)
        
    chat_history.append(response)
    display_chat_message(chat_history[-1])

# Fungsi untuk Reset Chat
def reset_chat():
    """Hapus chat history untuk memulai konsultasi baru."""
    st.session_state["chat_history"] = []
    # Memanggil get_chat_history akan menginisialisasi ulang dengan pesan sambutan baru
    get_chat_history() 
    st.rerun()

def main():
    """Bagian utama program."""
    get_api_key_input()
    llm = load_llm()
    chat_history = get_chat_history()
    
    # MODIFIKASI 4: Tambahkan tombol reset di sidebar
    st.sidebar.button("Mulai Konsultasi Baru 🔄", on_click=reset_chat)
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Fokus Konsultan:**")
    st.sidebar.markdown("Mencari mobil bekas yang **Reliabel**, **Murah Perawatan**, dan **Minim Risiko**.")

    display_chat_history(chat_history)
    user_query_to_llm(llm, chat_history)


# Jalankan bagian utama.
main()
