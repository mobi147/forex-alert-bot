import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

def setup_logging(level: str = 'INFO'):
    lvl = getattr(logging, level.upper(), logging.INFO)
    logger = logging.getLogger()
    logger.setLevel(lvl)

    fmt = logging.Formatter('%(asctime)s %(levelname)s %(name)s - %(message)s')

    # Console handler
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # Rotating file handler for application logs
    fh = RotatingFileHandler(os.path.join(LOG_DIR, 'app.log'), maxBytes=5_000_000, backupCount=5)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    # Separate handler for alerts history
    ah = RotatingFileHandler(os.path.join(LOG_DIR, 'alerts.log'), maxBytes=5_000_000, backupCount=5)
    ah.setFormatter(fmt)
    logging.getLogger('alerts').addHandler(ah)

    return logger
