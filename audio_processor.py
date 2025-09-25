import os
import tempfile
import logging
from typing import Optional, Union
from groq import Groq
import streamlit as st
from pydub import AudioSegment
from config import Config

logger = logging.getLogger(__name__)

class AudioProcessor:
    """Handles audio file processing and transcription using Groq's Whisper API"""
    
    def __init__(self):
        """Initialize the audio processor with Groq client"""
        try:
            # Initialize Groq client
            if not Config.GROQ_API_KEY:
                raise ValueError("GROQ_API_KEY not found in environment variables")
            
            # Initialize Groq client with proper parameters
            self.client = Groq(
                api_key=Config.GROQ_API_KEY
            )
            logger.info("Groq client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Groq client: {e}")
            self.client = None
    
    def validate_audio_file(self, audio_file) -> bool:
        """
        Validate uploaded audio file
        
        Args:
            audio_file: Streamlit uploaded file object
            
        Returns:
            bool: True if file is valid, False otherwise
        """
        if not audio_file:
            return False
        
        # Check file size
        if audio_file.size > Config.MAX_FILE_SIZE_MB * 1024 * 1024:
            st.error(f"File size exceeds {Config.MAX_FILE_SIZE_MB}MB limit")
            return False
        
        # Check file extension
        file_extension = audio_file.name.split('.')[-1].lower()
        if file_extension not in Config.SUPPORTED_AUDIO_FORMATS:
            st.error(f"Unsupported audio format. Supported formats: {', '.join(Config.SUPPORTED_AUDIO_FORMATS)}")
            return False
        
        return True
    
    def convert_audio_to_wav(self, audio_file) -> Optional[str]:
        """
        Convert audio file to WAV format for Whisper processing
        
        Args:
            audio_file: Streamlit uploaded file object
            
        Returns:
            str: Path to converted WAV file, or None if conversion failed
        """
        try:
            # Create temporary file for conversion
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
                temp_path = temp_file.name
            
            # Load audio using pydub
            file_extension = audio_file.name.split('.')[-1].lower()
            audio_bytes = audio_file.read()
            
            # Convert to AudioSegment
            if file_extension == 'mp3':
                audio = AudioSegment.from_mp3(audio_bytes)
            elif file_extension == 'wav':
                audio = AudioSegment.from_wav(audio_bytes)
            elif file_extension == 'flac':
                audio = AudioSegment.from_file(audio_bytes, format='flac')
            elif file_extension == 'm4a':
                audio = AudioSegment.from_file(audio_bytes, format='m4a')
            elif file_extension == 'ogg':
                audio = AudioSegment.from_ogg(audio_bytes)
            else:
                raise ValueError(f"Unsupported format: {file_extension}")
            
            # Export as WAV
            audio.export(temp_path, format='wav')
            logger.info(f"Audio converted to WAV: {temp_path}")
            
            return temp_path
            
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            st.error(f"Failed to convert audio file: {str(e)}")
            return None
    
    def transcribe_audio(self, audio_input: Union[str, bytes]) -> Optional[str]:
        """
        Transcribe audio using Groq's Whisper API
        
        Args:
            audio_input: Either file path (str) or audio bytes
            
        Returns:
            str: Transcribed text, or None if transcription failed
        """
        if not self.client:
            st.error("Groq client not available. Please check your API key.")
            return None
        
        try:
            # If input is bytes (from audio recorder), save to temporary file
            if isinstance(audio_input, bytes):
                with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
                    temp_file.write(audio_input)
                    audio_path = temp_file.name
            else:
                audio_path = audio_input
            
            # Transcribe using Groq's Whisper API
            logger.info(f"Starting transcription of: {audio_path}")
            
            with open(audio_path, "rb") as file:
                transcription = self.client.audio.transcriptions.create(
                    file=(audio_path, file.read()),
                    model="whisper-large-v3",  # Groq's fastest Whisper model
                    language="en",  # Can be made configurable
                    response_format="text"
                )
            
            # Clean up temporary file if we created one
            if isinstance(audio_input, bytes):
                try:
                    os.unlink(audio_path)
                except OSError:
                    pass
            
            transcribed_text = transcription.strip() if isinstance(transcription, str) else transcription.text.strip()
            logger.info(f"Transcription completed: {transcribed_text[:100]}...")
            return transcribed_text
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            st.error(f"Failed to transcribe audio: {str(e)}")
            return None
    
    def process_uploaded_file(self, uploaded_file) -> Optional[str]:
        """
        Process uploaded audio file and return transcription
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            str: Transcribed text, or None if processing failed
        """
        if not self.validate_audio_file(uploaded_file):
            return None
        
        # Convert audio to WAV format
        wav_path = self.convert_audio_to_wav(uploaded_file)
        if not wav_path:
            return None
        
        try:
            # Transcribe the audio
            transcription = self.transcribe_audio(wav_path)
            
            # Clean up temporary file
            try:
                os.unlink(wav_path)
            except OSError:
                pass
            
            return transcription
            
        except Exception as e:
            logger.error(f"File processing failed: {e}")
            st.error(f"Failed to process audio file: {str(e)}")
            
            # Clean up on error
            try:
                os.unlink(wav_path)
            except OSError:
                pass
            
            return None

# Create global instance
audio_processor = AudioProcessor()