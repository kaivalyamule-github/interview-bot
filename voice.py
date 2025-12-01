import pyaudio
import numpy as np
import time

p = pyaudio.PyAudio()

print("\n--- 🎧 LISTENING FOR SOUND ---")
print("Please play some audio (YouTube, etc.) continuously while this runs...\n")

found_sound = False

for i in range(p.get_device_count()):
    try:
        info = p.get_device_info_by_index(i)
        name = info['name']
        
        # Only check Input devices (Microphones / Virtual Outputs)
        if info['maxInputChannels'] > 0:
            try:
                # Open stream
                stream = p.open(format=pyaudio.paInt16, channels=1, rate=44100, input=True, input_device_index=i)
                
                # Read a quick chunk
                data = stream.read(1024, exception_on_overflow=False)
                stream.close()
                
                # Check loudness
                audio_data = np.frombuffer(data, dtype=np.int16)
                vol = np.max(np.abs(audio_data))
                
                if vol > 100: # If we hear anything louder than background noise
                    print(f"✅ ID {i}: {name} \n    -> VOLUME LEVEL: {vol} (Active!)")
                    found_sound = True
                else:
                    # Optional: Print silent devices if you want to verify they are found
                    # print(f"❌ ID {i}: {name} (Silent)")
                    pass
            except:
                continue

    except Exception as e:
        pass

if not found_sound:
    print("\n⚠️ NO SOUND DETECTED on any device.")
    print("Check: Is the 'B' button green in VoiceMeeter?")
else:
    print("\n--> Use one of the ✅ IDs above in your config.py")

print("-----------------------------")
p.terminate()