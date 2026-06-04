import streamlit as st
import os
import requests
import time
from openai import OpenAI
from dotenv import load_dotenv

# 1. KLUIS ONTGRENDELEN
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
D_ID_API_KEY = os.getenv("D_ID_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
EVA_IMAGE_URL = os.getenv("EVA_IMAGE_URL")
DEVRIES_IMAGE_URL = os.getenv("DEVRIES_IMAGE_URL")

# --- UI POLISH (Aangepast zodat het mobiele menu ZICHTBAAR blijft!) ---
st.set_page_config(page_title="Nova AI Board", page_icon="🌍", layout="wide")
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)

client = OpenAI(api_key=OPENAI_API_KEY)

EXPERTS = {
    "👩‍⚕️ Dr. Eva (Psycholoog)": {
        "system_prompt": "Je bent Dr. Eva, een warme Nederlandse psycholoog. HOUD JE ANTWOORD EXTREEM KORT (max 1 of 2 zinnen).",
        "image_url": EVA_IMAGE_URL,
        "elevenlabs_voice_id": "EXAVITQu4vr4xnSDxMaL"



    },
    "🕴️ Meester de Vries (Advocaat)": {
        "system_prompt": "Je bent Meester de Vries, een keiharde Zuidas-advocaat. HOUD JE ANTWOORD EXTREEM KORT (max 1 of 2 zinnen).",
        "image_url": DEVRIES_IMAGE_URL,
        "elevenlabs_voice_id": "VR6AewLTigWG4xSOukaG"


    }
}

st.title("🌍 NOVA: Jouw AI Board of Directors")

st.sidebar.title("Instellingen")
expert_naam = st.sidebar.selectbox("Kies je Expert:", list(EXPERTS.keys()))
huidige_expert = EXPERTS[expert_naam]

if huidige_expert["image_url"]:
    st.sidebar.image(huidige_expert["image_url"], use_container_width=True)

# DE CREDIT-SAVER SCHAKELAAR!
st.sidebar.markdown("---")
modus = st.sidebar.radio("Uitvoer Modus:", ["🎙️ Alleen Audio (Gratis & Snel)", "🎬 Video (Kost 1 D-ID Credit)"])

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "audio_bytes" in msg:
            st.audio(msg["audio_bytes"], format="audio/mp3")
        if "video_url" in msg:
            st.video(msg["video_url"])

if prompt := st.chat_input(f"Stel een vraag aan {expert_naam.split(' ')[1]}..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        status_text = st.empty()
        
        try:
            status_text.info("🧠 Nadenken en geheugen lezen...")
            
            # STAP A: ChatGPT MET GEHEUGEN
            chat_history = [{"role": "system", "content": huidige_expert["system_prompt"]}]
            for msg in st.session_state.messages:
                if msg["role"] in ["user", "assistant"]:
                    chat_history.append({"role": msg["role"], "content": msg["content"]})
                    
            response = client.chat.completions.create(model="gpt-4o", messages=chat_history)
            ai_text = response.choices[0].message.content
            st.markdown(f"**{expert_naam.split(' ')[1]} zegt:**\n{ai_text}")
            
            # STAP B: AUDIO MAKEN VIA ELEVENLABS
            status_text.warning("🗣️ Stem genereren (ElevenLabs)...")
            el_url = f"https://api.elevenlabs.io/v1/text-to-speech/{huidige_expert['elevenlabs_voice_id']}"
            el_headers = {"xi-api-key": ELEVENLABS_API_KEY, "Content-Type": "application/json"}
            el_data = {"text": ai_text, "model_id": "eleven_multilingual_v2"} 
            el_response = requests.post(el_url, json=el_data, headers=el_headers)
            
            if el_response.status_code == 200:
                audio_bytes = el_response.content
                
                # Als modus "Alleen Audio" is, stop hier en speel direct af (Kost 0 credits!)
                if modus == "🎙️ Alleen Audio (Gratis & Snel)":
                    status_text.empty()
                    st.audio(audio_bytes, format="audio/mp3", start_time=0)
                    st.session_state.messages.append({"role": "assistant", "content": ai_text, "audio_bytes": audio_bytes})
                
                # STAP C: VIDEO MAKEN (Als schakelaar op Video staat)
                else:
                    status_text.warning("📤 Audio uploaden naar Silicon Valley...")
                    did_audio_url = "https://api.d-id.com/audios"
                    did_headers = {"authorization": f"Basic {D_ID_API_KEY}", "accept": "application/json"}
                    upload_res = requests.post(did_audio_url, headers=did_headers, files={"audio": ("spraak.mp3", audio_bytes, "audio/mpeg")})
                    
                    if upload_res.status_code == 201:
                        uploaded_audio_link = upload_res.json().get("url")
                        status_text.warning("🎬 Videocall renderen (Even geduld...)")
                        payload = {"script": {"type": "audio", "audio_url": uploaded_audio_link}, "config": {"fluent": "false", "pad_audio": "0.0"}, "source_url": huidige_expert["image_url"]}
                        did_response = requests.post("https://api.d-id.com/talks", json=payload, headers=did_headers)
                        
                        if did_response.status_code == 201:
                            video_id = did_response.json().get("id")
                            video_ready = False
                            result_url = ""
                            
                            for i in range(100): 
                                time.sleep(3)
                                status_response = requests.get(f"https://api.d-id.com/talks/{video_id}", headers=did_headers).json()
                                stat = status_response.get("status")
                                status_text.warning(f"🎬 Wachten... (Status: {str(stat).upper()} - Poging {i+1}/100)")
                                if stat == "done":
                                    result_url = status_response.get("result_url")
                                    video_ready = True
                                    break
                                elif stat in ["error", "rejected"]:
                                    status_text.error("❌ Foto of audio geweigerd.")
                                    break
                            
                            if video_ready:
                                status_text.empty()
                                st.video(result_url)
                                st.session_state.messages.append({"role": "assistant", "content": ai_text, "video_url": result_url})
                            else:
                                if stat not in ["error", "rejected"]: status_text.error("❌ Time-out bij renderen.")
                        else: status_text.error(f"❌ D-ID weigert de aanvraag: {did_response.text}")
                    else: status_text.error(f"❌ Audio upload mislukt: {upload_res.text}")
            else: status_text.error(f"❌ ElevenLabs fout: {el_response.text}")

        except Exception as e:
            status_text.error(f"❌ Fout in machinekamer: {e}")
