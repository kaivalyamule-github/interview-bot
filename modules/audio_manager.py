import pyaudio
import numpy as np
import config

class AudioInterface:
    def __init__(self):
        self.p = pyaudio.PyAudio()
        self.input_stream = None
        self.output_stream = None

    def start_streams(self):
        print(f"Starting Audio: Input ID {config.MIC_INPUT_INDEX} @ {config.INPUT_SAMPLE_RATE}Hz")
        
        # 1. Input Stream (Ears)
        self.input_stream = self.p.open(
            format=pyaudio.paInt16,
            channels=config.CHANNELS, 
            rate=config.INPUT_SAMPLE_RATE, # 44100 Hz
            input=True,
            input_device_index=config.MIC_INPUT_INDEX,
            frames_per_buffer=config.CHUNK_SIZE
        )

        # 2. Output Stream (Mouth)
        self.output_stream = self.p.open(
            format=pyaudio.paInt16,
            channels=config.CHANNELS, 
            rate=config.INPUT_SAMPLE_RATE, # 44100 Hz
            output=True,
            output_device_index=config.SPEAKER_OUTPUT_INDEX,
            frames_per_buffer=config.CHUNK_SIZE
        )

    def read_input(self):
        """
        Reads Input (44.1k Stereo) -> Converts to Gemini (16k Mono) using Interpolation
        """
        if self.input_stream:
            try:
                # Read raw bytes
                raw_bytes = self.input_stream.read(config.CHUNK_SIZE, exception_on_overflow=False)
                # Convert to numbers (Int16)
                audio_data = np.frombuffer(raw_bytes, dtype=np.int16)

                # 1. Handle Stereo -> Mono
                # If the device is stereo, we only want the Left channel
                if config.CHANNELS == 2:
                    audio_data = audio_data.reshape(-1, 2)
                    audio_data = audio_data[:, 0] # Take Left column

                # 2. RESAMPLE (44100 -> 16000)
                # We need to shrink the array. We use Linear Interpolation to do it smoothly.
                in_rate = config.INPUT_SAMPLE_RATE
                out_rate = config.GEMINI_SAMPLE_RATE
                
                # ... inside read_input ...
                if in_rate != out_rate:
                    # Interpolation Logic
                    ratio = out_rate / in_rate
                    new_length = int(len(audio_data) * ratio)
                    
                    x_old = np.linspace(0, len(audio_data), num=len(audio_data))
                    x_new = np.linspace(0, len(audio_data), num=new_length)
                    
                    audio_data = np.interp(x_new, x_old, audio_data).astype(np.int16)

                return audio_data.tobytes()
            except Exception as e:
                print(f"Read Error: {e}")
                return None
        return None

    def write_output(self, data):
        """
        Receives Gemini (16k Mono) -> Converts to Output (44.1k Stereo)
        """
        if self.output_stream and data:
            try:
                # Convert Bytes -> Numpy
                mono_16k = np.frombuffer(data, dtype=np.int16)
                
                # 1. Resample (16k -> 44100)
                in_rate = config.GEMINI_SAMPLE_RATE
                out_rate = config.INPUT_SAMPLE_RATE
                
                if in_rate != out_rate:
                    duration_seconds = len(mono_16k) / in_rate
                    target_length = int(duration_seconds * out_rate)
                    
                    x_old = np.linspace(0, len(mono_16k), num=len(mono_16k))
                    x_new = np.linspace(0, len(mono_16k), num=target_length)
                    
                    mono_44k = np.interp(x_new, x_old, mono_16k).astype(np.int16)
                else:
                    mono_44k = mono_16k

                # 2. Mono -> Stereo
                # Duplicate the signal to both Left and Right speakers
                stereo_44k = np.column_stack((mono_44k, mono_44k)).flatten()
                
                self.output_stream.write(stereo_44k.tobytes())
            except Exception as e:
                print(f"Write Error: {e}")

    def close(self):
        if self.input_stream: self.input_stream.stop_stream(); self.input_stream.close()
        if self.output_stream: self.output_stream.stop_stream(); self.output_stream.close()
        self.p.terminate()