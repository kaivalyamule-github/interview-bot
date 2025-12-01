import pyaudio

def find_device_by_name(p, name_substring, is_input):
    count = p.get_device_count()
    candidates = []
    for i in range(count):
        try:
            info = p.get_device_info_by_index(i)
            # Filter for Input vs Output
            if is_input and info['maxInputChannels'] == 0: continue
            if not is_input and info['maxOutputChannels'] == 0: continue
            
            if name_substring.lower() in info['name'].lower():
                candidates.append((i, info['name'], info['defaultSampleRate']))
        except:
            pass
    return candidates

def test_device(p, index, rate, channels, is_input):
    try:
        stream = p.open(
            format=pyaudio.paInt16,
            channels=channels,
            rate=int(rate),
            input=is_input,
            output=not is_input,
            input_device_index=index if is_input else None,
            output_device_index=index if not is_input else None
        )
        stream.close()
        return True
    except Exception:
        return False

p = pyaudio.PyAudio()

print("\n--- 🔍 AUTO-DETECTING AUDIO CONFIG ---\n")

# 1. FIND STEREO MIX (The "Ears")
print("Searching for 'Stereo Mix'...")
mix_candidates = find_device_by_name(p, "stereo mix", is_input=True)

if not mix_candidates:
    print("❌ ERROR: Could not find 'Stereo Mix'. Make sure it is ENABLED in Windows Sound Settings.")
    input_id = None
else:
    # Pick the first one
    input_id, name, default_rate = mix_candidates[0]
    print(f"✅ Found: ID {input_id} - {name}")
    
    # Test valid sample rates
    valid_rate = 48000
    if test_device(p, input_id, 48000, 2, True):
        print("   Status: Supports 48k Stereo")
    elif test_device(p, input_id, 44100, 2, True):
        print("   Status: Supports 44.1k Stereo")
        valid_rate = 44100
    else:
        print("   ⚠️ WARNING: Device found but rejected 48k/44.1k. It might be in use.")

# 2. FIND VIRTUAL CABLE (The "Mouth")
print("\nSearching for 'CABLE Input'...")
cable_candidates = find_device_by_name(p, "cable input", is_input=False) # It's an output for Python

if not cable_candidates:
    print("❌ ERROR: Could not find 'CABLE Input'. Is VB-Cable installed?")
    output_id = None
else:
    output_id, name, _ = cable_candidates[0]
    print(f"✅ Found: ID {output_id} - {name}")


print("\n--- 📋 COPY THIS TO config.py ---")
if input_id is not None and output_id is not None:
    print(f"MIC_INPUT_INDEX = {input_id}")
    print(f"SPEAKER_OUTPUT_INDEX = {output_id}")
    print(f"INPUT_SAMPLE_RATE = {int(valid_rate)}")
    print(f"CHANNELS = 2")
else:
    print("Could not generate config. Please check errors above.")
print("---------------------------------")

p.terminate()