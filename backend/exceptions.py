class ScrapingException(Exception):
    """Base exception for scraping errors."""
    pass

class ScrapingTimeoutException(ScrapingException):
    """Exception raised when a timeout occurs during scraping."""
    pass

class EmptyDataException(ScrapingException):
    """Exception raised when the table contains no data for the selected parameters."""
    pass

class SelectorNotFoundException(ScrapingException):
    """Exception raised when a required DOM selector is not found (DOM changed)."""
    pass
