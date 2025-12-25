"""
FormReady - Image Compressor Service
https://formready.in

Compress images to meet target file size using binary search on quality.
"""

import io
from PIL import Image

from backend.config import settings
from backend.utils.helpers import strip_metadata, convert_rgba_to_rgb


def compress_image(image: Image.Image, target_kb: float, output_format: str = 'JPEG') -> tuple:
    """
    Compress image to meet target file size using binary search on quality parameter.
    
    Args:
        image: PIL Image object
        target_kb: Target file size in KB
        output_format: Output format (JPEG, PNG, WEBP)
    
    Returns:
        Tuple of (compressed_bytes, actual_kb, quality_used, warning_message)
    """
    # Strip metadata first for true size reduction
    clean_image = strip_metadata(image)
    
    # Convert to RGB if saving as JPEG
    if output_format.upper() == 'JPEG':
        clean_image = convert_rgba_to_rgb(clean_image)
    
    target_bytes = target_kb * 1024
    warning_message = ""
    
    # Binary search for optimal quality
    min_quality = settings.MIN_QUALITY
    max_quality = settings.MAX_QUALITY
    best_bytes = None
    best_quality = max_quality
    
    # Try maximum quality first
    buffer = io.BytesIO()
    clean_image.save(buffer, format=output_format, quality=max_quality, optimize=True)
    max_size = len(buffer.getvalue())
    
    # If even max quality is under target, use it
    if max_size <= target_bytes:
        return buffer.getvalue(), max_size / 1024, max_quality, ""
    
    # Binary search for the right quality
    iterations = 0
    
    while min_quality <= max_quality and iterations < settings.COMPRESSION_ITERATIONS:
        current_quality = (min_quality + max_quality) // 2
        
        buffer = io.BytesIO()
        clean_image.save(buffer, format=output_format, quality=current_quality, optimize=True)
        current_bytes = buffer.getvalue()
        current_size = len(current_bytes)
        
        # If we're within tolerance of target, accept it
        if abs(current_size - target_bytes) / target_bytes < settings.COMPRESSION_TOLERANCE:
            return current_bytes, current_size / 1024, current_quality, ""
        
        if current_size > target_bytes:
            max_quality = current_quality - 1
        else:
            min_quality = current_quality + 1
            best_bytes = current_bytes
            best_quality = current_quality
        
        iterations += 1
    
    # If we couldn't meet the target, return the best attempt
    if best_bytes is None:
        # Even minimum quality is too large
        buffer = io.BytesIO()
        clean_image.save(buffer, format=output_format, quality=settings.MIN_QUALITY, optimize=True)
        best_bytes = buffer.getvalue()
        best_quality = settings.MIN_QUALITY
        warning_message = f"Target size ({target_kb:.0f}KB) is too low. Compressed to minimum possible size."
    
    actual_kb = len(best_bytes) / 1024
    
    return best_bytes, actual_kb, best_quality, warning_message
