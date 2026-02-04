"""
Image utility functions
Handles image validation, saving, and basic preprocessing
"""
import os
from pathlib import Path
from datetime import datetime
import uuid
import logging
from PIL import Image
import io

logger = logging.getLogger(__name__)

UPLOAD_DIR = Path("uploads")
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "bmp", "webp"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "image/bmp",
    "image/webp"
}


def validate_image(content_type: str) -> bool:
    """
    Validate image file type
    
    Args:
        content_type: MIME type from uploaded file
    
    Returns:
        True if valid image, False otherwise
    """
    return content_type.lower() in ALLOWED_MIME_TYPES


def create_upload_directory():
    """Create uploads directory if it doesn't exist"""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def save_uploaded_image(file) -> Path:
    """
    Save uploaded image to disk
    
    Args:
        file: UploadFile object from FastAPI
    
    Returns:
        Path to saved image
    """
    create_upload_directory()
    
    # Read file content
    content = await file.read()
    
    # Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise ValueError(f"File size exceeds maximum of {MAX_FILE_SIZE / 1024 / 1024}MB")
    
    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    file_ext = Path(file.filename).suffix.lower()
    filename = f"{timestamp}_{unique_id}{file_ext}"
    
    filepath = UPLOAD_DIR / filename
    
    # Save file
    with open(filepath, "wb") as f:
        f.write(content)
    
    logger.info(f"Saved image: {filepath}")
    
    return filepath


def load_image(image_path: str) -> Image.Image:
    """
    Load image from file path
    
    Args:
        image_path: Path to image file
    
    Returns:
        PIL Image object
    """
    image = Image.open(image_path).convert("RGB")
    return image


def resize_image(image: Image.Image, max_size: int = 1024) -> Image.Image:
    """
    Resize image to max size while preserving aspect ratio
    
    Args:
        image: PIL Image object
        max_size: Maximum width or height
    
    Returns:
        Resized PIL Image object
    """
    image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return image


def get_image_dimensions(image_path: str) -> tuple:
    """
    Get image dimensions
    
    Args:
        image_path: Path to image file
    
    Returns:
        Tuple of (width, height)
    """
    image = Image.open(image_path)
    return image.size
