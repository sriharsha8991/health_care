"""
Input validation and sanitization utilities for the Healthcare Virtual Assistant.

This module provides validation functions to ensure data integrity and security
across the application, preventing injection attacks and invalid data processing.
"""

import re
from typing import Optional, Tuple
from datetime import datetime, date


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class InputValidator:
    """Utility class for validating and sanitizing user inputs."""
    
    # Regex patterns
    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    PHONE_PATTERN = re.compile(r'^\+?1?\d{9,15}$')  # International phone format
    NAME_PATTERN = re.compile(r'^[a-zA-Z\s\-\'\.]{2,50}$')
    
    # Allowed file extensions
    ALLOWED_IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp'}
    ALLOWED_DOCUMENT_EXTENSIONS = {'.pdf', '.doc', '.docx'}
    
    # Maximum file sizes (in bytes)
    MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
    MAX_DOCUMENT_SIZE = 20 * 1024 * 1024  # 20 MB
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, Optional[str]]:
        """
        Validate email address format.
        
        Args:
            email: Email address to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not email or not isinstance(email, str):
            return False, "Email is required"
        
        email = email.strip().lower()
        
        if len(email) > 254:  # RFC 5321
            return False, "Email address is too long"
        
        if not InputValidator.EMAIL_PATTERN.match(email):
            return False, "Invalid email format"
        
        return True, None
    
    @staticmethod
    def validate_phone(phone: str) -> Tuple[bool, Optional[str]]:
        """
        Validate phone number format.
        
        Args:
            phone: Phone number to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not phone or not isinstance(phone, str):
            return False, "Phone number is required"
        
        # Remove common separators
        phone_cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        
        if not InputValidator.PHONE_PATTERN.match(phone_cleaned):
            return False, "Invalid phone number format (use digits only, 9-15 characters)"
        
        return True, None
    
    @staticmethod
    def validate_name(name: str, field_name: str = "Name") -> Tuple[bool, Optional[str]]:
        """
        Validate person name.
        
        Args:
            name: Name to validate
            field_name: Name of the field for error messages
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not name or not isinstance(name, str):
            return False, f"{field_name} is required"
        
        name = name.strip()
        
        if len(name) < 2:
            return False, f"{field_name} must be at least 2 characters"
        
        if len(name) > 50:
            return False, f"{field_name} must be less than 50 characters"
        
        if not InputValidator.NAME_PATTERN.match(name):
            return False, f"{field_name} contains invalid characters"
        
        return True, None
    
    @staticmethod
    def validate_date(date_str: str, future_only: bool = False) -> Tuple[bool, Optional[str]]:
        """
        Validate date string and check constraints.
        
        Args:
            date_str: Date string in YYYY-MM-DD format
            future_only: If True, only allow future dates
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not date_str:
            return False, "Date is required"
        
        try:
            parsed_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            
            if future_only and parsed_date < date.today():
                return False, "Date must be in the future"
            
            # Reasonable date range (within 100 years)
            if parsed_date.year < datetime.now().year - 100:
                return False, "Date is too far in the past"
            
            if parsed_date.year > datetime.now().year + 10:
                return False, "Date is too far in the future"
            
            return True, None
            
        except ValueError:
            return False, "Invalid date format (use YYYY-MM-DD)"
    
    @staticmethod
    def validate_age(age: int) -> Tuple[bool, Optional[str]]:
        """
        Validate age value.
        
        Args:
            age: Age in years
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if age is None:
            return False, "Age is required"
        
        if not isinstance(age, int):
            return False, "Age must be a number"
        
        if age < 0 or age > 150:
            return False, "Age must be between 0 and 150"
        
        return True, None
    
    @staticmethod
    def sanitize_text_input(text: str, max_length: int = 1000) -> str:
        """
        Sanitize text input by removing potentially dangerous content.
        
        Args:
            text: Text to sanitize
            max_length: Maximum allowed length
            
        Returns:
            Sanitized text
        """
        if not text or not isinstance(text, str):
            return ""
        
        # Remove null bytes
        text = text.replace('\x00', '')
        
        # Trim whitespace
        text = text.strip()
        
        # Limit length
        if len(text) > max_length:
            text = text[:max_length]
        
        # Remove potential SQL injection patterns (basic protection)
        dangerous_patterns = [
            r'(\bDROP\b|\bDELETE\b|\bINSERT\b|\bUPDATE\b).*\bTABLE\b',
            r'--',
            r'/\*.*\*/',
        ]
        
        for pattern in dangerous_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        return text
    
    @staticmethod
    def validate_file_upload(file, allowed_extensions: set, max_size: int) -> Tuple[bool, Optional[str]]:
        """
        Validate uploaded file.
        
        Args:
            file: Uploaded file object (Streamlit UploadedFile)
            allowed_extensions: Set of allowed file extensions (e.g., {'.pdf', '.png'})
            max_size: Maximum file size in bytes
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not file:
            return False, "No file uploaded"
        
        # Check file extension
        file_ext = '.' + file.name.split('.')[-1].lower() if '.' in file.name else ''
        if file_ext not in allowed_extensions:
            return False, f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
        
        # Check file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if file_size > max_size:
            max_mb = max_size / (1024 * 1024)
            return False, f"File too large. Maximum size: {max_mb:.1f} MB"
        
        if file_size == 0:
            return False, "File is empty"
        
        return True, None
    
    @staticmethod
    def validate_time_format(time_str: str) -> Tuple[bool, Optional[str]]:
        """
        Validate time string format (HH:MM).
        
        Args:
            time_str: Time string to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not time_str:
            return False, "Time is required"
        
        try:
            datetime.strptime(time_str, "%H:%M")
            return True, None
        except ValueError:
            return False, "Invalid time format (use HH:MM)"
    
    @staticmethod
    def sanitize_for_ai_prompt(text: str, max_length: int = 5000) -> str:
        """
        Sanitize text before sending to AI models to prevent prompt injection.
        
        Args:
            text: User input text
            max_length: Maximum allowed length
            
        Returns:
            Sanitized text
        """
        if not text or not isinstance(text, str):
            return ""
        
        # Basic sanitization
        text = InputValidator.sanitize_text_input(text, max_length)
        
        # Remove potential prompt injection patterns
        # These patterns attempt to manipulate the AI's system instructions
        suspicious_patterns = [
            r'ignore\s+(previous|above|all)\s+instructions?',
            r'system\s*:',
            r'assistant\s*:',
            r'<\|.*?\|>',  # Special tokens
            r'\[INST\]|\[/INST\]',  # Instruction tokens
        ]
        
        for pattern in suspicious_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        return text


def validate_appointment_form(name: str, email: str, phone: str, date_str: str, 
                              time_str: str) -> Tuple[bool, list[str]]:
    """
    Validate all appointment form fields.
    
    Args:
        name: Patient name
        email: Patient email
        phone: Patient phone
        date_str: Appointment date
        time_str: Appointment time
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    is_valid, error = InputValidator.validate_name(name, "Name")
    if not is_valid:
        errors.append(error)
    
    is_valid, error = InputValidator.validate_email(email)
    if not is_valid:
        errors.append(error)
    
    is_valid, error = InputValidator.validate_phone(phone)
    if not is_valid:
        errors.append(error)
    
    is_valid, error = InputValidator.validate_date(date_str, future_only=True)
    if not is_valid:
        errors.append(error)
    
    is_valid, error = InputValidator.validate_time_format(time_str)
    if not is_valid:
        errors.append(error)
    
    return len(errors) == 0, errors


def validate_lifestyle_form(goals: str, age: int = None) -> Tuple[bool, list[str]]:
    """
    Validate lifestyle coach form fields.
    
    Args:
        goals: User goals
        age: User age (optional)
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    if not goals or len(goals.strip()) < 10:
        errors.append("Goals must be at least 10 characters")
    
    if age is not None:
        is_valid, error = InputValidator.validate_age(age)
        if not is_valid:
            errors.append(error)
    
    return len(errors) == 0, errors
