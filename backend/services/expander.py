"""
FormReady - Image Expander Service
https://formready.in

Increase image file size to meet minimum size requirements.
"""

import io
from PIL import Image

from backend.config import settings
from backend.utils.helpers import strip_metadata, convert_rgba_to_rgb


def expand_image(image: Image.Image, target_kb: float, output_format: str = 'PNG') -> tuple:
    """
    Increase image file size to meet minimum size requirements.
    Uses multiple techniques: max quality, upscaling, and uncompressed formats.
    
    Args:
        image: PIL Image object
        target_kb: Target MINIMUM file size in KB
        output_format: Output format (PNG recommended for size increase)
    
    Returns:
        Tuple of (expanded_bytes, actual_kb, method_used, warning_message)
    """
    clean_image = strip_metadata(image)
    
    # Convert to RGB if saving as JPEG
    if output_format.upper() == 'JPEG':
        clean_image = convert_rgba_to_rgb(clean_image)
    
    target_bytes = target_kb * 1024
    warning_message = ""
    method_used = ""
    
    # Method 1: Try saving at maximum quality first
    buffer = io.BytesIO()
    if output_format.upper() == 'PNG':
        # PNG: Use no compression for larger file
        clean_image.save(buffer, format='PNG', compress_level=0)
    else:
        clean_image.save(buffer, format=output_format, quality=100)
    
    current_bytes = buffer.getvalue()
    current_size = len(current_bytes)
    
    if current_size >= target_bytes:
        method_used = "Max quality"
        return current_bytes, current_size / 1024, method_used, ""
    
    # Method 2: Upscale the image to increase file size
    scale_factor = 1.1
    
    while current_size < target_bytes and scale_factor <= settings.MAX_UPSCALE_FACTOR:
        new_width = int(clean_image.width * scale_factor)
        new_height = int(clean_image.height * scale_factor)
        
        upscaled = clean_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        buffer = io.BytesIO()
        if output_format.upper() == 'PNG':
            upscaled.save(buffer, format='PNG', compress_level=0)
        else:
            upscaled.save(buffer, format=output_format, quality=100)
        
        current_bytes = buffer.getvalue()
        current_size = len(current_bytes)
        
        if current_size >= target_bytes:
            method_used = f"Upscaled to {new_width}×{new_height}"
            return current_bytes, current_size / 1024, method_used, ""
        
        scale_factor += settings.UPSCALE_INCREMENT
    
    # Method 3: If still not enough, try BMP format (uncompressed)
    buffer = io.BytesIO()
    clean_image.save(buffer, format='BMP')
    bmp_bytes = buffer.getvalue()
    bmp_size = len(bmp_bytes)
    
    if bmp_size >= target_bytes:
        # Convert back to requested format at high quality
        bmp_image = Image.open(io.BytesIO(bmp_bytes))
        buffer = io.BytesIO()
        
        # Upscale slightly to meet target
        scale = (target_bytes / bmp_size) ** 0.5 * 1.2
        if scale > 1:
            new_width = int(bmp_image.width * scale)
            new_height = int(bmp_image.height * scale)
            bmp_image = bmp_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        if output_format.upper() == 'PNG':
            bmp_image.save(buffer, format='PNG', compress_level=0)
        else:
            bmp_image.save(buffer, format=output_format, quality=100)
        
        current_bytes = buffer.getvalue()
        current_size = len(current_bytes)
        
        if current_size >= target_bytes:
            method_used = f"Upscaled to {bmp_image.width}×{bmp_image.height}"
            return current_bytes, current_size / 1024, method_used, ""
    
    # If we still can't reach target, return the largest we could achieve
    warning_message = f"Target size ({target_kb:.0f}KB) is too high. Increased to maximum possible size."
    method_used = "Maximum possible"
    
    return current_bytes, current_size / 1024, method_used, warning_message
