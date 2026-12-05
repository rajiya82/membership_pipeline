import os
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

# common project path that can be used in the other project files

INPUT_DIR = Path(os.getenv("INPUT_DIR", BASE_DIR/"inbound"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", BASE_DIR/"outbound"))
ARCHIVE_DIR = Path(os.getenv("ARCHIVE_DIR", BASE_DIR/"archive"))

# Business rule settings

AGE_REF_DATE = datetime(2022,1,1)
MIN_AGE = 18
LEN_MOBILE_NUM = 8
VALID_EMAIL_DOMAINS = (".com", ".net")

# possible prefixes add suffixes. Can be extended based on the requirements
NAME_PREFIXES = {"mr", "mrs", "ms", "miss", "dr", "prof"}
NAME_SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "md", "dds", "phd", "dvm"}

#sanitizer
DANGEROUS_PREFIX = ("=", "+", "-", "@")