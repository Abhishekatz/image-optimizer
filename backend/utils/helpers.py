"""
FormReady - Helper Functions
https://formready.in

Shared utility functions for image processing.
"""

from PIL import Image


def get_image_size_kb(image_bytes: bytes) -> float:
    """
    Calculate the size of image bytes in KB.
    
    Args:
        image_bytes: Bytes of the image
        
    Returns:
        Size in kilobytes (float)
    """
    return len(image_bytes) / 1024


def strip_metadata(image: Image.Image) -> Image.Image:
    """
    Remove EXIF metadata from image for privacy and size reduction.
    Creates a clean image container without GPS, camera info, timestamps, etc.
    
    Args:
        image: PIL Image object
        
    Returns:
        Clean PIL Image object without metadata
    """
    # Create a new clean image with the same mode and size
    clean_image = Image.new(image.mode, image.size)
    clean_image.putdata(list(image.getdata()))
    return clean_image


def convert_rgba_to_rgb(image: Image.Image, background_color: tuple = (255, 255, 255)) -> Image.Image:
    """
    Convert RGBA image to RGB (for JPEG compatibility).
    Handles transparency by compositing on a solid background.
    
    Args:
        image: PIL Image object
        background_color: Tuple of RGB values for background (default: white)
        
    Returns:
        RGB PIL Image object
    """
    if image.mode == 'RGBA':
        # Create white background
        background = Image.new('RGB', image.size, background_color)
        # Paste image using alpha channel as mask
        background.paste(image, mask=image.split()[3])
        return background
    elif image.mode != 'RGB':
        # Convert other modes (like P, L) to RGB
        return image.convert('RGB')
    return image


def calculate_size_change(original_kb: float, new_kb: float) -> tuple:
    """
    Calculate percentage size change.
    
    Args:
        original_kb: Original file size in KB
        new_kb: New file size in KB
        
    Returns:
        Tuple of (percentage_change, is_reduction)
    """
    if original_kb <= 0:
        return 0, False
    
    change = ((new_kb - original_kb) / original_kb) * 100
    return abs(change), change < 0
