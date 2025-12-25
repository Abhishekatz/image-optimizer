"""
FormReady - Image Processing Router
https://formready.in

API endpoints for image processing operations.
"""

import json
from io import BytesIO

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from PIL import Image

from backend.config import settings
from backend.services.processor import process_image


router = APIRouter(prefix="/images", tags=["images"])


def validate_file(file: UploadFile) -> None:
    """Validate uploaded file."""
    # Check content type
    allowed_types = ['image/png', 'image/jpeg', 'image/jpg', 'image/webp']
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
        )


@router.post("/process")
async def process_image_endpoint(
    image: UploadFile = File(..., description="Image file to process"),
    mode: str = Form(..., description="Processing mode: compress, expand, resize, both"),
    config: str = Form(..., description="JSON configuration object")
):
    """
    Process an image based on the specified mode and configuration.
    
    Returns the processed image as a binary stream with metadata in headers.
    """
    # Validate file
    validate_file(image)
    
    # Validate mode
    valid_modes = ['compress', 'expand', 'resize', 'both']
    if mode not in valid_modes:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mode. Must be one of: {', '.join(valid_modes)}"
        )
    
    # Parse config
    try:
        config_dict = json.loads(config)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in config")
    
    # Read and open image
    try:
        contents = await image.read()
        
        # Check file size
        if len(contents) > settings.MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds {settings.MAX_FILE_SIZE_MB}MB limit"
            )
        
        pil_image = Image.open(BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read image: {str(e)}")
    
    # Process image
    try:
        result_bytes, metadata, warning = process_image(pil_image, mode, config_dict)
        
        if result_bytes is None:
            raise HTTPException(status_code=500, detail="Processing failed")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
    
    # Determine content type
    format_to_mime = {
        'JPEG': 'image/jpeg',
        'PNG': 'image/png',
        'WEBP': 'image/webp'
    }
    content_type = format_to_mime.get(metadata['format'], 'image/jpeg')
    
    # Return image with metadata in headers
    headers = {
        'X-Actual-Size-KB': str(metadata['actual_kb']),
        'X-Width': str(metadata['width']),
        'X-Height': str(metadata['height']),
        'X-Format': metadata['format'],
        'X-Quality': str(metadata.get('quality', '')),
        'X-Method': metadata.get('method', ''),
        'X-Warning': warning or '',
        'Access-Control-Expose-Headers': 'X-Actual-Size-KB, X-Width, X-Height, X-Format, X-Quality, X-Method, X-Warning'
    }
    
    return StreamingResponse(
        BytesIO(result_bytes),
        media_type=content_type,
        headers=headers
    )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }
