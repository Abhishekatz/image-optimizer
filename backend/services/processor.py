"""
FormReady - Image Processor Service
https://formready.in

Main orchestrator that coordinates all image processing operations.
"""

import io
from PIL import Image

from .compressor import compress_image
from .resizer import resize_image
from .expander import expand_image
from backend.utils.helpers import strip_metadata, convert_rgba_to_rgb


def process_image(image: Image.Image, mode: str, config: dict) -> tuple:
    """
    Main orchestrator that processes image based on selected mode.
    
    Args:
        image: PIL Image object
        mode: Processing mode ('resize', 'compress', 'expand', 'both')
        config: Dictionary with processing parameters
    
    Returns:
        Tuple of (processed_bytes, metadata_dict, warning_message)
    """
    processed_image = image.copy()
    warnings = []
    metadata = {
        'width': image.width,
        'height': image.height,
        'quality': None,
        'method': None,
        'format': config.get('format', 'JPEG'),
        'actual_kb': 0
    }
    
    # Step 1: Resize if requested
    if mode in ['resize', 'both']:
        width = config.get('width', image.width)
        height = config.get('height', image.height)
        maintain_aspect = config.get('maintain_aspect', True)
        
        processed_image = resize_image(processed_image, width, height, maintain_aspect)
        metadata['width'] = processed_image.width
        metadata['height'] = processed_image.height
    
    # Step 2: Compress if requested
    if mode in ['compress', 'both']:
        target_kb = config.get('target_kb', 100)
        output_format = config.get('format', 'JPEG')
        
        compressed_bytes, actual_kb, quality, warning = compress_image(
            processed_image, target_kb, output_format
        )
        
        if warning:
            warnings.append(warning)
        
        metadata['actual_kb'] = actual_kb
        metadata['quality'] = quality
        metadata['format'] = output_format
        
        return compressed_bytes, metadata, " ".join(warnings)
    
    # Step 3: Expand if requested
    if mode == 'expand':
        target_kb = config.get('expand_target_kb', 200)
        output_format = config.get('format', 'PNG')
        
        expanded_bytes, actual_kb, method, warning = expand_image(
            processed_image, target_kb, output_format
        )
        
        if warning:
            warnings.append(warning)
        
        # Get dimensions from expanded image
        expanded_img = Image.open(io.BytesIO(expanded_bytes))
        metadata['width'] = expanded_img.width
        metadata['height'] = expanded_img.height
        metadata['actual_kb'] = actual_kb
        metadata['method'] = method
        metadata['format'] = output_format
        
        return expanded_bytes, metadata, " ".join(warnings)
    
    # If only resize (no compression or expansion)
    if mode == 'resize':
        output_format = config.get('format', 'PNG')
        buffer = io.BytesIO()
        
        # Strip metadata and convert format if needed
        clean_image = strip_metadata(processed_image)
        if output_format.upper() == 'JPEG':
            clean_image = convert_rgba_to_rgb(clean_image)
        
        clean_image.save(buffer, format=output_format, quality=95, optimize=True)
        result_bytes = buffer.getvalue()
        
        metadata['actual_kb'] = len(result_bytes) / 1024
        metadata['format'] = output_format
        
        return result_bytes, metadata, ""
    
    return None, metadata, "Invalid mode"
