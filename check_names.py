import pyaudio

p = pyaudio.PyAudio()

print("\n--- 🔍 AUDIO DEVICES LIST ---\n")
for i in range(p.get_device_count()):
    try:
        info = p.get_device_info_by_index(i)
        # Only show inputs (since we are looking for the 'Ears')
        if info['maxInputChannels'] > 0:
            print(f"ID {i}: {info['name']}")
    except:
        pass

print("\n-----------------------------")
p.terminate()