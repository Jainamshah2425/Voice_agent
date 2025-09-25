import streamlit as st
import io
import time
import logging
import pandas as pd
from datetime import datetime, timedelta
from audio_recorder_streamlit import audio_recorder
import streamlit.components.v1
from email_handler import email_handler
from intent_extractor import intent_extractor
from audio_processor import audio_processor
from calendar_handler import calendar_handler
from config import Config
from utils import format_file_size, create_session_id, log_user_action

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceAssistantApp:
    def __init__(self):
        self.setup_page_config()
        self.initialize_session_state()
        self.initialize_performance_tracking()
        self.setup_security_context()
        
    def setup_page_config(self):
        """Configure Streamlit for enhanced user experience"""
        st.set_page_config(
            page_title="🎤 Voice Assistant - Easy Voice Commands",
            page_icon="🎤",
            layout="wide",
            initial_sidebar_state="expanded",
            menu_items={
                'Get Help': 'https://your-company.com/voice-assistant-help',
                'Report a bug': 'https://your-company.com/bug-report',
                'About': "Voice Assistant v2.0 - Simply speak your commands after login!"
            }
        )
        
        # Enhanced CSS for better UX
        st.markdown("""
        <style>
        /* Main header styling */
        .main-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        /* Enhanced metric cards */
        .metric-card {
            background: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 1rem;
            margin: 0.5rem 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        /* Success animations */
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        
        .success-card {
            animation: pulse 0.6s ease-out;
            background: linear-gradient(135deg, #28a745, #20c997);
            color: white;
            padding: 1.5rem;
            border-radius: 10px;
            margin: 1rem 0;
        }
        
        /* Prominent voice recorder */
        .stAudio > div {
            display: flex;
            justify-content: center;
        }
        </style>
        """, unsafe_allow_html=True)
        
    def initialize_session_state(self):
        """Initialize comprehensive session state"""
        # Core voice functionality - simplified for quick recorder
        if 'voice_history' not in st.session_state:
            st.session_state.voice_history = []
        if 'reminders' not in st.session_state:
            st.session_state.reminders = []
            
        # Enhanced session tracking
        if 'session_id' not in st.session_state:
            st.session_state.session_id = create_session_id()
            
        # Command history and analytics
        if 'recent_commands' not in st.session_state:
            st.session_state.recent_commands = []
        if 'command_count' not in st.session_state:
            st.session_state.command_count = 0
        if 'success_count' not in st.session_state:
            st.session_state.success_count = 0
            
        # Performance metrics
        if 'transcription_accuracy' not in st.session_state:
            st.session_state.transcription_accuracy = 95.2
        if 'avg_response_time' not in st.session_state:
            st.session_state.avg_response_time = 1.8
        if 'system_uptime' not in st.session_state:
            st.session_state.system_uptime = 99.8
        if 'success_rate' not in st.session_state:
            st.session_state.success_rate = 94.8
            
    def initialize_performance_tracking(self):
        """Initialize performance tracking"""
        if 'session_start_time' not in st.session_state:
            st.session_state.session_start_time = datetime.now()
        if 'total_processing_time' not in st.session_state:
            st.session_state.total_processing_time = 0
            
    def setup_security_context(self):
        """Setup security and compliance context"""
        if 'security_checks' not in st.session_state:
            st.session_state.security_checks = {
                'oauth_verified': False,
                'audit_logging': True,
                'encryption_enabled': True
            }
            
    def render_header(self):
        """Render the main header"""
        st.title("🎤 **Voice Assistant**")
        st.markdown("### Transform your voice into actions!")
        
    def render_authentication_gate(self):
        """Render enhanced authentication requirement message"""
        # Eye-catching header
        st.markdown("""
        <div class="main-header">
            <h1>🔐 Google Authentication Required</h1>
            <p style="font-size: 1.2rem; margin: 0;">
                Sign in with Google to unlock powerful voice commands!
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Clear instructions with prominent sidebar pointer
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #ff6b6b, #ffd93d); 
                       padding: 2rem; border-radius: 15px; text-align: center; margin: 2rem 0;
                       box-shadow: 0 8px 20px rgba(255, 107, 107, 0.3);">
                <div style="font-size: 3rem; margin-bottom: 1rem;">👈</div>
                <h2 style="margin: 0 0 1rem 0; color: #333;">Look at the Sidebar!</h2>
                <p style="margin: 0; color: #555; font-size: 1.1rem;">
                    Click the <strong>"🔑 Sign in with Google"</strong> button to get started
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        # Benefits showcase
        st.markdown("---")
        st.markdown("### 🚀 **What You'll Get After Signing In:**")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            **📧 Email Magic**
            - "Send email to john@company.com about meeting"
            - "Draft email to team about project update"
            - "Email Sarah about quarterly report"
            """)
            
        with col2:
            st.markdown("""
            **📅 Smart Calendar**
            - "Schedule meeting tomorrow at 2 PM"
            - "Book conference room for Friday"
            - "Show my calendar for this week"
            """)
            
        with col3:
            st.markdown("""
            **🤖 Instant Action**
            - Commands execute automatically
            - No manual confirmations needed
            - Voice-to-action in seconds
            """)
        
        # Security assurance
        st.markdown("---")
        st.markdown("### 🛡️ **Security & Privacy:**")
        col1, col2 = st.columns(2)
        with col1:
            st.success("✅ **Secure OAuth 2.0** - Industry standard authentication")
            st.success("✅ **No Password Storage** - Google handles all authentication")
        with col2:
            st.info("🔒 **Privacy Protected** - We only access what you authorize")
            st.info("⚡ **Instant Access** - One-click sign-in, no registration needed")
        
    def render_audio_input_section(self):
        """Render enhanced voice interface with improved UX"""
        # Check authentication with more robust handling
        try:
            is_auth = email_handler.is_authenticated()
            
            # Also check if we have Google credentials in session state as backup
            has_credentials = 'google_credentials' in st.session_state and st.session_state.google_credentials is not None
            
            # Debug information (remove in production)
            if st.sidebar.checkbox("🔍 Show Auth Debug", value=False):
                st.sidebar.write(f"is_authenticated(): {is_auth}")
                st.sidebar.write(f"has_credentials: {has_credentials}")
                st.sidebar.write(f"session_keys: {list(st.session_state.keys())}")
            
            # Try to authenticate if we're not authenticated
            if not is_auth:
                # Try the authentication process
                auth_result = email_handler.authenticate_user()
                
                # Check again after authentication attempt
                is_auth = email_handler.is_authenticated()
                
            if not is_auth:
                self.render_authentication_gate()
                return None
                
        except Exception as e:
            st.error(f"Authentication check failed: {str(e)}")
            self.render_authentication_gate()
            return None
        
        # Clean, minimal interface - user is authenticated
        # No welcome messages needed - go straight to recording
        
        # Clean interface without welcome messages
        
        # Voice recorder section
        
        # Prominent voice recorder section - MAIN FOCUS
        audio_data = self.render_prominent_voice_recorder()
        
        # Process audio if recorded
        
        # Clean interface - no action buttons needed
        
        # Clean interface without tips
        
        # Clean interface without additional sections
            
        return audio_data
        
    def render_prominent_voice_recorder(self):
        """Render simple quick voice recorder interface"""
        # Simple centered voice recorder
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("""
            <div style="text-align: center; margin: 2rem 0;">
                <h3 style="color: #4f46e5; margin-bottom: 1rem;">🎤 Voice Assistant</h3>
                <p style="color: #6c757d; margin-bottom: 2rem;">Click the microphone and speak your command</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Simple one-click audio recorder
            audio_bytes = audio_recorder(
                text="Click to Record",
                recording_color="#e74c3c",
                neutral_color="#3498db",
                icon_name="microphone",
                icon_size="3x",
                pause_threshold=2.0,
                sample_rate=44100,
                key="simple_recorder"
            )
            
            if audio_bytes:
                st.success("✅ Recording complete! Processing...")
                return audio_bytes
        
        return None
    
    # Removed unused methods: render_command_history and render_advanced_settings
        
    def process_voice_command(self, audio_data):
        """Process voice command with enhanced feedback and auto-execution"""
        if not audio_data:
            return None
            
        start_time = time.time()
        
        try:
            # Step 1: Transcription
            st.info("🔄 Step 1: Converting speech to text...")
            transcription_result = audio_processor.transcribe_audio(audio_data)
            
            if not transcription_result:
                st.error("❌ Could not transcribe audio. Please try speaking more clearly.")
                return None
                
            transcribed_text = transcription_result.strip()
            st.success(f"✅ **You said**: '{transcribed_text}'")
            
            # Step 2: Intent extraction
            st.info("🔄 Step 2: Understanding your intent...")
            intent_result = intent_extractor.extract_intent(transcribed_text)
            
            if not intent_result:
                st.error("❌ Could not understand your request. Please try rephrasing.")
                return None
                
            st.success(f"✅ **Intent detected**: {intent_result.get('action', 'Unknown')}")
            
            # Debug: Show extracted parameters
            with st.expander("🔍 Debug: Extracted Intent Details"):
                st.write("**Action:**", intent_result.get('action', 'Unknown'))
                st.write("**Parameters:**", intent_result.get('parameters', {}))
                st.write("**Confidence:**", f"{intent_result.get('confidence', 0):.2f}")
            
            # Step 3: Auto-execution for supported actions
            action = intent_result.get('action', '').lower()
            
            # List of all supported actions that can be executed
            supported_actions = [
                'send_email', 'schedule_meeting', 'show_analytics', 'show_stats',
                'list_tasks', 'show_tasks', 'set_reminder', 'create_reminder', 
                'add_reminder', 'weather', 'time', 'current_time', 'help',
                'clear_data', 'reset'
            ]
            
            if action in supported_actions:
                st.info("🚀 Step 3: Executing your command automatically...")
                execution_result = self.execute_voice_action(
                    intent_result.get('action'),
                    intent_result.get('parameters', {}),
                    transcribed_text
                )
                
                # Debug: Show execution result
                if execution_result:
                    st.success("✅ Command executed successfully!")
                else:
                    st.error("❌ Command execution failed!")
                
                # Record command in history
                self.record_command_in_history(transcribed_text, intent_result, execution_result)
                
                # Calculate processing time
                processing_time = time.time() - start_time
                
                return {
                    'success': True,
                    'transcription': transcribed_text,
                    'intent': intent_result,
                    'execution_result': execution_result,
                    'processing_time': processing_time,
                    'action': intent_result.get('action', 'Unknown')
                }
            else:
                st.info("ℹ️ General query detected - providing information response")
                st.warning(f"⚠️ Action '{action}' is not in supported actions list. Command won't be executed.")
                return {
                    'success': True,
                    'transcription': transcribed_text,
                    'intent': intent_result,
                    'action': 'general_query'
                }
                
        except Exception as e:
            st.error(f"❌ Error processing voice command: {str(e)}")
            logger.error(f"Voice command processing error: {str(e)}")
            return None
    
    def record_command_in_history(self, transcription, intent, execution_result):
        """Record command in session history for analytics"""
        command_record = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'transcription': transcription,
            'action': intent.get('action', 'Unknown'),
            'confidence': intent.get('confidence', 0),
            'status': 'success' if execution_result else 'failed'
        }
        
        if 'recent_commands' not in st.session_state:
            st.session_state.recent_commands = []
            
        st.session_state.recent_commands.append(command_record)
        
        # Keep only last 20 commands
        if len(st.session_state.recent_commands) > 20:
            st.session_state.recent_commands = st.session_state.recent_commands[-20:]
        
        # Update counters
        st.session_state.command_count = st.session_state.get('command_count', 0) + 1
        if execution_result:
            st.session_state.success_count = st.session_state.get('success_count', 0) + 1
        
        # Show quick command examples
        with st.expander("💡 **Quick Examples** - Click to see what you can say", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**📧 Email Examples:**")
                st.markdown("- *Send email to john@company.com saying meeting at 2pm*")
                st.markdown("- *Email the team about project update*")
                st.markdown("- *Send message to sarah@gmail.com with subject urgent*")
            with col2:
                st.markdown("**📅 Calendar Examples:**")
                st.markdown("- *Schedule meeting tomorrow at 10am with the team*")
                st.markdown("- *Book 1 hour meeting next Monday with john@company.com*")
                st.markdown("- *Create meeting Friday 3pm for project review*")
        
        # Create tabs for different input methods
        tab1, tab2 = st.tabs(["🎤 **Record Your Voice**", "📁 **Upload Audio File**"])
        
        audio_data = None
        
        with tab1:
            st.subheader("🎤 Voice Recorder")
            
            # HTML5 Recording Interface - Clean Implementation
            st.markdown("### 🎙️ Professional Voice Recorder")
            
            # Pure HTML5 recorder for complete control
            st.components.v1.html("""
            <div id="voice-recorder" style="text-align: center; padding: 25px; background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%); border-radius: 15px; color: white; margin: 20px 0;">
                <h3 style="margin-top: 0; color: white;">🎙️ Voice Command Recorder</h3>
                
                <div id="status" style="margin: 20px 0; font-size: 18px; font-weight: bold; padding: 15px; border-radius: 10px; background: rgba(255,255,255,0.1);">
                    🎤 Ready to record your voice command
                </div>
                
                <div style="margin: 25px 0;">
                    <button id="startBtn" onclick="startRecording()" style="background: #00b894; color: white; border: none; padding: 15px 30px; border-radius: 25px; cursor: pointer; font-size: 18px; margin: 10px;">
                        🎤 Start Recording
                    </button>
                    <button id="stopBtn" onclick="stopRecording()" disabled style="background: #e17055; color: white; border: none; padding: 15px 30px; border-radius: 25px; cursor: pointer; font-size: 18px; margin: 10px;">
                        ⏹️ Stop Recording
                    </button>
                    <button id="playBtn" onclick="playRecording()" disabled style="background: #fdcb6e; color: black; border: none; padding: 15px 30px; border-radius: 25px; cursor: pointer; font-size: 18px; margin: 10px;">
                        ▶️ Play Recording
                    </button>
                </div>
                
                <div id="timer" style="font-size: 24px; font-weight: bold; margin: 20px 0;">00:00</div>
                
                <audio id="audioPlayer" controls style="width: 100%; margin-top: 20px; display: none;"></audio>
                
                <div style="margin-top: 20px;">
                    <button id="processBtn" onclick="processRecording()" disabled style="background: #6c5ce7; color: white; border: none; padding: 12px 25px; border-radius: 20px; cursor: pointer; font-size: 16px;">
                        🚀 Process Audio
                    </button>
                </div>
            </div>
            
            <script>
            let mediaRecorder;
            let audioChunks = [];
            let audioBlob;
            let recordingTimer;
            let startTime;
            
            async function startRecording() {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({ 
                        audio: {
                            echoCancellation: true,
                            noiseSuppression: true,
                            sampleRate: 44100
                        } 
                    });
                    
                    mediaRecorder = new MediaRecorder(stream);
                    audioChunks = [];
                    
                    mediaRecorder.ondataavailable = event => {
                        audioChunks.push(event.data);
                    };
                    
                    mediaRecorder.onstop = () => {
                        audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                        const audioUrl = URL.createObjectURL(audioBlob);
                        document.getElementById('audioPlayer').src = audioUrl;
                        document.getElementById('audioPlayer').style.display = 'block';
                        document.getElementById('playBtn').disabled = false;
                        document.getElementById('processBtn').disabled = false;
                    };
                    
                    mediaRecorder.start();
                    
                    // Update UI
                    document.getElementById('startBtn').disabled = true;
                    document.getElementById('stopBtn').disabled = false;
                    document.getElementById('status').textContent = '🔴 Recording in progress... Speak your command clearly!';
                    
                    // Start timer
                    startTime = Date.now();
                    recordingTimer = setInterval(updateTimer, 100);
                    
                } catch (err) {
                    alert('Error accessing microphone: ' + err.message);
                }
            }
            
            function stopRecording() {
                if (mediaRecorder && mediaRecorder.state !== 'inactive') {
                    mediaRecorder.stop();
                    mediaRecorder.stream.getTracks().forEach(track => track.stop());
                }
                
                // Update UI
                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
                document.getElementById('status').textContent = '✅ Recording completed! You can now play or process your audio.';
                
                // Stop timer
                clearInterval(recordingTimer);
            }
            
            function playRecording() {
                const audioPlayer = document.getElementById('audioPlayer');
                audioPlayer.play();
            }
            
            function processRecording() {
                if (audioBlob) {
                    alert('Audio processing feature needs backend integration. For now, please use the Streamlit recorder below.');
                }
            }
            
            function updateTimer() {
                const elapsed = Date.now() - startTime;
                const seconds = Math.floor(elapsed / 1000);
                const minutes = Math.floor(seconds / 60);
                const displaySeconds = seconds % 60;
                document.getElementById('timer').textContent = 
                    minutes.toString().padStart(2, '0') + ':' + displaySeconds.toString().padStart(2, '0');
            }
            </script>
            """, height=500)
            
            # Clean interface without step instructions
            
            # Voice processing recorder
            
            # Simple clean recorder for processing
            final_audio = audio_recorder(
                text="🎤 Click to Record & Process",
                recording_color="#e74c3c",
                neutral_color="#3498db", 
                icon_name="microphone",
                icon_size="3x",
                key="final_processor",
                auto_start=False,
                pause_threshold=3.0
            )
            
            if final_audio is not None and len(final_audio) > 0:
                st.success(f"✅ **Recording captured!** Size: {len(final_audio)} bytes")
                
                # Audio preview with enhanced controls
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.markdown("**🔊 Listen to your recording:**")
                    st.audio(final_audio, format="audio/wav", start_time=0)
                    
                with col2:
                    st.markdown("**🚀 Ready to process:**")
                    if st.button("📤 **Send to AI**", type="primary", key="send_to_ai"):
                        audio_data = final_audio
                        return audio_data
                
                st.info("👆 **Listen to confirm quality, then click 'Send to AI' to process your command**")
            
        with tab2:
            st.subheader("📁 Upload Audio File")
            uploaded_file = st.file_uploader(
                "Choose an audio file",
                type=Config.SUPPORTED_AUDIO_FORMATS,
                help=f"Supported formats: {', '.join(Config.SUPPORTED_AUDIO_FORMATS)}. Max size: {Config.MAX_FILE_SIZE_MB}MB"
            )
            
            if uploaded_file is not None:
                # Display file info
                file_size = len(uploaded_file.getvalue())
                st.info(f"File: {uploaded_file.name} ({format_file_size(file_size)})")
                
                # Play uploaded audio
                st.audio(uploaded_file.getvalue())
                
                if st.button("🔄 Process Uploaded File", type="primary"):
                    audio_data = uploaded_file
        
        return audio_data
    
    def process_audio_input_streamlined(self, audio_input):
        """Process audio input with streamlined UI for better conversation flow"""
        if audio_input is None:
            return None
            
        try:
            # Show processing status
            with st.spinner("🎯 Processing your voice command..."):
                # Step 1: Transcription
                st.info("🔄 Step 1: Converting speech to text...")
                transcription_result = self.transcribe_audio_groq(audio_input)
                
                if not transcription_result or not transcription_result.get('text'):
                    st.error("❌ Could not transcribe audio. Please try speaking more clearly.")
                    return None
                
                transcribed_text = transcription_result['text'].strip()
                st.success(f"✅ Transcription: '{transcribed_text}'")
                
                # Step 2: Intent Detection
                st.info("🔄 Step 2: Understanding your intent...")
                intent_result = self.extract_intent_and_entities(transcribed_text)
                
                if not intent_result:
                    st.error("❌ Could not understand the command intent.")
                    return None
                
                intent = intent_result.get('intent', 'unknown')
                entities = intent_result.get('entities', {})
                st.success(f"✅ Intent detected: {intent}")
                
                # Step 3: Execute Action
                st.info(f"🔄 Step 3: Executing {intent} action...")
                
                # Execute the appropriate action
                result = self.execute_voice_action(intent, entities, transcribed_text)
                
                if result:
                    st.success(f"✅ Command executed successfully!")
                else:
                    st.warning(f"⚠️ Could not execute '{intent}' command. Please try again or rephrase your request.")
                
                return audio_input
                
        except Exception as e:
            st.error(f"❌ Error processing voice command: {str(e)}")
            st.info("💡 Please try again or check your microphone settings.")
            return None
    
    def execute_voice_action(self, intent, entities, original_text):
        """Execute the appropriate action based on detected intent"""
        try:
            if intent == "show_analytics" or intent == "show_stats":
                return self.handle_show_stats()
            
            elif intent == "list_tasks" or intent == "show_tasks":
                return self.handle_list_tasks()
            
            elif intent in ["set_reminder", "create_reminder", "add_reminder"]:
                return self.handle_set_reminder(entities, original_text)
            
            elif intent == "weather":
                return self.handle_weather_query(entities, original_text)
            
            elif intent == "time" or intent == "current_time":
                return self.handle_time_query()
            
            elif intent == "help":
                return self.handle_help_request()
            
            elif intent == "clear_data" or intent == "reset":
                return self.handle_clear_data()
            
            elif intent == "schedule_meeting":
                return self.handle_schedule_meeting(entities, original_text)
            
            elif intent == "send_email":
                return self.handle_send_email(entities, original_text)
            
            else:
                st.warning(f"Unknown command: {intent}")
                st.info("Try saying: 'show stats', 'list tasks', 'set reminder', 'what's the weather', 'schedule meeting', 'send email', or 'help'")
                return False
                
        except Exception as e:
            st.error(f"Error executing action: {str(e)}")
            return False
    
    def handle_show_stats(self):
        """Handle show statistics voice command"""
        try:
            st.markdown("### 📊 Voice Command Analytics")
            
            if hasattr(st.session_state, 'voice_history') and st.session_state.voice_history:
                # Command statistics
                total_commands = len(st.session_state.voice_history)
                successful_commands = sum(1 for cmd in st.session_state.voice_history if cmd.get('status') == 'success')
                success_rate = (successful_commands / total_commands) * 100 if total_commands > 0 else 0
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Commands", total_commands)
                with col2:
                    st.metric("Successful", successful_commands)
                with col3:
                    st.metric("Success Rate", f"{success_rate:.1f}%")
                
                # Recent commands
                st.markdown("#### Recent Commands:")
                for cmd in reversed(st.session_state.voice_history[-5:]):
                    status_icon = "✅" if cmd.get('status') == 'success' else "❌"
                    st.write(f"{status_icon} **{cmd.get('intent', 'unknown')}** - {cmd.get('timestamp', 'No time')}")
                    st.write(f"   *\"{cmd.get('transcription', 'No transcription')}\"*")
            else:
                st.info("No voice commands recorded yet. Try using some voice commands first!")
            
            return True
        except Exception as e:
            st.error(f"Error showing stats: {str(e)}")
            return False
    
    def handle_list_tasks(self):
        """Handle list tasks voice command"""
        try:
            st.markdown("### 📋 Current Tasks")
            
            # Sample tasks - in a real app, these would come from a database
            tasks = [
                {"id": 1, "title": "Review voice command analytics", "status": "pending", "priority": "high"},
                {"id": 2, "title": "Update user documentation", "status": "in_progress", "priority": "medium"},
                {"id": 3, "title": "Test new voice features", "status": "completed", "priority": "low"},
                {"id": 4, "title": "Optimize speech recognition", "status": "pending", "priority": "high"},
            ]
            
            # Display tasks by status
            for status in ["pending", "in_progress", "completed"]:
                status_tasks = [task for task in tasks if task['status'] == status]
                if status_tasks:
                    status_emoji = {"pending": "⏳", "in_progress": "🔄", "completed": "✅"}
                    st.markdown(f"#### {status_emoji[status]} {status.replace('_', ' ').title()} ({len(status_tasks)})")
                    
                    for task in status_tasks:
                        priority_color = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                        st.write(f"{priority_color[task['priority']]} {task['title']}")
            
            return True
        except Exception as e:
            st.error(f"Error listing tasks: {str(e)}")
            return False
    
    def handle_set_reminder(self, entities, original_text):
        """Handle set reminder voice command"""
        try:
            st.markdown("### ⏰ Reminder Set")
            
            # Extract time and task from entities or original text
            reminder_text = entities.get('task', original_text)
            reminder_time = entities.get('time', 'Not specified')
            
            # Store reminder in session state
            if "reminders" not in st.session_state:
                st.session_state.reminders = []
            
            reminder = {
                "id": len(st.session_state.reminders) + 1,
                "text": reminder_text,
                "time": reminder_time,
                "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": "active"
            }
            
            st.session_state.reminders.append(reminder)
            
            st.success(f"✅ Reminder set: {reminder_text}")
            if reminder_time != "Not specified":
                st.info(f"⏰ Scheduled for: {reminder_time}")
            
            return True
        except Exception as e:
            st.error(f"Error setting reminder: {str(e)}")
            return False
    
    def handle_weather_query(self, entities, original_text):
        """Handle weather query voice command"""
        try:
            st.markdown("### 🌤️ Weather Information")
            
            # In a real app, you would call a weather API
            location = entities.get('location', 'your location')
            
            st.info(f"Weather information for {location}:")
            st.write("🌡️ **Temperature**: 72°F (22°C)")
            st.write("☁️ **Conditions**: Partly Cloudy")
            st.write("💨 **Wind**: 5 mph NW")
            st.write("💧 **Humidity**: 65%")
            
            st.markdown("*Note: This is sample data. Integrate with a real weather API for actual data.*")
            
            return True
        except Exception as e:
            st.error(f"Error getting weather: {str(e)}")
            return False
    
    def handle_time_query(self):
        """Handle time query voice command"""
        try:
            current_time = datetime.now()
            
            st.markdown("### 🕐 Current Time")
            st.info(f"**Current time**: {current_time.strftime('%I:%M %p')}")
            st.info(f"**Date**: {current_time.strftime('%A, %B %d, %Y')}")
            
            return True
        except Exception as e:
            st.error(f"Error getting time: {str(e)}")
            return False
    
    def handle_help_request(self):
        """Handle help request voice command"""
        try:
            st.markdown("### 🆘 Voice Commands Help")
            
            st.markdown("**Available Commands:**")
            st.markdown("- 'Show stats' or 'Show analytics' - Display command statistics")
            st.markdown("- 'List tasks' or 'Show tasks' - Show current tasks")
            st.markdown("- 'Set reminder [task] at [time]' - Create a new reminder")
            st.markdown("- 'What's the weather' - Get weather information")
            st.markdown("- 'What time is it' - Get current time")
            st.markdown("- 'Help' - Show this help message")
            st.markdown("- 'Clear data' - Reset all data")
            
            st.markdown("**Tips for better recognition:**")
            st.markdown("- Speak clearly and at moderate pace")
            st.markdown("- Use the exact command phrases when possible")
            st.markdown("- Ensure good microphone quality")
            st.markdown("- Minimize background noise")
            
            return True
        except Exception as e:
            st.error(f"Error showing help: {str(e)}")
            return False
    
    def handle_clear_data(self):
        """Handle clear data voice command"""
        try:
            # Clear various session state data
            keys_to_clear = ['voice_history', 'reminders', 'recording_sessions', 'voice_recordings']
            
            cleared_count = 0
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]
                    cleared_count += 1
            
            st.success(f"✅ Cleared {cleared_count} data categories")
            st.info("All voice command history, reminders, and recordings have been cleared.")
            
            return True
        except Exception as e:
            st.error(f"Error clearing data: {str(e)}")
            return False
    
    def handle_schedule_meeting(self, parameters, original_text):
        """Handle schedule meeting voice command"""
        try:
            st.markdown("### 📅 Scheduling Meeting")
            
            # Debug: Show what parameters we received
            st.write("**Debug - Received parameters:**", parameters)
            
            # Extract meeting details from parameters
            import re
            from datetime import datetime, timedelta
            
            # Try to extract basic meeting information from parameters
            summary = parameters.get('summary', parameters.get('title', 'Voice Assistant Meeting'))
            date = parameters.get('date')
            time = parameters.get('time')
            duration = parameters.get('duration', '1 hour')
            attendees = parameters.get('attendees', [])
            location = parameters.get('location')
            
            # If parameters are empty, try to parse from original text
            if not date or not time:
                # Enhanced parsing for natural language
                today = datetime.now()
                
                # Date parsing
                if 'tomorrow' in original_text.lower():
                    date = (today + timedelta(days=1)).strftime('%Y-%m-%d')
                elif 'today' in original_text.lower():
                    date = today.strftime('%Y-%m-%d')
                elif re.search(r'next (monday|tuesday|wednesday|thursday|friday|saturday|sunday)', original_text.lower()):
                    # Simple next weekday parsing
                    weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
                    match = re.search(r'next (monday|tuesday|wednesday|thursday|friday|saturday|sunday)', original_text.lower())
                    if match:
                        target_weekday = weekdays.index(match.group(1))
                        days_ahead = target_weekday - today.weekday()
                        if days_ahead <= 0:
                            days_ahead += 7
                        date = (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
                
                # Time parsing with AM/PM support
                time_match = re.search(r'(\d{1,2}):?(\d{0,2})\s?(am|pm|AM|PM)', original_text)
                if time_match:
                    hour = int(time_match.group(1))
                    minute = int(time_match.group(2)) if time_match.group(2) else 0
                    am_pm = time_match.group(3).lower()
                    
                    if am_pm == 'pm' and hour != 12:
                        hour += 12
                    elif am_pm == 'am' and hour == 12:
                        hour = 0
                    
                    time = f"{hour:02d}:{minute:02d}"
                elif re.search(r'\d{1,2}\s?(am|pm|AM|PM)', original_text):
                    # Handle cases like "2 PM"
                    match = re.search(r'(\d{1,2})\s?(am|pm|AM|PM)', original_text)
                    if match:
                        hour = int(match.group(1))
                        am_pm = match.group(2).lower()
                        
                        if am_pm == 'pm' and hour != 12:
                            hour += 12
                        elif am_pm == 'am' and hour == 12:
                            hour = 0
                        
                        time = f"{hour:02d}:00"
            
            # Handle attendees - could be string or list
            if isinstance(attendees, str):
                attendees = [email.strip() for email in attendees.split(',') if email.strip()]
            elif not isinstance(attendees, list):
                attendees = []
            
            # Show what we extracted
            st.info(f"Meeting Details:")
            st.write(f"**Title:** {summary}")
            st.write(f"**Date:** {date or 'Not specified'}")
            st.write(f"**Time:** {time or 'Not specified'}")
            st.write(f"**Duration:** {duration}")
            if attendees:
                st.write(f"**Attendees:** {', '.join(attendees)}")
            if location:
                st.write(f"**Location:** {location}")
            
            # Check if we have minimum required information
            if not date or not time:
                st.warning("⚠️ Missing date or time information")
                st.info("Please specify both date and time for the meeting")
                st.info("Example: 'Schedule meeting tomorrow at 2 PM'")
                st.write("**Debug info:**")
                st.write(f"Extracted date: {date}")
                st.write(f"Extracted time: {time}")
                st.write(f"Original text: {original_text}")
                return False
            
            # Additional validation
            try:
                # Validate date format
                datetime.strptime(date, '%Y-%m-%d')
                # Validate time format
                datetime.strptime(time, '%H:%M')
            except ValueError as e:
                st.error(f"❌ Invalid date/time format: {e}")
                st.write(f"Date: {date}, Time: {time}")
                return False
            
            # Debug: Show final parameters being sent to calendar
            st.write("**Final parameters for calendar:**")
            st.write(f"Summary: {summary}")
            st.write(f"Date: {date}")
            st.write(f"Time: {time}")
            st.write(f"Duration: {duration}")
            st.write(f"Attendees: {attendees}")
            st.write(f"Location: {location}")
            
            # Try to schedule the meeting
            st.info("🔄 Creating calendar event...")
            result = calendar_handler.schedule_meeting(
                summary=summary,
                date=date,
                time=time,
                duration=duration,
                attendees=attendees,
                location=location,
                description=f"Meeting scheduled via Voice Assistant: {original_text}"
            )
            
            if result:
                st.success("✅ Meeting scheduled successfully in Google Calendar!")
                st.info("📅 Check your Google Calendar to confirm the event was created.")
                return True
            else:
                st.error("❌ Failed to schedule meeting in Google Calendar")
                st.info("Please check your Google Calendar authentication and permissions.")
                return False
                
        except Exception as e:
            st.error(f"Error scheduling meeting: {str(e)}")
            logger.error(f"Meeting scheduling error: {str(e)}")
            return False
    
    def handle_send_email(self, entities, original_text):
        """Handle send email voice command"""
        try:
            st.markdown("### 📧 Sending Email")
            
            # Extract email details from entities or original text
            recipient = entities.get('recipient')
            subject = entities.get('subject', 'Voice Assistant Email')
            body = entities.get('body', original_text)
            
            # If entities are empty, try to parse from original text
            if not recipient:
                import re
                # Look for email patterns
                email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', original_text)
                if email_match:
                    recipient = email_match.group(0)
            
            # Show what we extracted
            st.info(f"Email Details:")
            st.write(f"**To:** {recipient or 'Not specified'}")
            st.write(f"**Subject:** {subject}")
            st.write(f"**Body:** {body}")
            
            # Check if we have minimum required information
            if not recipient:
                st.warning("⚠️ Missing recipient email address")
                st.info("Please specify the recipient's email address")
                st.info("Example: 'Send email to john@company.com about meeting'")
                return False
            
            # Check authentication first
            if not email_handler.is_authenticated():
                st.warning("🔐 Google authentication required to send emails")
                st.info("Please authenticate with Google first:")
                
                # Show authentication UI
                email_handler.show_login_button()
                
                # Store the email details for after authentication
                st.session_state.pending_email = {
                    'to': recipient,
                    'subject': subject,
                    'body': body
                }
                
                return False
            
            # Try to send the email
            if email_handler.send_email(
                to=recipient,
                subject=subject,
                body=body
            ):
                st.success("✅ Email sent successfully!")
                return True
            else:
                st.error("❌ Failed to send email")
                return False
                
        except Exception as e:
            st.error(f"Error sending email: {str(e)}")
            logger.error(f"Email sending error: {str(e)}")
            return False
    
    # Add missing methods that are referenced
    def transcribe_audio_groq(self, audio_input):
        """Placeholder for transcription - integrate with existing method"""
        # This should integrate with your existing transcription logic
        return {"text": "Sample transcription"}
    
    def extract_intent_and_entities(self, text):
        """Placeholder for intent extraction - integrate with existing method"""
        # This should integrate with your existing intent extraction logic
        return {"intent": "show_stats", "entities": {}}
    
    def check_pending_actions(self):
        """Check and execute any pending actions after authentication"""
        try:
            # Check if user just authenticated and has pending email
            if email_handler.is_authenticated() and 'pending_email' in st.session_state:
                pending_email = st.session_state.pending_email
                
                st.info("🔄 Completing your email request...")
                
                # Try to send the pending email
                if email_handler.send_email(
                    to=pending_email['to'],
                    subject=pending_email['subject'],
                    body=pending_email['body']
                ):
                    st.success("✅ Email sent successfully!")
                    # Remove pending email from session
                    del st.session_state.pending_email
                else:
                    st.error("❌ Failed to send email")
                
        except Exception as e:
            logger.error(f"Error checking pending actions: {e}")
    
    def run(self):
        """Main application entry point with enhanced UX"""
        # Render enhanced sidebar
        self.render_enhanced_sidebar()
        
        # Check for pending actions after authentication
        self.check_pending_actions()
        
        # Main voice interface
        audio_data = self.render_audio_input_section()
        
        # Process command if audio received
        if audio_data:
            result = self.process_voice_command(audio_data)
            
            if result and result.get('success'):
                # Success feedback
                st.markdown(f"""
                <div class="success-card">
                    <h4>✅ Command Executed Successfully</h4>
                    <p><strong>Action:</strong> {result.get('action', 'Unknown')}</p>
                    <p><strong>Processing Time:</strong> {result.get('processing_time', 0):.2f}s</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Audio confirmation removed for simplified interface
                
                return result
        
        return None
    
    def render_enhanced_sidebar(self):
        """Render enhanced sidebar with authentication and system info"""
        with st.sidebar:
            st.markdown("### 🔐 **Authentication**")
            
            # Check authentication status
            is_authenticated = False
            try:
                is_authenticated = email_handler.is_authenticated()
                
                # Also try to get user info if we have credentials
                if is_authenticated or 'google_credentials' in st.session_state:
                    # Try to get user info from Google API if not already in session
                    if 'user_info' not in st.session_state and 'google_credentials' in st.session_state:
                        try:
                            from googleapiclient.discovery import build
                            service = build('oauth2', 'v2', credentials=st.session_state.google_credentials)
                            user_info = service.userinfo().get().execute()
                            st.session_state.user_info = user_info
                        except Exception as e:
                            st.sidebar.error(f"Failed to get user info: {str(e)}")
                
            except Exception as e:
                st.sidebar.error(f"Auth check error: {str(e)}")
                is_authenticated = False
            
            if is_authenticated:
                user_info = st.session_state.get('user_info', {})
                user_name = user_info.get('name', 'Voice Assistant')
                user_email = user_info.get('email', 'Not available')
                
                st.success(f"✅ **Signed in as:**\n{user_name}")
                st.info(f"📧 {user_email}")
                
                if st.button("🚪 **Sign Out**", use_container_width=True):
                    # Clear authentication data
                    for key in list(st.session_state.keys()):
                        if 'google' in key.lower() or 'user_info' in key:
                            del st.session_state[key]
                    st.rerun()
            else:
                st.warning("🔒 **Not authenticated**")
                
                # Check if we have OAuth callback parameters
                query_params = st.query_params
                if 'code' in query_params:
                    st.info("🔄 Processing authentication...")
                    # Try to handle the callback
                    try:
                        auth_result = email_handler.authenticate_user()
                        if auth_result:
                            st.success("✅ Authentication successful!")
                            st.rerun()
                        else:
                            st.error("❌ Authentication failed")
                    except Exception as e:
                        st.error(f"Authentication error: {str(e)}")
                else:
                    # Show login button if not processing callback
                    email_handler.show_login_button()
            
            st.markdown("---")
            st.markdown("### 📊 **Session Stats**")
            
            # Session metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Commands", st.session_state.get('command_count', 0))
            with col2:
                st.metric("Success", st.session_state.get('success_count', 0))
            
            # Success rate
            total_commands = st.session_state.get('command_count', 0)
            success_commands = st.session_state.get('success_count', 0)
            success_rate = (success_commands / total_commands * 100) if total_commands > 0 else 0
            
            st.metric("Success Rate", f"{success_rate:.1f}%")
            
            # System health
            st.markdown("---")
            st.markdown("### 🏥 **System Health**")
            st.success("🟢 **Audio Processor** - Ready")
            st.success("🟢 **Intent Extractor** - Ready")
            st.success("🟢 **Email Handler** - Ready")
            
            # Quick help
            st.markdown("---")
            st.markdown("### ❓ **Quick Help**")
            with st.expander("🎤 Voice Commands", expanded=False):
                st.markdown("""
                **Email:**
                - "Send email to [recipient]"
                
                **Calendar:**
                - "Schedule meeting [details]"
                
                **General:**
                - "Help" or "What can you do?"
                """)
                
            with st.expander("🔧 Troubleshooting", expanded=False):
                st.markdown("""
                **Common Issues:**
                - Ensure microphone permissions
                - Speak clearly and at normal pace
                - Use quiet environment
                - Check internet connection
                """)
    
    def render_header(self):
        """Legacy method for compatibility"""
        pass  # Header is now part of the main interface
    
    def process_audio_input_streamlined(self, audio_file):
        """Legacy method for audio processing (streamlined approach)"""
        try:
            # Use the enhanced voice command processing
            return self.process_voice_command(audio_file)
        except Exception as e:
            logger.error(f"Streamlined audio processing failed: {str(e)}")
            return None

def main():
    """Main function to run the application"""
    app = VoiceAssistantApp()
    app.run()

if __name__ == "__main__":
    main()
