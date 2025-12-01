ai-interviewer-bot/
│
├── .env                       # API Keys (GOOGLE_API_KEY) and sensitive info
├── .gitignore                 # Ignore .env and __pycache__
├── requirements.txt           # List of libraries (selenium, pyaudio, google-genai, etc.)
├── main.py                    # ENTRY POINT: Orchestrates the loops
├── config.py                  # Settings: Audio Device IDs, Meeting URL, Sample Rates
│
├── modules/
│   ├── __init__.py
│   ├── audio_manager.py       # "Ears & Mouth": Handles PyAudio streams (Mic/Speaker)
│   ├── browser_manager.py     # "Body": Handles Selenium, joining Meet, muting/unmuting
│   └── gemini_client.py       # "Brain": Connects to Gemini Live API (WebSockets)
│
└── utils/
    ├── __init__.py
    └── device_finder.py       # The script you just ran to find Audio IDs