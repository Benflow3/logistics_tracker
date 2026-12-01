import logging
import os 
import sys

def setup_logging()->logging.Logger:
    logger = logging.getLogger("flashroute")
    logger.setLevel(logger.info)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%y-%m-%f %H:%M:%S"
    )

    if not logger.handlers:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        return logger


logger = setup_logging()