"""
Centralized logging configuration for Healthcare Virtual Assistant.

This module sets up structured logging for debugging, monitoring, and audit trails.
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


class HealthcareLogger:
    """Centralized logger for the healthcare application."""
    
    _loggers = {}
    _initialized = False
    
    @classmethod
    def setup_logging(cls, log_dir: str = "logs", log_level: str = "INFO"):
        """
        Initialize logging configuration.
        
        Args:
            log_dir: Directory to store log files
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        if cls._initialized:
            return
        
        # Create logs directory
        log_path = Path(log_dir)
        log_path.mkdir(exist_ok=True, parents=True)
        
        # Set up log file paths
        timestamp = datetime.now().strftime("%Y%m%d")
        app_log = log_path / f"healthcare_app_{timestamp}.log"
        error_log = log_path / f"healthcare_errors_{timestamp}.log"
        audit_log = log_path / f"healthcare_audit_{timestamp}.log"
        
        # Configure root logger
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler for all logs
        file_handler = logging.FileHandler(app_log, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s')
        )
        
        # File handler for errors only
        error_handler = logging.FileHandler(error_log, encoding='utf-8')
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s')
        )
        
        # Add handlers to root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(file_handler)
        root_logger.addHandler(error_handler)
        
        cls._initialized = True
        
        # Log initialization
        logger = cls.get_logger("HealthcareLogger")
        logger.info(f"Logging initialized - Log directory: {log_path.absolute()}")
    
    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Get or create a logger with the specified name.
        
        Args:
            name: Logger name (typically module name)
            
        Returns:
            Logger instance
        """
        if name not in cls._loggers:
            cls._loggers[name] = logging.getLogger(name)
        
        return cls._loggers[name]
    
    @classmethod
    def get_audit_logger(cls) -> logging.Logger:
        """
        Get the audit logger for tracking user actions and medical interactions.
        
        Returns:
            Audit logger instance
        """
        if 'audit' not in cls._loggers:
            audit_logger = logging.getLogger('audit')
            
            # Create separate audit log file
            log_path = Path("logs")
            log_path.mkdir(exist_ok=True, parents=True)
            timestamp = datetime.now().strftime("%Y%m%d")
            audit_log = log_path / f"healthcare_audit_{timestamp}.log"
            
            audit_handler = logging.FileHandler(audit_log, encoding='utf-8')
            audit_handler.setLevel(logging.INFO)
            audit_handler.setFormatter(
                logging.Formatter('%(asctime)s - AUDIT - %(message)s')
            )
            
            audit_logger.addHandler(audit_handler)
            audit_logger.setLevel(logging.INFO)
            
            cls._loggers['audit'] = audit_logger
        
        return cls._loggers['audit']


def log_user_action(action: str, user_id: Optional[str] = None, details: Optional[dict] = None):
    """
    Log user action for audit trail.
    
    Args:
        action: Description of the action
        user_id: User identifier (if available)
        details: Additional details as dictionary
    """
    audit_logger = HealthcareLogger.get_audit_logger()
    
    log_message = f"Action: {action}"
    if user_id:
        log_message += f" | User: {user_id}"
    if details:
        log_message += f" | Details: {details}"
    
    audit_logger.info(log_message)


def log_ai_interaction(feature: str, input_length: int, output_length: int, 
                       user_id: Optional[str] = None, success: bool = True):
    """
    Log AI model interaction for monitoring and debugging.
    
    Args:
        feature: Feature name (e.g., "symptom_checker", "lab_results")
        input_length: Length of input text
        output_length: Length of output text
        user_id: User identifier (if available)
        success: Whether the interaction was successful
    """
    audit_logger = HealthcareLogger.get_audit_logger()
    
    log_message = (
        f"AI_Interaction: {feature} | "
        f"Input_Length: {input_length} | "
        f"Output_Length: {output_length} | "
        f"Success: {success}"
    )
    
    if user_id:
        log_message += f" | User: {user_id}"
    
    audit_logger.info(log_message)


def log_error_with_context(logger: logging.Logger, error: Exception, context: dict):
    """
    Log error with additional context information.
    
    Args:
        logger: Logger instance to use
        error: Exception that occurred
        context: Context dictionary with relevant information
    """
    error_msg = f"Error: {type(error).__name__}: {str(error)}"
    if context:
        error_msg += f" | Context: {context}"
    
    logger.error(error_msg, exc_info=True)


def log_security_event(event_type: str, details: dict, severity: str = "WARNING"):
    """
    Log security-related event.
    
    Args:
        event_type: Type of security event
        details: Event details
        severity: Severity level (WARNING, ERROR, CRITICAL)
    """
    audit_logger = HealthcareLogger.get_audit_logger()
    
    log_message = f"SECURITY_EVENT: {event_type} | {details}"
    
    if severity == "CRITICAL":
        audit_logger.critical(log_message)
    elif severity == "ERROR":
        audit_logger.error(log_message)
    else:
        audit_logger.warning(log_message)


# Initialize logging when module is imported
HealthcareLogger.setup_logging()
