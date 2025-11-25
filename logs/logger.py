"""
Logging module for the web scraper.

Provides a Logger class that handles both console and file logging with
different log levels for each output destination.

Features:
    - Console logging at INFO level and above
    - File logging at DEBUG level and above
    - Timestamped log entries
    - Prevents duplicate handlers

Example:
    logger = Logger(name="scraper", log_file="./logs/scraper.log")
    logger.info("Starting scrape")
    logger.error("Connection failed")
"""

import logging


class Logger:
    """
    Dual-output logger for console and file logging.

    Logs INFO and above to console, DEBUG and above to file.

    Attributes:
        logger: Python logging.Logger instance
    """

    def __init__(self, name="scraper", log_file="./logs/scraper.log"):
        """
        Initialize logger with console and file handlers.

        Args:
            name (str): Logger name (default: "scraper")
            log_file (str): Path to log file (default: "./logs/scraper.log")
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)

        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        # Add handlers (avoid duplicates)
        if not self.logger.handlers:
            self.logger.addHandler(console_handler)
            self.logger.addHandler(file_handler)

    def info(self, message):
        """Log an informational message."""
        self.logger.info(message)

    def warning(self, message):
        """Log a warning message."""
        self.logger.warning(message)

    def error(self, message):
        """Log an error message."""
        self.logger.error(message)

    def debug(self, message):
        """Log a debug message (file only)."""
        self.logger.debug(message)
