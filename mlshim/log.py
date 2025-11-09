"""Module for setting up logging."""
import logging
import sys

LOG_LEVEL_MAP: dict[int, str] = {0: "INFO", 1: "DEBUG"}

LOG_LEVELS: dict[str, int] = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}

LOG_FORMATS: dict[str, str] = {
    "DEBUG": "%(levelname)s %(name)s: %(message)s",
    "INFO": "%(levelname)s: %(message)s",
}


def configure_logger(
    stream_level: str | int = "DEBUG", debug_file: str | None = None
) -> logging.Logger:
    """Configure logging for mlshim.

    Set up logging to stdout with given level. If ``debug_file`` is given set
    up logging to file with DEBUG level.

    Parameters
    ----------
    stream_level : str or int, optional
        Logging level for stream handler. If int, maps via LOG_LEVEL_MAP.
        Default is "DEBUG".
    debug_file : str, optional
        Path to debug log file. If provided, file handler is added with
        DEBUG level. Default is None.

    Returns
    -------
    logging.Logger
        Configured logger instance for 'mlshim'.
    """
    if isinstance(stream_level, int):
        stream_level = LOG_LEVEL_MAP[stream_level]
    # Set up 'mlshim' logger
    logger = logging.getLogger("mlshim")
    logger.setLevel(logging.DEBUG)

    # Remove all attached handlers, in case there was
    # a logger with using the name 'mlshim'
    del logger.handlers[:]

    # Create a file handler if a log file is provided
    if debug_file is not None:
        debug_formatter = logging.Formatter(LOG_FORMATS["DEBUG"])
        file_handler = logging.FileHandler(debug_file)
        file_handler.setLevel(LOG_LEVELS["DEBUG"])
        file_handler.setFormatter(debug_formatter)
        logger.addHandler(file_handler)

    # Get settings based on the given stream_level
    log_formatter = logging.Formatter(LOG_FORMATS[stream_level])
    log_level = LOG_LEVELS[stream_level]

    # Create a stream handler
    stream_handler = logging.StreamHandler(stream=sys.stdout)
    stream_handler.setLevel(log_level)
    stream_handler.setFormatter(log_formatter)
    logger.addHandler(stream_handler)

    return logger
