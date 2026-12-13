"""
Part G - Logging setup.

Every module in the project gets its own logger with logging.getLogger(__name__).
This file decides where those messages go. We send them to two places:
  - the terminal, so we can watch the program while it runs
  - logs/hospital.log, so there is a saved record of every run

Levels used in the project:
  INFO     normal flow (connected, fetched 100 users, exported CSV...)
  WARNING  something odd that the program can work around (patient not found,
           file overwritten, using a saved copy of the API data)
  ERROR    something failed (API unreachable, foreign key rejected a booking)
"""

import logging
from pathlib import Path

# Keep the log file inside the project folder, in a "logs" subfolder
BASE_DIR = Path(__file__).parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "hospital.log"

# One line per message: time | level | which module | the message
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-21s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(level=logging.INFO):
    """Configure logging once, at the start of the program."""
    # Create the logs folder the first time (no error if it already exists)
    LOG_DIR.mkdir(exist_ok=True)

    logging.basicConfig(
        level=level,                      # INFO and above are recorded (INFO, WARNING, ERROR, CRITICAL)
        format=LOG_FORMAT,
        datefmt=DATE_FORMAT,
        handlers=[
            # mode="a" appends, so older runs stay in the file for comparison
            logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8"),
            # StreamHandler shows the same messages in the terminal
            logging.StreamHandler(),
        ],
        force=True,                       # replace any earlier setup, so we never log every line twice
    )

    logging.getLogger(__name__).info("Logging started, messages are saved to %s", LOG_FILE.name)
