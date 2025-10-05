# Configuration module for loading environment variables and settings
import os
from typing import List

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get configuration settings from environment variables
PORT = int(os.getenv("PORT", "8000"))
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
ALLOWED_ORIGINS: List[str] = [FRONTEND_ORIGIN]

# API settings
API_PREFIX = "/api"
API_VERSION = "v1"
API_TITLE = "Microgrid Trade Simulator API"
API_DESCRIPTION = "API for simulating energy trades between microgrids"
