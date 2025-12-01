import pyaudio
import numpy as np
import time

# Configuration
SAMPLE_RATE = 44100
DURATION = 3  # seconds

def find_device(name_substring):
    p = pyaudio.PyAudio()
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        if name_substring.lower() in info['name'].lower():
            print(f"Found: {info['name']} (Index: {i})")
            p.terminate()
            return i
    p.terminate()
    return None

def list_all_devices():
    """List all available audio devices"""
    p = pyaudio.PyAudio()
    print("\n📋 ALL AVAILABLE AUDIO DEVICES:")
    print("=" * 70)
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        device_type = "🎤 INPUT " if info['maxInputChannels'] > 0 else "🔊 OUTPUT"
        if info['maxInputChannels'] > 0 and info['maxOutputChannels'] > 0:
            device_type = "🎤🔊 BOTH "
        print(f"{device_type} [{i:2d}] {info['name']}")
    print("=" * 70)
    p.terminate()

def generate_test_tone(frequency=440, duration=3, sample_rate=44100):
    """Generate a sine wave test tone"""
    t = np.linspace(0, duration, int(sample_rate * duration))
    tone = np.sin(2 * np.pi * frequency * t)
    # Convert to 16-bit PCM
    audio_data = (tone * 32767).astype(np.int16)
    return audio_data

def test_audio_routing():
    print("=" * 60)
    print("AUDIO ROUTING TEST FOR VOICEMEETER")
    print("=" * 60)
    
    # List all devices first
    list_all_devices()
    
    # Try to find Voicemeeter Input
    device_index = find_device("Voicemeeter Input")
    
    if device_index is None:
        print("\n❌ ERROR: Could not find 'Voicemeeter Input'")
        print("\nPlease select the output device to test:")
        device_index = int(input("Enter device index from the list above: "))
    
    print(f"\n🔊 Playing test tone through device index {device_index}")
    print("✓ If configured correctly:")
    print("  - You should NOT hear this on your laptop speakers")
    print("  - The bot audio should only go to Google Meet")
    print("\nPlaying 440Hz tone for 3 seconds...\n")
    
    p = pyaudio.PyAudio()
    
    # Generate test tone
    tone_data = generate_test_tone(frequency=440, duration=DURATION, sample_rate=SAMPLE_RATE)
    
    # Duplicate mono to stereo
    stereo_tone = np.column_stack((tone_data, tone_data)).flatten()
    
    try:
        # Open output stream
        stream = p.open(
            format=pyaudio.paInt16,
            channels=2,
            rate=SAMPLE_RATE,
            output=True,
            output_device_index=device_index
        )
        
        # Play the tone
        stream.write(stereo_tone.tobytes())
        
        stream.stop_stream()
        stream.close()
        
        print("✅ Test complete!")
        print("\nDid you hear the tone on YOUR laptop speakers? ", end="")
        heard_locally = input("(yes/no): ").strip().lower()
        
        if heard_locally == "yes":
            print("\n❌ PROBLEM: Bot audio is going to your speakers!")
            print("\nFIX in Voicemeeter Banana:")
            print("1. Look at the VIRTUAL INPUTS section")
            print("2. Find the channel receiving bot audio")
            print("3. Click 'A1' to turn it OFF (should be dark)")
            print("4. Click 'B1' to turn it ON (should be green)")
            print("5. Make sure B1 hardware output goes to 'Voicemeeter Out B1'")
        else:
            print("\n✅ PERFECT: Bot audio is routed correctly!")
            print("The candidate should hear it in Google Meet.")
            
    except Exception as e:
        print(f"\n❌ Error playing audio: {e}")
    finally:
        p.terminate()

if __name__ == "__main__":
    test_audio_routing()