import asyncio
import config
from modules.audio_manager import AudioInterface
from modules.browser_manager import MeetBot
from google import genai
from google.genai import types
import logging
import numpy as np
import time

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- TUNING SETTINGS ---
SILENCE_THRESHOLD = 4000  
ECHO_COOLDOWN = 0.2
SILENCE_DURATION_FOR_TURN = 1.5 

# Global Flags
BOT_IS_SPEAKING = False
LAST_BOT_SPEECH_TIME = 0
USER_IS_SPEAKING = False
LAST_USER_SPEECH_TIME = 0

# Initialize Modules
bot_ears_mouth = AudioInterface()
browser = MeetBot()
client = genai.Client(api_key=config.API_KEY, http_options={'api_version': 'v1alpha'})

async def gemini_session_handler():
    global BOT_IS_SPEAKING, LAST_BOT_SPEECH_TIME, USER_IS_SPEAKING, LAST_USER_SPEECH_TIME
    
    # 1. Configure the session (Modality: Audio)
    config_live = types.LiveConnectConfig(
        response_modalities=[types.Modality.AUDIO],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                    voice_name="Puck"
                )
            )
        ),
    )

    # 2. Connect
    async with client.aio.live.connect(model=config.MODEL_ID, config=config_live) as session:
        logger.info("--- GEMINI CONNECTED ---")
        
        # Initial greeting (Using standard send for text instructions)
        await session.send(input="You are a technical interviewer. Introduce yourself briefly.", end_of_turn=True)

        # Start listening task
        receive_task = asyncio.create_task(receive_audio_from_gemini(session))
        logger.info("--- LISTENING TO MEETING ---")
        
        try:
            while True:
                # Read raw PCM bytes from Voicemeeter
                data = await asyncio.to_thread(bot_ears_mouth.read_input)
                
                if data:
                    current_time = time.time()
                    
                    # A. Self-Muting (While Bot Speaks)
                    if BOT_IS_SPEAKING:
                        continue 
                    
                    # B. Echo Cooldown
                    elif (current_time - LAST_BOT_SPEECH_TIME) < ECHO_COOLDOWN:
                        continue
                        
                    # C. User Speech Processing
                    else:
                        np_data = np.frombuffer(data, dtype=np.int16)
                        max_vol = np.max(np.abs(np_data)) if len(np_data) > 0 else 0
                        
                        if max_vol < SILENCE_THRESHOLD:
                            # Silence detected
                            print(f"Silence: {max_vol} (Threshold: {SILENCE_THRESHOLD})   ", end="\r")
                            
                            if USER_IS_SPEAKING:
                                silence_duration = current_time - LAST_USER_SPEECH_TIME
                                if silence_duration >= SILENCE_DURATION_FOR_TURN:
                                    logger.info("\n🔴 User stopped speaking - sending end_of_turn")
                                    
                                    # Send signal that turn is over (Text input is still used for control signals)
                                    await session.send(input=" ", end_of_turn=True)
                                    USER_IS_SPEAKING = False
                        else:
                            # Speech detected
                            print(f"🎤 SPEECH DETECTED: {max_vol}               ", end="\r")
                            USER_IS_SPEAKING = True
                            LAST_USER_SPEECH_TIME = current_time
                            
                            # --- THE FIX: SEND_REALTIME_INPUT ---
                            # We use types.Blob to wrap the raw bytes. 
                            # Note: Your audio_manager.py converts to 16k, so we specify that rate.
                            await session.send_realtime_input(
                                audio=types.Blob(
                                    data=data, 
                                    mime_type="audio/pcm;rate=16000"
                                )
                            )
                    
                await asyncio.sleep(0.01)
                    
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Session Error: {e}")
        finally:
            receive_task.cancel()

async def receive_audio_from_gemini(session):
    global BOT_IS_SPEAKING, LAST_BOT_SPEECH_TIME
    try:
        async for response in session.receive():
            server_content = response.server_content
            if server_content is None: continue

            model_turn = server_content.model_turn
            if model_turn:
                for part in model_turn.parts:
                    if part.inline_data:
                        BOT_IS_SPEAKING = True 
                        # Gemini sends raw bytes back
                        await asyncio.to_thread(bot_ears_mouth.write_output, part.inline_data.data)
            
            if server_content.turn_complete:
                BOT_IS_SPEAKING = False
                LAST_BOT_SPEECH_TIME = time.time()
                logger.info("\n🟢 Bot finished speaking turn.")

    except Exception as e:
        logger.error(f"Receive Error: {e}")
        BOT_IS_SPEAKING = False 

async def main():
    try:
        bot_ears_mouth.start_streams()
        browser.join_meeting(config.MEETING_URL)
        
        while True:
            try:
                await gemini_session_handler()
            except Exception as e:
                logger.warning(f"Connection lost. Reconnecting... {e}")
                await asyncio.sleep(2)
                
    except KeyboardInterrupt:
        logger.info("Stopping...")
    finally:
        bot_ears_mouth.close()
        browser.close()

if __name__ == "__main__":
    asyncio.run(main())