import asyncio
import json
import base64
from google import genai
import config

INTERVIEWER_PROMPT = """
You are a professional Technical Interviewer.
1. Ask one concise technical question at a time.
2. Wait for the user to answer.
3. If the answer is correct, move to a harder topic.
4. If incorrect, give a small hint.
5. Keep your responses short and conversational.
"""

class GeminiBrain:
    def __init__(self):
        self.client = genai.Client(api_key=config.API_KEY, http_options={'api_version': 'v1alpha'})
        self.session = None
        self.is_bot_speaking = False

    async def connect(self):
        # Establish the configuration for audio-in / audio-out
        config_live = {"response_modalities": ["AUDIO"]}
        
        # Connect to the session
        async with self.client.aio.live.connect(model=config.MODEL_ID, config=config_live) as session:
            self.session = session
            print("Connected to Gemini Live!")
            
            # Send the initial system instruction
            await session.send(input=INTERVIEWER_PROMPT, end_of_turn=True)
            
            # Allow the main loop to access this session
            return session

    async def send_audio(self, audio_data):
        if self.session:
            # Send raw audio data to the model
            await self.session.send(input={"data": audio_data, "mime_type": "audio/pcm"}, end_of_turn=False)