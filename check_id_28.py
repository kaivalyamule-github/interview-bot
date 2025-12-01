import pyaudio

p = pyaudio.PyAudio()
device_index = 28  # Stereo Mix

print(f"Checking Device ID {device_index}...")

try:
    info = p.get_device_info_by_index(device_index)
    print(f"Name: {info['name']}")
    print(f"Max Input Channels: {info['maxInputChannels']}")
    print(f"Default Sample Rate: {info['defaultSampleRate']}")
    
    # Test 48000 Hz
    try:
        stream = p.open(format=pyaudio.paInt16, channels=2, rate=48000, input=True, input_device_index=device_index)
        print("SUCCESS: Supports 48000 Hz / 2 Channels")
        stream.close()
    except Exception:
        print("FAIL: Does not support 48000 Hz")

    # Test 44100 Hz
    try:
        stream = p.open(format=pyaudio.paInt16, channels=2, rate=44100, input=True, input_device_index=device_index)
        print("SUCCESS: Supports 44100 Hz / 2 Channels")
        stream.close()
    except Exception:
        print("FAIL: Does not support 44100 Hz")

except Exception as e:
    print(f"Could not get device info: {e}")

p.terminate()