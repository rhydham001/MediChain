"""
Configuration file for MediChain Distributed Hospital Record System.

This module defines all constants and configuration parameters used across
the application, including database file paths and system settings.
"""

import os
from pathlib import Path

# Base directory for the project
BASE_DIR = Path(__file__).parent

# Database directory path
DB_DIR = BASE_DIR / "database"

# Database file paths for distributed nodes
DB_HOSPITAL_A = DB_DIR / "hospital_A.db"
DB_HOSPITAL_B = DB_DIR / "hospital_B.db"
DB_REGISTRY = DB_DIR / "registry.db"

# List of all database files for easy iteration
ALL_DBS = [DB_HOSPITAL_A, DB_HOSPITAL_B, DB_REGISTRY]

# Hospital node mapping
HOSPITAL_NODES = {
    "A": DB_HOSPITAL_A,
    "B": DB_HOSPITAL_B
}

# Application metadata
APP_NAME = "MediChain"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Distributed Hospital Record System CLI"
