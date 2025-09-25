import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import streamlit as st
from config import Config

logger = logging.getLogger(__name__)

class CalendarHandler:
    """Handles calendar operations using Google Calendar API"""
    
    def __init__(self):
        """Initialize the calendar handler"""
        self.service = None
        self.credentials = None
    
    def authenticate_user(self) -> bool:
        """
        Authenticate user with Google OAuth2 (reuse from email handler)
        
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            # Check if we already have valid credentials in session state
            if 'google_credentials' in st.session_state:
                self.credentials = st.session_state.google_credentials
                if self.credentials and self.credentials.valid:
                    self.service = build('calendar', 'v3', credentials=self.credentials)
                    return True
                elif self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    self.credentials.refresh(Request())
                    self.service = build('calendar', 'v3', credentials=self.credentials)
                    st.session_state.google_credentials = self.credentials
                    return True
            
            # If no valid credentials, user needs to authenticate via email handler first
            if 'google_credentials' not in st.session_state:
                st.warning("📅 Google authentication required for calendar access.")
                st.info("💡 Please authenticate Gmail first (they use the same Google account)")
                return False
            else:
                st.info("✅ Using existing Google authentication for calendar access")
                return False
            
        except Exception as e:
            logger.error(f"Calendar authentication error: {e}")
            st.error(f"Calendar authentication failed: {str(e)}")
            return False
    
    def parse_date_time(self, date_str: str, time_str: str) -> Optional[datetime]:
        """
        Parse date and time strings into datetime object
        
        Args:
            date_str: Date string in YYYY-MM-DD format
            time_str: Time string in HH:MM format
            
        Returns:
            datetime: Parsed datetime object, or None if parsing failed
        """
        try:
            # Parse date
            if not date_str or date_str.strip() == "":
                # Default to tomorrow if no date provided
                date_obj = datetime.now().date() + timedelta(days=1)
            else:
                date_obj = datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
            
            # Parse time
            if not time_str or time_str.strip() == "":
                # Default to 9:00 AM if no time provided
                time_obj = datetime.strptime("09:00", "%H:%M").time()
            else:
                time_obj = datetime.strptime(time_str.strip(), "%H:%M").time()
            
            # Combine date and time
            return datetime.combine(date_obj, time_obj)
            
        except ValueError as e:
            logger.error(f"Date/time parsing error: {e}")
            return None
    
    def parse_duration(self, duration_str: str) -> int:
        """
        Parse duration string into minutes
        
        Args:
            duration_str: Duration string like "1 hour", "30 minutes", "1.5 hours"
            
        Returns:
            int: Duration in minutes
        """
        try:
            if not duration_str or duration_str.strip() == "":
                return 60  # Default to 1 hour
            
            duration_str = duration_str.lower().strip()
            
            # Extract number and unit
            if "hour" in duration_str:
                # Extract number before "hour"
                parts = duration_str.split("hour")[0].strip()
                hours = float(parts) if parts else 1.0
                return int(hours * 60)
            elif "minute" in duration_str:
                # Extract number before "minute"
                parts = duration_str.split("minute")[0].strip()
                minutes = float(parts) if parts else 30
                return int(minutes)
            else:
                # Try to parse as number (assume hours)
                try:
                    hours = float(duration_str)
                    return int(hours * 60)
                except ValueError:
                    return 60  # Default to 1 hour
                    
        except Exception as e:
            logger.error(f"Duration parsing error: {e}")
            return 60  # Default to 1 hour
    
    def create_calendar_event(self, summary: str, start_datetime: datetime, 
                            end_datetime: datetime, attendees: List[str] = None,
                            location: str = None, description: str = None) -> Dict:
        """
        Create a calendar event object
        
        Args:
            summary: Event title
            start_datetime: Event start time
            end_datetime: Event end time
            attendees: List of attendee email addresses
            location: Event location
            description: Event description
            
        Returns:
            dict: Calendar event object
        """
        # Use system default timezone - Google Calendar will handle conversion
        event = {
            'summary': summary,
            'start': {
                'dateTime': start_datetime.isoformat(),
                'timeZone': 'America/New_York',  # Change this to your local timezone
            },
            'end': {
                'dateTime': end_datetime.isoformat(),
                'timeZone': 'America/New_York',  # Change this to your local timezone  
            },
        }
        
        if location:
            event['location'] = location
        
        if description:
            event['description'] = description
        
        if attendees:
            event['attendees'] = [{'email': email.strip()} for email in attendees if email.strip()]
        
        return event
    
    def schedule_meeting(self, summary: str, date: str, time: str, 
                        duration: str = "1 hour", attendees: List[str] = None,
                        location: str = None, description: str = None) -> bool:
        """
        Schedule a meeting using Google Calendar API
        
        Args:
            summary: Meeting title/subject
            date: Meeting date in YYYY-MM-DD format
            time: Meeting time in HH:MM format
            duration: Meeting duration (e.g., "1 hour", "30 minutes")
            attendees: List of attendee email addresses
            location: Meeting location
            description: Meeting description
            
        Returns:
            bool: True if meeting scheduled successfully, False otherwise
        """
        try:
            logger.info(f"Starting calendar event creation - Summary: {summary}, Date: {date}, Time: {time}")
            
            # Ensure authentication
            if not self.authenticate_user():
                logger.error("Calendar authentication failed")
                st.error("❌ Calendar authentication failed. Please sign in to Google.")
                return False
            
            if not self.service:
                logger.error("Calendar service not available")
                st.error("Calendar service not available")
                return False
            
            logger.info("Calendar service authenticated successfully")
            
            # Parse start datetime
            start_datetime = self.parse_date_time(date, time)
            if not start_datetime:
                logger.error(f"Failed to parse date/time: {date} {time}")
                st.error("Invalid date or time format")
                return False
            
            logger.info(f"Parsed datetime: {start_datetime}")
            
            # Calculate end datetime
            duration_minutes = self.parse_duration(duration)
            end_datetime = start_datetime + timedelta(minutes=duration_minutes)
            
            # Create event
            event = self.create_calendar_event(
                summary=summary or "Voice Assistant Meeting",
                start_datetime=start_datetime,
                end_datetime=end_datetime,
                attendees=attendees,
                location=location,
                description=description
            )
            
            # Schedule the event
            logger.info(f"Scheduling meeting: {summary} on {date} at {time}")
            logger.info(f"Event object: {event}")
            
            st.info("🔄 Creating event in Google Calendar...")
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            logger.info(f"Calendar API response: {created_event}")
            
            if created_event:
                event_id = created_event.get('id')
                event_link = created_event.get('htmlLink')
                
                logger.info(f"Meeting scheduled successfully. Event ID: {event_id}")
                st.success(f"Meeting scheduled successfully!")
                st.info(f"Meeting: {summary}")
                st.info(f"Date & Time: {start_datetime.strftime('%Y-%m-%d %H:%M')}")
                st.info(f"Duration: {duration}")
                
                if attendees:
                    st.info(f"Attendees: {', '.join(attendees)}")
                
                if location:
                    st.info(f"Location: {location}")
                
                if event_link:
                    st.markdown(f"[View in Google Calendar]({event_link})")
                
                return True
            else:
                st.error("Failed to schedule meeting")
                return False
                
        except HttpError as error:
            logger.error(f"Calendar API error: {error}")
            st.error(f"Calendar API error: {error}")
            return False
        except Exception as e:
            logger.error(f"Meeting scheduling failed: {e}")
            st.error(f"Failed to schedule meeting: {str(e)}")
            return False
    
    def validate_meeting_parameters(self, params: Dict[str, Any]) -> tuple[bool, str]:
        """
        Validate meeting parameters
        
        Args:
            params: Meeting parameters dictionary
            
        Returns:
            tuple: (is_valid, error_message)
        """
        try:
            # Date validation
            if 'date' in params and params['date']:
                try:
                    datetime.strptime(params['date'], "%Y-%m-%d")
                except ValueError:
                    return False, "Invalid date format. Use YYYY-MM-DD"
            
            # Time validation
            if 'time' in params and params['time']:
                try:
                    datetime.strptime(params['time'], "%H:%M")
                except ValueError:
                    return False, "Invalid time format. Use HH:MM"
            
            # Attendees validation
            if 'attendees' in params and params['attendees']:
                if not isinstance(params['attendees'], list):
                    return False, "Attendees must be a list of email addresses"
                
                for email in params['attendees']:
                    if not isinstance(email, str) or '@' not in email:
                        return False, f"Invalid email address: {email}"
            
            return True, ""
            
        except Exception as e:
            logger.error(f"Parameter validation error: {e}")
            return False, f"Parameter validation failed: {str(e)}"
    
    def process_meeting_intent(self, params: Dict[str, Any]) -> bool:
        """
        Process meeting intent with parameters
        
        Args:
            params: Meeting parameters from intent extraction
            
        Returns:
            bool: True if meeting processed successfully, False otherwise
        """
        try:
            # Validate parameters
            is_valid, error_msg = self.validate_meeting_parameters(params)
            if not is_valid:
                st.error(f"Invalid meeting parameters: {error_msg}")
                return False
            
            # Extract parameters with defaults
            summary = params.get('subject', 'Voice Assistant Meeting')
            date = params.get('date', '')
            time = params.get('time', '')
            duration = params.get('duration', '1 hour')
            attendees = params.get('attendees', [])
            location = params.get('location', '')
            description = params.get('body', '')  # Use body as description
            
            # Schedule meeting
            return self.schedule_meeting(
                summary=summary,
                date=date,
                time=time,
                duration=duration,
                attendees=attendees,
                location=location,
                description=description
            )
            
        except Exception as e:
            logger.error(f"Meeting processing failed: {e}")
            st.error(f"Failed to process meeting: {str(e)}")
            return False

# Create global instance
calendar_handler = CalendarHandler()