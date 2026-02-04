"""
Configuration and constants for the MVP
"""

# Server Configuration
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 8000
DEBUG = True

# Image Configuration
MAX_IMAGE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/bmp", "image/webp"}
UPLOAD_FOLDER = "uploads"

# CLIP Model Configuration
CLIP_MODEL_NAME = "openai/clip-vit-base-patch32"
DEVICE = "cuda"  # Will auto-switch to "cpu" if CUDA not available

# Search Configuration
MAX_RESULTS = 30
MIN_RESULTS = 5
ALIBABA_SEARCH_URL = "https://www.alibaba.com/"
BROWSER_HEADLESS = False  # Set to True for production

# Ranking Configuration
MIN_RELEVANCE_SCORE = 0.3
RELEVANCE_THRESHOLD = 0.5

# Playwright Configuration
PLAYWRIGHT_TIMEOUT = 30000  # 30 seconds
SCROLL_ITERATIONS = 5
WAIT_BETWEEN_SCROLLS = 1000  # 1 second
