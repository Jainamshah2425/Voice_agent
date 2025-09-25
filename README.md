# Voice-Enabled AI Assistant

A comprehensive Python Streamlit application that processes voice commands, extracts intents, and performs actions like sending emails or scheduling meetings through integrated APIs.

## Features

- **Voice Input Processing**: Upload audio files or record voice commands
- **Speech-to-Text**: Transcribes audio using Groq's ultra-fast Whisper API
- **Intent Extraction**: Uses Google Gemini to extract structured intent
- **Email Integration**: Send emails via Gmail API
- **Calendar Integration**: Schedule meetings via Google Calendar API
- **Audio Confirmations**: Generate audio feedback using gTTS

## Quick Start (Windows)

1. **Automatic Setup** (Recommended):
   ```cmd
   setup.bat
   ```

2. **Manual Setup**:
   ```cmd
   python -m venv voice_assistant_env
   voice_assistant_env\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   copy credentials.json.example credentials.json
   ```

3. **Configure API Keys** (Required):
   - Edit `.env` file with your API keys:
     ```
     GROQ_API_KEY=your_groq_api_key_here
     GEMINI_API_KEY=your_gemini_api_key_here
     GOOGLE_CLIENT_ID=your_google_client_id
     GOOGLE_CLIENT_SECRET=your_google_client_secret
     ```
   - Edit `credentials.json` with your Google OAuth credentials

4. **Run the Application**:
   ```cmd
   run.bat
   ```
   or manually:
   ```cmd
   voice_assistant_env\Scripts\activate
   streamlit run app.py
   ```

## API Setup Instructions

### 1. Groq API Key (for ultra-fast Whisper)
- Visit: https://console.groq.com/keys
- Create a new API key
- Add to `.env` file as `GROQ_API_KEY`

### 2. Google Gemini API Key
- Visit: https://makersuite.google.com/app/apikey
- Create a new API key
- Add to `.env` file as `GEMINI_API_KEY`

### 3. Google Cloud API (for Gmail & Calendar)
- Go to: https://console.cloud.google.com/
- Create a new project or select existing
- Enable Gmail API and Calendar API
- Create OAuth 2.0 credentials
- Download credentials and update `credentials.json`
- Add client ID and secret to `.env` file

## Project Structure

```
voice_agent/
├── app.py                    # Main Streamlit application
├── audio_processor.py        # Audio transcription (Whisper)
├── intent_extractor.py       # Intent extraction (Gemini)
├── email_handler.py          # Gmail API integration
├── calendar_handler.py       # Google Calendar API integration
├── text_to_speech.py         # Audio confirmation (gTTS)
├── config.py                 # Configuration and API setup
├── utils.py                  # Utility functions
├── requirements.txt          # Python dependencies
├── setup.py                  # Setup script (cross-platform)
├── setup.bat                 # Windows setup script
├── run.bat                   # Windows run script
├── test_setup.py             # Test script
├── .env.example              # Environment variables template
├── credentials.json.example  # Google credentials template
└── README.md                 # This file
```

## Testing

Test your setup without API calls:
```cmd
python test_setup.py
```

## Usage

1. **Upload Audio**: Use the file uploader to select an audio file
2. **Record Audio**: Click the microphone button to record voice
3. **Process**: The system will transcribe and extract intent
4. **Execute**: Actions are performed automatically based on intent
5. **Confirmation**: Audio feedback confirms the action

## Supported Voice Commands

### Email Commands
- "Send an email to john@example.com with subject 'Meeting tomorrow' and body 'Hi John, let's meet tomorrow at 2 PM.'"
- "Email sarah@company.com about the project update"

### Meeting Commands
- "Schedule a meeting tomorrow at 2 PM with john@example.com"
- "Book a 1-hour meeting on 2024-12-25 at 10:00 with the team"

### General Queries
- "What's the weather like?"
- "Tell me about the project status"

## Supported Audio Formats

- **WAV** (recommended)
- **MP3**
- **FLAC**
- **M4A**
- **OGG**

Maximum file size: 25MB

## Technical Details

### Core Functions (as requested)
- `transcribe_audio()` - Converts speech to text using Whisper
- `extract_intent()` - Extracts structured intent using Gemini
- `send_email()` - Sends emails via Gmail API
- `schedule_meeting()` - Creates calendar events
- `speak_text()` - Generates audio confirmations

### Error Handling
- Comprehensive error handling for all API interactions
- User-friendly error messages
- Graceful fallbacks for failed operations
- Logging for debugging

### Security
- Environment variables for API keys
- OAuth2 authentication for Google services
- No hardcoded credentials in source code

## Troubleshooting

### Common Issues

1. **Import Errors**: Run `pip install -r requirements.txt`
2. **API Key Errors**: Check your `.env` file configuration
3. **Audio Recording Issues**: Ensure microphone permissions
4. **Google Auth Issues**: Verify OAuth credentials and scopes

### Getting Help

1. Check the application logs in the Streamlit interface
2. Run the test script: `python test_setup.py`
3. Verify all API keys are correctly configured
4. Ensure all dependencies are installed

## Development

### Adding New Actions
1. Add action type to `Config.INTENT_SCHEMA`
2. Implement handler in appropriate module
3. Update intent processing in `app.py`
4. Add audio confirmation messages

### Extending Audio Support
1. Update `Config.SUPPORTED_AUDIO_FORMATS`
2. Add conversion logic in `audio_processor.py`
3. Test with new format

## License

This project is for educational and demonstration purposes.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request