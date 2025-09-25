import os
import logging
import time
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing/replacing invalid characters
    
    Args:
        filename: Original filename
        
    Returns:
        str: Sanitized filename
    """
    import re
    # Remove invalid characters for Windows filenames
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Limit length
    if len(filename) > 100:
        filename = filename[:100]
    return filename

def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        str: Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def validate_email_address(email: str) -> bool:
    """
    Basic email address validation
    
    Args:
        email: Email address to validate
        
    Returns:
        bool: True if email appears valid, False otherwise
    """
    import re
    if not email or not isinstance(email, str):
        return False
    
    # Basic email regex pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))

def clean_text_for_speech(text: str) -> str:
    """
    Clean text for better text-to-speech pronunciation
    
    Args:
        text: Original text
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Replace common abbreviations for better pronunciation
    replacements = {
        'email': 'e-mail',
        'API': 'A P I',
        'URL': 'U R L',
        'AI': 'A I',
        'UI': 'U I',
        '@': ' at ',
        '&': ' and ',
        '%': ' percent',
        '#': ' number ',
        '$': ' dollars',
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    return text

def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to specified length with ellipsis
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        str: Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length].rsplit(' ', 1)[0] + '...'

def safe_get_nested(dictionary: Dict, keys: list, default=None):
    """
    Safely get nested dictionary value
    
    Args:
        dictionary: Dictionary to search
        keys: List of keys for nested access
        default: Default value if key not found
        
    Returns:
        Any: Value if found, default otherwise
    """
    try:
        result = dictionary
        for key in keys:
            result = result[key]
        return result
    except (KeyError, TypeError):
        return default

def retry_with_backoff(func, max_retries: int = 3, base_delay: float = 1.0):
    """
    Retry function with exponential backoff
    
    Args:
        func: Function to retry
        max_retries: Maximum number of retries
        base_delay: Base delay in seconds
        
    Returns:
        Any: Function result if successful
        
    Raises:
        Exception: Last exception if all retries failed
    """
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            return func()
        except Exception as e:
            last_exception = e
            if attempt < max_retries:
                delay = base_delay * (2 ** attempt)
                logger.warning(f"Attempt {attempt + 1} failed, retrying in {delay}s: {e}")
                time.sleep(delay)
            else:
                logger.error(f"All {max_retries + 1} attempts failed")
    
    raise last_exception

def create_session_id() -> str:
    """
    Create a unique session ID
    
    Returns:
        str: Unique session ID
    """
    import uuid
    return str(uuid.uuid4())

def log_user_action(action: str, details: Dict[str, Any] = None):
    """
    Log user action for analytics/debugging
    
    Args:
        action: Action name
        details: Additional action details
    """
    try:
        log_data = {
            'timestamp': time.time(),
            'action': action,
            'details': details or {}
        }
        
        logger.info(f"User action: {action}")
        if details:
            logger.debug(f"Action details: {details}")
            
    except Exception as e:
        logger.error(f"Failed to log user action: {e}")

def parse_time_duration(duration_str: str) -> int:
    """
    Parse various duration formats into seconds
    
    Args:
        duration_str: Duration string (e.g., "1h30m", "90 minutes", "1.5 hours")
        
    Returns:
        int: Duration in seconds
    """
    if not duration_str:
        return 3600  # Default 1 hour
    
    import re
    duration_str = duration_str.lower().strip()
    total_seconds = 0
    
    # Find hours
    hour_match = re.search(r'(\d+(?:\.\d+)?)\s*h(?:our)?s?', duration_str)
    if hour_match:
        total_seconds += float(hour_match.group(1)) * 3600
    
    # Find minutes
    minute_match = re.search(r'(\d+(?:\.\d+)?)\s*m(?:in)?(?:ute)?s?', duration_str)
    if minute_match:
        total_seconds += float(minute_match.group(1)) * 60
    
    # Find seconds
    second_match = re.search(r'(\d+(?:\.\d+)?)\s*s(?:ec)?(?:ond)?s?', duration_str)
    if second_match:
        total_seconds += float(second_match.group(1))
    
    # If no matches, try to parse as plain number (assume minutes)
    if total_seconds == 0:
        try:
            total_seconds = float(duration_str) * 60
        except ValueError:
            total_seconds = 3600  # Default 1 hour
    
    return int(total_seconds)

def format_datetime_for_display(dt) -> str:
    """
    Format datetime for user-friendly display
    
    Args:
        dt: datetime object
        
    Returns:
        str: Formatted datetime string
    """
    try:
        from datetime import datetime
        if isinstance(dt, str):
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        
        return dt.strftime("%Y-%m-%d at %I:%M %p")
    except Exception:
        return str(dt)

def get_file_extension(filename: str) -> str:
    """
    Get file extension from filename
    
    Args:
        filename: Filename
        
    Returns:
        str: File extension (lowercase, without dot)
    """
    if not filename or '.' not in filename:
        return ''
    
    return filename.split('.')[-1].lower()

def ensure_directory_exists(directory_path: str):
    """
    Ensure directory exists, create if necessary
    
    Args:
        directory_path: Path to directory
    """
    try:
        if not os.path.exists(directory_path):
            os.makedirs(directory_path, exist_ok=True)
            logger.info(f"Created directory: {directory_path}")
    except Exception as e:
        logger.error(f"Failed to create directory {directory_path}: {e}")

def cleanup_temp_files(temp_dir: str, max_age_hours: int = 24):
    """
    Clean up old temporary files
    
    Args:
        temp_dir: Temporary directory path
        max_age_hours: Maximum age of files to keep (in hours)
    """
    try:
        if not os.path.exists(temp_dir):
            return
        
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        for filename in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, filename)
            if os.path.isfile(file_path):
                file_age = current_time - os.path.getmtime(file_path)
                if file_age > max_age_seconds:
                    try:
                        os.unlink(file_path)
                        logger.debug(f"Cleaned up old temp file: {filename}")
                    except OSError as e:
                        logger.warning(f"Failed to delete temp file {filename}: {e}")
                        
    except Exception as e:
        logger.error(f"Temp file cleanup failed: {e}")

class ProgressTracker:
    """Simple progress tracking utility"""
    
    def __init__(self, total_steps: int, description: str = "Processing"):
        self.total_steps = total_steps
        self.current_step = 0
        self.description = description
        self.start_time = time.time()
    
    def update(self, step: int = None, message: str = None):
        """Update progress"""
        if step is not None:
            self.current_step = step
        else:
            self.current_step += 1
        
        progress = min(self.current_step / self.total_steps, 1.0)
        elapsed_time = time.time() - self.start_time
        
        if message:
            logger.info(f"{self.description}: {message} ({progress:.1%})")
        else:
            logger.info(f"{self.description}: Step {self.current_step}/{self.total_steps} ({progress:.1%})")
    
    def complete(self, message: str = "Completed"):
        """Mark as complete"""
        elapsed_time = time.time() - self.start_time
        logger.info(f"{self.description}: {message} (took {elapsed_time:.1f}s)")