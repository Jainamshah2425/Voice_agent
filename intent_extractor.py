import json
import logging
from typing import Optional, Dict, Any
import google.generativeai as genai
import streamlit as st
from config import Config

logger = logging.getLogger(__name__)

class IntentExtractor:
    """Handles intent extraction from text using Google Gemini"""
    
    def __init__(self):
        """Initialize the intent extractor with Gemini model"""
        try:
            # Configure Gemini API
            if not Config.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY not found in environment variables")
            
            genai.configure(api_key=Config.GEMINI_API_KEY)
            
            # Initialize the model
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("Gemini model initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Gemini model: {e}")
            self.model = None
    
    def create_extraction_prompt(self, text: str) -> str:
        """
        Create a prompt for intent extraction
        
        Args:
            text: The transcribed text to analyze
            
        Returns:
            str: Formatted prompt for Gemini
        """
        prompt = f"""
        You are an AI assistant that extracts structured intent from user voice commands.
        
        Analyze the following text and extract the intent in JSON format according to this schema:
        
        {{
            "action": "send_email" | "schedule_meeting" | "show_analytics" | "show_stats" | "list_tasks" | "show_tasks" | "set_reminder" | "create_reminder" | "add_reminder" | "weather" | "time" | "current_time" | "help" | "clear_data" | "reset" | "general_query",
            "parameters": {{
                "to": "email address (for emails)",
                "subject": "email subject (for emails)",
                "body": "email content (for emails)",
                "date": "meeting date in YYYY-MM-DD format (for meetings)",
                "time": "meeting time in HH:MM format (for meetings)",
                "duration": "meeting duration like '1 hour' (for meetings)",
                "attendees": ["list of attendee emails (for meetings)"],
                "location": "meeting location (for meetings)",
                "task": "task description (for reminders)",
                "reminder_time": "when to remind (for reminders)",
                "location_query": "location for weather (for weather queries)",
                "query": "the user's question (for general queries)"
            }},
            "confidence": 0.0-1.0 (how confident you are about the extraction)
        }}
        
        Guidelines:
        - For emails: Extract recipient, subject, and body content
        - For meetings: Extract date, time, attendees, and other meeting details
        - For analytics: Use "show_analytics" or "show_stats" for statistics requests
        - For tasks: Use "list_tasks" or "show_tasks" for task-related queries
        - For reminders: Use "set_reminder", "create_reminder", or "add_reminder" with task and time
        - For weather: Use "weather" with location if specified
        - For time: Use "time" or "current_time" for time-related queries
        - For help: Use "help" for help requests
        - For data management: Use "clear_data" or "reset" for clearing data
        - For general queries: Extract the main question or request
        - Only include relevant parameters for each action type
        - Be conservative with confidence scores
        - If unclear, default to "general_query" action
        
        Text to analyze: "{text}"
        
        Return only the JSON response, no additional text.
        """
        return prompt
    
    def validate_extracted_intent(self, intent_data: Dict[str, Any]) -> bool:
        """
        Validate extracted intent against expected schema
        
        Args:
            intent_data: The extracted intent dictionary
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            # Check required fields
            if 'action' not in intent_data:
                return False
            
            if 'parameters' not in intent_data:
                return False
            
            if 'confidence' not in intent_data:
                return False
            
            # Validate action type
            valid_actions = [
                'send_email', 'schedule_meeting', 'show_analytics', 'show_stats',
                'list_tasks', 'show_tasks', 'set_reminder', 'create_reminder', 
                'add_reminder', 'weather', 'time', 'current_time', 'help',
                'clear_data', 'reset', 'general_query'
            ]
            if intent_data['action'] not in valid_actions:
                return False
            
            # Validate confidence score
            confidence = intent_data.get('confidence', 0)
            if not isinstance(confidence, (int, float)) or confidence < 0 or confidence > 1:
                return False
            
            # Validate parameters is a dictionary
            if not isinstance(intent_data['parameters'], dict):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Intent validation error: {e}")
            return False
    
    def extract_intent(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Extract structured intent from transcribed text
        
        Args:
            text: The transcribed text to analyze
            
        Returns:
            dict: Extracted intent data, or None if extraction failed
        """
        if not self.model:
            st.error("Gemini model not available. Please check your API key.")
            return None
        
        if not text or not text.strip():
            st.error("No text provided for intent extraction.")
            return None
        
        try:
            # Create the extraction prompt
            prompt = self.create_extraction_prompt(text)
            
            # Generate response using Gemini
            logger.info(f"Extracting intent from text: {text[:100]}...")
            response = self.model.generate_content(prompt)
            
            if not response.text:
                raise ValueError("Empty response from Gemini")
            
            # Parse JSON response
            try:
                response_text = response.text.strip()
                
                # Remove markdown code blocks if present
                if response_text.startswith('```json'):
                    response_text = response_text[7:]  # Remove ```json
                if response_text.endswith('```'):
                    response_text = response_text[:-3]  # Remove ```
                
                response_text = response_text.strip()
                intent_data = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                logger.error(f"Raw response: {response.text}")
                
                # Fallback: create a general query intent
                intent_data = {
                    "action": "general_query",
                    "parameters": {"query": text},
                    "confidence": 0.3
                }
            
            # Validate the extracted intent
            if not self.validate_extracted_intent(intent_data):
                logger.warning("Invalid intent structure, creating fallback")
                intent_data = {
                    "action": "general_query",
                    "parameters": {"query": text},
                    "confidence": 0.3
                }
            
            logger.info(f"Intent extracted successfully: {intent_data['action']}")
            return intent_data
            
        except Exception as e:
            logger.error(f"Intent extraction failed: {e}")
            st.error(f"Failed to extract intent: {str(e)}")
            
            # Return fallback intent
            return {
                "action": "general_query",
                "parameters": {"query": text},
                "confidence": 0.2
            }
    
    def get_intent_summary(self, intent_data: Dict[str, Any]) -> str:
        """
        Generate a human-readable summary of the extracted intent
        
        Args:
            intent_data: The extracted intent dictionary
            
        Returns:
            str: Human-readable intent summary
        """
        try:
            action = intent_data.get('action', 'unknown')
            params = intent_data.get('parameters', {})
            confidence = intent_data.get('confidence', 0)
            
            if action == 'send_email':
                to = params.get('to', 'unknown recipient')
                subject = params.get('subject', 'no subject')
                return f"Send email to {to} with subject: {subject} (confidence: {confidence:.1%})"
            
            elif action == 'schedule_meeting':
                date = params.get('date', 'unknown date')
                time = params.get('time', 'unknown time')
                return f"Schedule meeting on {date} at {time} (confidence: {confidence:.1%})"
            
            elif action == 'general_query':
                query = params.get('query', 'unknown query')
                return f"General query: {query[:50]}... (confidence: {confidence:.1%})"
            
            else:
                return f"Unknown action: {action} (confidence: {confidence:.1%})"
                
        except Exception as e:
            logger.error(f"Failed to generate intent summary: {e}")
            return "Unable to generate intent summary"

# Create global instance
intent_extractor = IntentExtractor()