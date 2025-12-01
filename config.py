import os
import pyaudio
from dotenv import load_dotenv

load_dotenv()

# --- GEMINI SETTINGS ---
API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_ID = "gemini-2.5-flash-native-audio-preview-09-2025"
GEMINI_SAMPLE_RATE = 24000  # Gemini 2.0 Native Rate
CHUNK_SIZE = 4096

# --- BROWSER ---
CHROME_DATA_PATH = os.path.join(os.getcwd(), "chrome_data")
MEETING_URL = "https://meet.google.com/gni-iiow-rwz" 

# --- DYNAMIC AUDIO CONFIGURATION ---
def get_audio_device_index(name_substring, is_input):
    p = pyaudio.PyAudio()
    count = p.get_device_count()
    
    index = None
    rate = 44100 # Default to standard CD quality
    
    print(f"Searching for audio device: '{name_substring}'...")
    
    for i in range(count):
        try:
            info = p.get_device_info_by_index(i)
            if is_input and info['maxInputChannels'] == 0: continue
            if not is_input and info['maxOutputChannels'] == 0: continue
            
            if name_substring.lower() in str(info['name']).lower():
                index = i
                rate = int(info['defaultSampleRate'])
                print(f"   -> FOUND: ID {index} - {info['name']} (@ {rate}Hz)")
                break
        except Exception:
            pass
            
    p.terminate()
    
    if index is None:
        print(f"❌ CRITICAL ERROR: Could not find '{name_substring}'")
        if is_input: return 1, 44100
        return 0, 48000
        
    return index, rate

# 1. FIND INPUT (The "Ears")
# In config.py, change to:
MIC_INPUT_INDEX, INPUT_SAMPLE_RATE = get_audio_device_index("Voicemeeter Out B2", is_input=True)
SPEAKER_OUTPUT_INDEX, _ = get_audio_device_index("Voicemeeter Aux Input", is_input=False)

# 3. SET CHANNELS
CHANNELS = 2