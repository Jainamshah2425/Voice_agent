import logging
import base64
import email.mime.text
import email.mime.multipart
from typing import Optional, Dict, Any
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import streamlit as st
from config import Config

logger = logging.getLogger(__name__)

class EmailHandler:
    """Handles email operations using Gmail API"""
    
    def __init__(self):
        """Initialize the email handler"""
        self.service = None
        self.credentials = None
    
    def get_google_auth_flow(self):
        """Create and return Google OAuth2 flow"""
        try:
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": Config.GOOGLE_CLIENT_ID,
                        "client_secret": Config.GOOGLE_CLIENT_SECRET,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": [Config.GOOGLE_REDIRECT_URI]
                    }
                },
                scopes=Config.GOOGLE_SCOPES
            )
            flow.redirect_uri = Config.GOOGLE_REDIRECT_URI
            return flow
        except Exception as e:
            logger.error(f"Failed to create auth flow: {e}")
            return None
    
    def authenticate_user(self) -> bool:
        """
        Authenticate user with Google OAuth2 using standard redirect flow
        
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            # Check if we already have valid credentials in session state
            if 'google_credentials' in st.session_state:
                self.credentials = st.session_state.google_credentials
                if self.credentials and self.credentials.valid:
                    self.service = build('gmail', 'v1', credentials=self.credentials)
                    logger.info("Using existing valid credentials")
                    return True
                elif self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    try:
                        self.credentials.refresh(Request())
                        self.service = build('gmail', 'v1', credentials=self.credentials)
                        st.session_state.google_credentials = self.credentials
                        logger.info("Refreshed expired credentials")
                        return True
                    except Exception as refresh_error:
                        logger.warning(f"Failed to refresh credentials: {refresh_error}")
                        # Clear invalid credentials
                        del st.session_state.google_credentials
            
            # Check if we're handling an OAuth callback
            callback_result = self.handle_oauth_callback()
            if callback_result:
                logger.info("OAuth callback handled successfully")
                return True
            
            # Check if user entered authorization code manually
            if hasattr(st.session_state, 'gmail_auth_code') and st.session_state.gmail_auth_code:
                return self.process_auth_code(st.session_state.gmail_auth_code)
            
            # If no valid credentials, authentication is needed
            logger.info("No valid credentials found, authentication required")
            return False
            
            if not st.session_state.google_auth_pending:
                # Enhanced authentication UI
                st.markdown("### 🔐 Google Authentication Required")
                
                # Create columns for better layout
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.info("🎯 **To enable email and calendar features, please authenticate with your Google account.**")
                    
                    # Feature benefits
                    st.markdown("**✨ What you'll get access to:**")
                    st.markdown("- 📧 Send emails through voice commands")
                    st.markdown("- 📅 Schedule meetings and calendar events")
                    st.markdown("- 🤖 Automatic execution of voice requests")
                    st.markdown("- 🔒 Secure OAuth2 authentication")
                
                with col2:
                    st.markdown("### 🛡️ Security")
                    st.success("✅ OAuth2 Standard")
                    st.success("✅ No Password Storage")
                    st.success("✅ Limited Permissions")
                    st.success("✅ Session-based")
                
                # Get auth flow
                flow = self.get_google_auth_flow()
                if not flow:
                    st.error("❌ Failed to initialize Google authentication")
                    st.error("Please check your Google API configuration")
                    return False
                
                # Generate authorization URL
                auth_url, _ = flow.authorization_url(
                    prompt='consent',
                    access_type='offline',
                    include_granted_scopes='true'
                )
                
                # Enhanced authentication button
                st.markdown("---")
                st.markdown("### � Start Authentication")
                
                # Create authentication button with custom styling
                auth_button_html = f"""
                <div style="text-align: center; margin: 20px 0;">
                    <a href="{auth_url}" target="_blank" style="
                        display: inline-block;
                        background: linear-gradient(45deg, #4285f4, #34a853);
                        color: white;
                        padding: 15px 30px;
                        text-decoration: none;
                        border-radius: 8px;
                        font-size: 18px;
                        font-weight: bold;
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                        transition: transform 0.2s;
                    " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
                        🔗 Authenticate with Google
                    </a>
                </div>
                """
                st.markdown(auth_button_html, unsafe_allow_html=True)
                
                # Troubleshooting section
                with st.expander("🛠️ Troubleshooting: If you see 'Access blocked' error", expanded=False):
                    st.warning("⚠️ **If Google shows 'Access blocked: Voice_agent has not completed the Google verification process':**")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**Option 1: Developer Bypass**")
                        st.markdown("1. Click **'Advanced'** on the error page")
                        st.markdown("2. Click **'Go to Voice_agent (unsafe)'**")
                        st.markdown("3. This is safe for personal use")
                    
                    with col2:
                        st.markdown("**Option 2: Add Test User**")
                        st.markdown("1. Go to [Google Cloud Console](https://console.cloud.google.com)")
                        st.markdown("2. Navigate to **APIs & Services → OAuth consent screen**")
                        st.markdown("3. Add your email as a **Test User**")
                    
                    st.info("💡 **Note**: This app is in development mode and hasn't been verified by Google yet. This is normal for personal projects.")
                
                # Set flag to show we're waiting for auth
                st.session_state.google_auth_pending = True
                st.rerun()
            
            # Enhanced authorization code input section
            st.markdown("---")
            st.markdown("### 📋 Enter Authorization Code")
            
            # Instructions with visual steps
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**Step 1** 🖱️")
                st.info("Click the authentication link above")
            with col2:
                st.markdown("**Step 2** 🔐")
                st.info("Login with your Google account")
            with col3:
                st.markdown("**Step 3** 📝")
                st.info("Copy the authorization code")
            
            # Enhanced code input with better styling
            st.markdown("**Step 4**: Paste the authorization code below:")
            
            auth_code = st.text_input(
                "Authorization Code:",
                type="password",
                placeholder="Paste your Google authorization code here...",
                help="After clicking 'Allow' in Google, you'll see a page with an authorization code. Copy the entire code and paste it here.",
                key="gmail_auth_code"
            )
            
            # Show example of what the code looks like
            with st.expander("❓ What does the authorization code look like?", expanded=False):
                st.markdown("""
                The authorization code is a long string that looks like:
                ```
                4/0AY0e-g7...very-long-string...xyz
                ```
                - It starts with `4/` 
                - It's usually 60-100 characters long
                - Copy the **entire** code including `4/`
                """)
            
            # Process authorization code
            if auth_code and auth_code.strip():
                if self.process_auth_code(auth_code.strip()):
                    # Clear auth pending flag
                    st.session_state.google_auth_pending = False
                    
                    # Show what's now available
                    col1, col2 = st.columns(2)
                    with col1:
                        st.info("✅ Gmail: Ready for sending emails")
                    with col2:
                        st.info("✅ Calendar: Ready for scheduling meetings")
                    
                    st.markdown("### 🚀 **You're all set!**")
                    st.markdown("Now you can use voice commands like:")
                    st.markdown("- *'Send an email to john@example.com with subject Meeting tomorrow'*")
                    st.markdown("- *'Schedule a meeting at 2 PM tomorrow with the team'*")
                    
                    # Trigger page refresh to clear the auth interface
                    st.rerun()
                    return True
                else:
                    # Provide retry button
                    if st.button("🔄 Start Over", type="secondary"):
                        st.session_state.google_auth_pending = False
                        st.rerun()
                    return False
            
            elif auth_code == "":
                pass  # Empty input, don't show error
            else:
                st.warning("⚠️ Please enter the authorization code to continue")
            
            return False
            
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            st.error(f"Authentication failed: {str(e)}")
            return False
    
    def is_authenticated(self) -> bool:
        """
        Check if user is currently authenticated with Google
        
        Returns:
            bool: True if authenticated and credentials are valid
        """
        try:
            # Check if we have credentials in session state
            if 'google_credentials' in st.session_state:
                credentials = st.session_state.google_credentials
                if credentials and credentials.valid:
                    return True
                elif credentials and credentials.expired and credentials.refresh_token:
                    # Try to refresh the token
                    try:
                        credentials.refresh(Request())
                        st.session_state.google_credentials = credentials
                        return True
                    except Exception as e:
                        logger.warning(f"Failed to refresh credentials: {e}")
                        return False
            return False
        except Exception as e:
            logger.error(f"Error checking authentication status: {e}")
            return False
    
    def handle_oauth_callback(self) -> bool:
        """
        Handle OAuth callback with authorization code from URL parameters
        
        Returns:
            bool: True if callback handled successfully, False otherwise
        """
        try:
            # Check if we have authorization code in URL parameters
            query_params = st.query_params
            if 'code' in query_params:
                auth_code = query_params['code']
                logger.info(f"Processing OAuth callback with auth code: {auth_code[:10]}...")
                
                # Exchange authorization code for credentials
                flow = self.get_google_auth_flow()
                if not flow:
                    st.error("Failed to initialize authentication flow")
                    logger.error("Failed to get auth flow during callback")
                    return False
                
                with st.spinner("🔄 Completing authentication..."):
                    try:
                        flow.fetch_token(code=auth_code)
                        self.credentials = flow.credentials
                        
                        # Store credentials in session state
                        st.session_state.google_credentials = self.credentials
                        
                        # Build Gmail service
                        self.service = build('gmail', 'v1', credentials=self.credentials)
                        
                        # Get user info and store it
                        try:
                            oauth_service = build('oauth2', 'v2', credentials=self.credentials)
                            user_info = oauth_service.userinfo().get().execute()
                            st.session_state.user_info = user_info
                            logger.info(f"User authenticated: {user_info.get('email', 'Unknown')}")
                        except Exception as user_info_error:
                            logger.warning(f"Failed to get user info: {user_info_error}")
                        
                        # Clear the URL parameters
                        st.query_params.clear()
                        
                        # Show success message
                        st.success("🎉 **Authentication Successful!**")
                        
                        logger.info("OAuth callback completed successfully")
                        return True
                        
                    except Exception as token_error:
                        st.error(f"Failed to exchange authorization code: {str(token_error)}")
                        logger.error(f"Token exchange failed: {token_error}")
                        return False
                    
                    # Auto-refresh the page to show authenticated state
                    st.rerun()
                    
                return True
                
        except Exception as e:
            logger.error(f"OAuth callback error: {e}")
            st.error(f"Authentication failed: {str(e)}")
            # Clear any problematic query params
            st.query_params.clear()
            
        return False
    
    def process_auth_code(self, auth_code: str) -> bool:
        """
        Process authorization code from manual input
        
        Args:
            auth_code: Authorization code from Google OAuth
            
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            if not auth_code or not auth_code.strip():
                return False
                
            logger.info(f"Processing manual auth code: {auth_code[:10]}...")
            
            # Get OAuth flow
            flow = self.get_google_auth_flow()
            if not flow:
                st.error("Failed to initialize authentication flow")
                return False
            
            with st.spinner("🔄 Authenticating with Google..."):
                try:
                    # Exchange authorization code for credentials
                    flow.fetch_token(code=auth_code.strip())
                    self.credentials = flow.credentials
                    
                    # Store credentials in session state
                    st.session_state.google_credentials = self.credentials
                    
                    # Build Gmail service
                    self.service = build('gmail', 'v1', credentials=self.credentials)
                    
                    # Get user info
                    try:
                        oauth_service = build('oauth2', 'v2', credentials=self.credentials)
                        user_info = oauth_service.userinfo().get().execute()
                        st.session_state.user_info = user_info
                        logger.info(f"User authenticated: {user_info.get('email', 'Unknown')}")
                    except Exception as user_info_error:
                        logger.warning(f"Failed to get user info: {user_info_error}")
                    
                    # Clear the auth code from session
                    if hasattr(st.session_state, 'gmail_auth_code'):
                        del st.session_state.gmail_auth_code
                    
                    st.success("🎉 **Authentication Successful!**")
                    logger.info("Manual auth code processed successfully")
                    return True
                    
                except Exception as token_error:
                    st.error(f"Authentication failed: {str(token_error)}")
                    logger.error(f"Token exchange failed: {token_error}")
                    return False
                    
        except Exception as e:
            st.error(f"Authentication error: {str(e)}")
            logger.error(f"Auth code processing failed: {e}")
            return False
    
    def show_login_button(self):
        """Show Google login button with standard OAuth flow"""
        try:
            flow = self.get_google_auth_flow()
            if not flow:
                st.error("❌ Failed to initialize Google authentication")
                st.error("Please check your Google API configuration")
                return
            
            # Generate authorization URL
            auth_url, state = flow.authorization_url(
                prompt='consent',
                access_type='offline',
                include_granted_scopes='true'
            )
            
            # Enhanced login UI
            st.markdown("### 🔐 Google Authentication Required")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.info("🎯 **Sign in with Google to unlock voice features**")
                
                # Create a prominent login button
                login_button_html = f"""
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{auth_url}" target="_self" style="
                        display: inline-block;
                        background: linear-gradient(45deg, #4285f4, #34a853, #ea4335, #fbbc05);
                        color: white;
                        padding: 20px 40px;
                        text-decoration: none;
                        border-radius: 50px;
                        font-size: 20px;
                        font-weight: bold;
                        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
                        transition: all 0.3s ease;
                        border: none;
                        cursor: pointer;
                    " onmouseover="this.style.transform='scale(1.05)'; this.style.boxShadow='0 8px 25px rgba(0,0,0,0.2)'" 
                       onmouseout="this.style.transform='scale(1)'; this.style.boxShadow='0 6px 20px rgba(0,0,0,0.15)'">
                        🚀 Sign in with Google
                    </a>
                </div>
                """
                st.markdown(login_button_html, unsafe_allow_html=True)
                
                st.markdown("**✨ What you'll get:**")
                st.markdown("- 📧 Send emails through voice commands")
                st.markdown("- 📅 Schedule meetings automatically")
                st.markdown("- 🤖 Instant voice command execution")
                
            with col2:
                st.markdown("### 🛡️ **Secure**")
                st.success("✅ OAuth2 Standard")
                st.success("✅ Google Verified")
                st.success("✅ No Passwords")
                st.success("✅ Secure Tokens")
                
                st.markdown("### ⚡ **Fast**")
                st.info("One-click login")
                st.info("Instant access")
                st.info("Auto-execution")
                
        except Exception as e:
            logger.error(f"Login button error: {e}")
            st.error(f"Failed to create login button: {str(e)}")
    
    def create_message(self, to: str, subject: str, body: str, sender: str = "me") -> Optional[Dict]:
        """
        Create an email message
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body
            sender: Sender (default: "me")
            
        Returns:
            dict: Email message object, or None if creation failed
        """
        try:
            # Create message
            message = email.mime.text.MIMEText(body)
            message['to'] = to
            message['subject'] = subject
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            return {'raw': raw_message}
            
        except Exception as e:
            logger.error(f"Failed to create email message: {e}")
            return None
    
    def send_email(self, to: str, subject: str, body: str) -> bool:
        """
        Send an email using Gmail API
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body content
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Ensure authentication
            if not self.authenticate_user():
                return False
            
            if not self.service:
                st.error("Gmail service not available")
                return False
            
            # Validate inputs
            if not to or not to.strip():
                st.error("Recipient email address is required")
                return False
            
            if not subject or not subject.strip():
                subject = "(No Subject)"
            
            if not body or not body.strip():
                body = "(No content)"
            
            # Create email message
            message = self.create_message(to.strip(), subject.strip(), body.strip())
            if not message:
                st.error("Failed to create email message")
                return False
            
            # Send email
            logger.info(f"Sending email to {to} with subject: {subject}")
            
            result = self.service.users().messages().send(
                userId="me",
                body=message
            ).execute()
            
            if result:
                logger.info(f"Email sent successfully. Message ID: {result.get('id')}")
                st.success(f"Email sent successfully to {to}")
                return True
            else:
                st.error("Failed to send email")
                return False
                
        except HttpError as error:
            logger.error(f"Gmail API error: {error}")
            st.error(f"Gmail API error: {error}")
            return False
        except Exception as e:
            logger.error(f"Email sending failed: {e}")
            st.error(f"Failed to send email: {str(e)}")
            return False
    
    def validate_email_parameters(self, params: Dict[str, Any]) -> tuple[bool, str]:
        """
        Validate email parameters
        
        Args:
            params: Email parameters dictionary
            
        Returns:
            tuple: (is_valid, error_message)
        """
        try:
            # Check required parameters
            if 'to' not in params or not params['to']:
                return False, "Recipient email address is required"
            
            # Basic email validation
            to_email = params['to'].strip()
            if '@' not in to_email or '.' not in to_email:
                return False, "Invalid email address format"
            
            # Subject is optional but should be string if provided
            if 'subject' in params and params['subject'] is not None:
                if not isinstance(params['subject'], str):
                    return False, "Subject must be a string"
            
            # Body is optional but should be string if provided
            if 'body' in params and params['body'] is not None:
                if not isinstance(params['body'], str):
                    return False, "Body must be a string"
            
            return True, ""
            
        except Exception as e:
            logger.error(f"Parameter validation error: {e}")
            return False, f"Parameter validation failed: {str(e)}"
    
    def process_email_intent(self, params: Dict[str, Any]) -> bool:
        """
        Process email intent with parameters
        
        Args:
            params: Email parameters from intent extraction
            
        Returns:
            bool: True if email processed successfully, False otherwise
        """
        try:
            # Validate parameters
            is_valid, error_msg = self.validate_email_parameters(params)
            if not is_valid:
                st.error(f"Invalid email parameters: {error_msg}")
                return False
            
            # Extract parameters
            to = params.get('to', '').strip()
            subject = params.get('subject', '').strip() or "(No Subject)"
            body = params.get('body', '').strip() or "(No content)"
            
            # Send email
            return self.send_email(to, subject, body)
            
        except Exception as e:
            logger.error(f"Email processing failed: {e}")
            st.error(f"Failed to process email: {str(e)}")
            return False

# Create global instance
email_handler = EmailHandler()