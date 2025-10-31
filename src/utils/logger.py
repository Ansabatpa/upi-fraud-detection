import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
import json

class CustomFormatter(logging.Formatter):
    """Custom formatter with colors for console output"""
    
    grey = "\x1b[38;21m"
    blue = "\x1b[38;5;39m"
    yellow = "\x1b[38;5;226m"
    red = "\x1b[38;5;196m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"
    
    FORMATS = {
        logging.DEBUG: grey + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + reset,
        logging.INFO: blue + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + reset,
        logging.WARNING: yellow + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + reset,
        logging.ERROR: red + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + reset,
        logging.CRITICAL: bold_red + "%(asctime)s - %(name)s - %(levelname)s - %(message)s" + reset
    }
    
    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt, datefmt='%Y-%m-%d %H:%M:%S')
        return formatter.format(record)

class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging"""
    
    def format(self, record):
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        if hasattr(record, 'transaction_id'):
            log_data['transaction_id'] = record.transaction_id
        
        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id
            
        return json.dumps(log_data)

def setup_logger(name, log_level=logging.INFO):
    """Setup logger with file and console handlers"""
    
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Console handler with color
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(CustomFormatter())
    
    # File handler with rotation (10 MB per file, keep 5 files)
    file_handler = RotatingFileHandler(
        'logs/fraud_detection.log',
        maxBytes=10*1024*1024,  # 10 MB
        backupCount=5
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    
    # JSON file handler for structured logs
    json_handler = RotatingFileHandler(
        'logs/fraud_detection.json',
        maxBytes=10*1024*1024,
        backupCount=5
    )
    json_handler.setLevel(log_level)
    json_handler.setFormatter(JSONFormatter())
    
    # Daily rotating handler for audit logs
    audit_handler = TimedRotatingFileHandler(
        'logs/audit.log',
        when='midnight',
        interval=1,
        backupCount=30
    )
    audit_handler.setLevel(logging.INFO)
    audit_handler.setFormatter(logging.Formatter(
        '%(asctime)s - AUDIT - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    
    # Add handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(json_handler)
    
    return logger

# Convenience functions
def log_transaction(logger, transaction_id, user_id, amount, is_fraud, probability):
    """Log transaction details"""
    extra = {
        'transaction_id': transaction_id,
        'user_id': user_id
    }
    
    if is_fraud:
        logger.warning(
            f"FRAUD DETECTED - TXN: {transaction_id}, Amount: ₹{amount:.2f}, "
            f"Probability: {probability:.2%}",
            extra=extra
        )
    else:
        logger.info(
            f"Legitimate transaction - TXN: {transaction_id}, Amount: ₹{amount:.2f}",
            extra=extra
        )

def log_model_performance(logger, accuracy, precision, recall, f1_score):
    """Log model performance metrics"""
    logger.info(
        f"Model Performance - Accuracy: {accuracy:.4f}, Precision: {precision:.4f}, "
        f"Recall: {recall:.4f}, F1: {f1_score:.4f}"
    )

def log_error(logger, error_message, exception=None):
    """Log error with exception details"""
    if exception:
        logger.error(f"{error_message}: {str(exception)}", exc_info=True)
    else:
        logger.error(error_message)

# Example usage
if __name__ == "__main__":
    logger = setup_logger('fraud_detection_test')
    
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")
    
    log_transaction(logger, 'TXN123456', 1001, 75000, True, 0.87)
    log_model_performance(logger, 0.987, 0.962, 0.974, 0.968)
