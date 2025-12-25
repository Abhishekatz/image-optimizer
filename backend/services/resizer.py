"""
FormReady - Image Resizer Service
https://formready.in

Resize images to specified dimensions with aspect ratio support.
"""

from PIL import Image


def resize_image(image: Image.Image, width: int, height: int, maintain_aspect: bool = True) -> Image.Image:
    """
    Resize image to specified dimensions.
    
    Args:
        image: PIL Image object
        width: Target width in pixels
        height: Target height in pixels
        maintain_aspect: If True, maintain aspect ratio (uses width as reference)
    
    Returns:
        Resized PIL Image object
    """
    if maintain_aspect:
        # Calculate height based on aspect ratio
        aspect_ratio = image.height / image.width
        height = int(width * aspect_ratio)
    
    resized = image.resize((width, height), Image.Resampling.LANCZOS)
    return resized


def calculate_dimensions_from_cm(width_cm: float, height_cm: float, dpi: int = 300) -> tuple:
    """
    Convert centimeter dimensions to pixels.
    
    Args:
        width_cm: Width in centimeters
        height_cm: Height in centimeters
        dpi: Resolution in dots per inch
        
    Returns:
        Tuple of (width_px, height_px)
    """
    width_px = int(width_cm * dpi / 2.54)
    height_px = int(height_cm * dpi / 2.54)
    return width_px, height_px


def calculate_dimensions_from_inches(width_in: float, height_in: float, dpi: int = 300) -> tuple:
    """
    Convert inch dimensions to pixels.
    
    Args:
        width_in: Width in inches
        height_in: Height in inches
        dpi: Resolution in dots per inch
        
    Returns:
        Tuple of (width_px, height_px)
    """
    width_px = int(width_in * dpi)
    height_px = int(height_in * dpi)
    return width_px, height_px


def get_aspect_ratio(image: Image.Image) -> float:
    """
    Get the aspect ratio of an image.
    
    Args:
        image: PIL Image object
        
    Returns:
        Aspect ratio (height / width)
    """
    return image.height / image.width
