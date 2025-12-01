import pyaudio

p = pyaudio.PyAudio()

print("\n--- Available Audio Devices ---")
for i in range(p.get_device_count()):
    info = p.get_device_info_by_index(i)
    # We filter out some noise, but you can remove the 'if' to see everything
    if info['maxInputChannels'] > 0:
        print(f"ID {i}: {info['name']} (Input)")
    if info['maxOutputChannels'] > 0:
        print(f"ID {i}: {info['name']} (Output)")

print("\n-------------------------------\n")
p.terminate()