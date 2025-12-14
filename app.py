"""
Smart Image Resizer & Compressor
A professional tool for resizing and compressing images for online forms and portals.
Built with modular architecture for easy feature extension.
"""

import streamlit as st
from PIL import Image
import io
from pathlib import Path


# ============================================================================
# CONFIGURATION & CONSTANTS
# ============================================================================

MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_FORMATS = ['png', 'jpg', 'jpeg', 'webp']


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_image_size_kb(image_bytes):
    """Calculate the size of image bytes in KB."""
    return len(image_bytes) / 1024


def validate_file_size(uploaded_file):
    """
    Validate that uploaded file is under the maximum size limit.
    Returns (is_valid: bool, error_message: str)
    """
    if uploaded_file is None:
        return True, ""
    
    file_size_mb = uploaded_file.size / (1024 * 1024)
    
    if uploaded_file.size > MAX_FILE_SIZE_BYTES:
        return False, f"⚠️ File size ({file_size_mb:.1f}MB) exceeds {MAX_FILE_SIZE_MB}MB limit. Please use a smaller image to prevent memory issues."
    
    return True, ""


def show_image_info(image, label, file_size_kb=None):
    """Display image metadata in a clean format."""
    info_text = f"**{label}**\n"
    info_text += f"- Dimensions: {image.width} × {image.height}px\n"
    info_text += f"- Format: {image.format or 'N/A'}\n"
    if file_size_kb:
        info_text += f"- Size: {file_size_kb:.1f} KB"
    return info_text


# ============================================================================
# IMAGE PROCESSING FUNCTIONS (Independent Modules)
# ============================================================================

def strip_metadata(image):
    """
    Remove EXIF metadata from image for privacy and size reduction.
    Creates a clean image container without GPS, camera info, timestamps, etc.
    """
    # Create a new clean image with the same mode and size
    clean_image = Image.new(image.mode, image.size)
    clean_image.putdata(list(image.getdata()))
    return clean_image


def convert_rgba_to_rgb(image, background_color=(255, 255, 255)):
    """
    Convert RGBA image to RGB (for JPEG compatibility).
    Handles transparency by compositing on a solid background.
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


def resize_image(image, width, height, maintain_aspect=True):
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


def compress_image(image, target_kb, output_format='JPEG'):
    """
    Compress image to meet target file size using binary search on quality parameter.
    
    Args:
        image: PIL Image object
        target_kb: Target file size in KB
        output_format: Output format (JPEG, PNG, WEBP)
    
    Returns:
        (compressed_bytes, actual_kb, quality_used, warning_message)
    """
    # Strip metadata first for true size reduction
    clean_image = strip_metadata(image)
    
    # Convert to RGB if saving as JPEG
    if output_format.upper() == 'JPEG':
        clean_image = convert_rgba_to_rgb(clean_image)
    
    target_bytes = target_kb * 1024
    warning_message = ""
    
    # Binary search for optimal quality
    min_quality = 1
    max_quality = 95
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
    max_iterations = 15
    
    while min_quality <= max_quality and iterations < max_iterations:
        current_quality = (min_quality + max_quality) // 2
        
        buffer = io.BytesIO()
        clean_image.save(buffer, format=output_format, quality=current_quality, optimize=True)
        current_bytes = buffer.getvalue()
        current_size = len(current_bytes)
        
        # If we're within 5% of target, accept it
        if abs(current_size - target_bytes) / target_bytes < 0.05:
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
        clean_image.save(buffer, format=output_format, quality=1, optimize=True)
        best_bytes = buffer.getvalue()
        best_quality = 1
        warning_message = f"⚠️ Target size ({target_kb:.0f}KB) is too low for this image. Compressed to minimum possible size."
    
    actual_kb = len(best_bytes) / 1024
    
    return best_bytes, actual_kb, best_quality, warning_message


def expand_image(image, target_kb, output_format='PNG'):
    """
    Increase image file size to meet minimum size requirements.
    Uses multiple techniques: max quality, upscaling, and uncompressed formats.
    
    Args:
        image: PIL Image object
        target_kb: Target MINIMUM file size in KB
        output_format: Output format (PNG recommended for size increase)
    
    Returns:
        (expanded_bytes, actual_kb, method_used, warning_message)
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
    # Calculate scale factor needed (approximate)
    scale_factor = 1.1
    max_scale = 4.0  # Don't upscale more than 4x
    
    while current_size < target_bytes and scale_factor <= max_scale:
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
            # Reload the upscaled image for display
            return current_bytes, current_size / 1024, method_used, ""
        
        scale_factor += 0.2
    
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
    warning_message = f"⚠️ Target size ({target_kb:.0f}KB) is too high. Increased to maximum possible size."
    method_used = "Maximum possible"
    
    return current_bytes, current_size / 1024, method_used, warning_message


def process_image(original_image, mode, config):
    """
    Main orchestrator that processes image based on selected mode.
    Stores results in session state for persistence.
    
    Args:
        original_image: PIL Image object
        mode: Processing mode ('resize', 'compress', 'expand', 'both')
        config: Dictionary with processing parameters
    
    Returns:
        (processed_image, metadata_dict, warning_message)
    """
    processed_image = original_image.copy()
    warnings = []
    metadata = {}
    
    # Step 1: Resize if requested
    if mode in ['resize', 'both']:
        width = config.get('width', original_image.width)
        height = config.get('height', original_image.height)
        maintain_aspect = config.get('maintain_aspect', True)
        
        processed_image = resize_image(processed_image, width, height, maintain_aspect)
        metadata['resize'] = {
            'original_size': f"{original_image.width}×{original_image.height}",
            'new_size': f"{processed_image.width}×{processed_image.height}"
        }
    
    # Step 2: Compress if requested
    if mode in ['compress', 'both']:
        target_kb = config.get('target_kb', 100)
        output_format = config.get('format', 'JPEG')
        
        compressed_bytes, actual_kb, quality, warning = compress_image(
            processed_image, target_kb, output_format
        )
        
        if warning:
            warnings.append(warning)
        
        # Load compressed image back as PIL Image for display
        processed_image = Image.open(io.BytesIO(compressed_bytes))
        
        metadata['compress'] = {
            'target_kb': target_kb,
            'actual_kb': actual_kb,
            'quality': quality,
            'format': output_format,
            'compressed_bytes': compressed_bytes  # Store for download
        }
    
    # Step 3: Expand if requested (increase file size)
    if mode == 'expand':
        target_kb = config.get('expand_target_kb', 200)
        output_format = config.get('format', 'PNG')
        
        expanded_bytes, actual_kb, method, warning = expand_image(
            processed_image, target_kb, output_format
        )
        
        if warning:
            warnings.append(warning)
        
        # Load expanded image back as PIL Image for display
        processed_image = Image.open(io.BytesIO(expanded_bytes))
        
        metadata['expand'] = {
            'target_kb': target_kb,
            'actual_kb': actual_kb,
            'method': method,
            'format': output_format,
            'compressed_bytes': expanded_bytes  # Store for download
        }
    
    # If only resize (no compression or expansion), convert to bytes
    if mode == 'resize':
        output_format = config.get('format', 'PNG')
        buffer = io.BytesIO()
        
        # Strip metadata and convert format if needed
        clean_image = strip_metadata(processed_image)
        if output_format.upper() == 'JPEG':
            clean_image = convert_rgba_to_rgb(clean_image)
        
        clean_image.save(buffer, format=output_format, quality=95, optimize=True)
        metadata['resize']['compressed_bytes'] = buffer.getvalue()
        metadata['resize']['format'] = output_format
    
    warning_message = " ".join(warnings) if warnings else ""
    
    return processed_image, metadata, warning_message


# ============================================================================
# UI COMPONENTS (Modular & Reusable)
# ============================================================================

def render_header():
    """Render application header with FormReady branding."""
    # Logo/Title with emoji - compact styling
    st.markdown("""
        <div style='text-align: center; padding: 0;'>
            <h1 style='margin: 0; font-size: 2rem;'>📋 FormReady</h1>
            <p style='color: #64748b; margin: 0.25rem 0 0.5rem 0; font-size: 1rem;'>
                Get your images form-ready in seconds
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Quick instructions (collapsible)
    with st.expander("ℹ️ **How to use**", expanded=False):
        st.markdown("""
        **3 Simple Steps:**
        1. 📤 Upload image (max 10MB)
        2. ⚙️ Choose mode in sidebar
        3. ✨ Process & download
        
        **Available Modes:**
        | Mode | Use Case |
        |------|----------|
        | 📦 Compress | Reduce size for upload limits |
        | 📈 Expand | Meet minimum size requirements |
        | 📐 Resize | Change dimensions |
        """)


def render_sidebar_config():
    """
    Render sidebar configuration panel.
    Returns configuration dictionary.
    """
    st.sidebar.markdown("### ⚙️ Settings")
    
    # Mode selection
    mode = st.sidebar.selectbox(
        "Processing Mode",
        options=['compress', 'expand', 'resize', 'both'],
        format_func=lambda x: {
            'compress': '📦 Compress (Reduce Size)',
            'expand': '📈 Expand (Increase Size)',
            'resize': '📐 Resize (px/cm/in)',
            'both': '🔄 Resize + Compress'
        }[x],
        index=0
    )
    
    config = {'mode': mode}
    
    # Resize configuration
    if mode in ['resize', 'both']:
        st.sidebar.subheader("📐 Resize Settings")
        
        # Unit selector
        size_unit = st.sidebar.radio(
            "Unit",
            options=['Pixels', 'Centimeters', 'Inches'],
            horizontal=True,
            help="Choose measurement unit for dimensions"
        )
        
        # DPI input for cm/inch conversion
        if size_unit in ['Centimeters', 'Inches']:
            dpi = st.sidebar.number_input(
                "DPI (Resolution)",
                min_value=72,
                max_value=600,
                value=300,
                step=1,
                help="Print resolution: 72=web, 150=draft, 300=print quality"
            )
            st.sidebar.caption("💡 Common: 72 (web), 150 (draft), 300 (print)")
        else:
            dpi = 300  # Default for pixel mode
        
        maintain_aspect = st.sidebar.checkbox("Maintain Aspect Ratio", value=True)
        config['maintain_aspect'] = maintain_aspect
        
        col1, col2 = st.sidebar.columns(2)
        
        if size_unit == 'Pixels':
            # Pixel mode - original behavior
            with col1:
                width = st.number_input("Width (px)", min_value=1, max_value=10000, value=800, step=50)
            with col2:
                if maintain_aspect:
                    if 'original_image' in st.session_state:
                        original = st.session_state['original_image']
                        aspect_ratio = original.height / original.width
                        height = int(width * aspect_ratio)
                        st.number_input("Height (px)", value=height, disabled=True)
                    else:
                        height = 600
                        st.number_input("Height (px)", value=height, disabled=True, help="Upload image first")
                else:
                    height = st.number_input("Height (px)", min_value=1, max_value=10000, value=600, step=50)
            
            config['width'] = int(width)
            config['height'] = int(height) if not maintain_aspect else None
            
        elif size_unit == 'Centimeters':
            # CM mode - convert to pixels using DPI
            with col1:
                width_cm = st.number_input("Width (cm)", min_value=0.1, max_value=100.0, value=3.5, step=0.1, format="%.1f")
            with col2:
                if maintain_aspect:
                    if 'original_image' in st.session_state:
                        original = st.session_state['original_image']
                        aspect_ratio = original.height / original.width
                        height_cm = round(width_cm * aspect_ratio, 1)
                        st.number_input("Height (cm)", value=height_cm, disabled=True, format="%.1f")
                    else:
                        height_cm = 4.5
                        st.number_input("Height (cm)", value=height_cm, disabled=True, help="Upload image first")
                else:
                    height_cm = st.number_input("Height (cm)", min_value=0.1, max_value=100.0, value=4.5, step=0.1, format="%.1f")
            
            # Convert cm to pixels: pixels = cm * dpi / 2.54
            width_px = int(width_cm * dpi / 2.54)
            height_px = int(height_cm * dpi / 2.54) if not maintain_aspect else None
            
            config['width'] = width_px
            config['height'] = height_px
            
            # Show pixel equivalent
            st.sidebar.caption(f"📏 = {width_px} × {int(height_cm * dpi / 2.54) if maintain_aspect else height_px} pixels")
            
        else:  # Inches
            with col1:
                width_in = st.number_input("Width (in)", min_value=0.1, max_value=50.0, value=2.0, step=0.1, format="%.1f")
            with col2:
                if maintain_aspect:
                    if 'original_image' in st.session_state:
                        original = st.session_state['original_image']
                        aspect_ratio = original.height / original.width
                        height_in = round(width_in * aspect_ratio, 1)
                        st.number_input("Height (in)", value=height_in, disabled=True, format="%.1f")
                    else:
                        height_in = 2.5
                        st.number_input("Height (in)", value=height_in, disabled=True, help="Upload image first")
                else:
                    height_in = st.number_input("Height (in)", min_value=0.1, max_value=50.0, value=2.5, step=0.1, format="%.1f")
            
            # Convert inches to pixels: pixels = inches * dpi
            width_px = int(width_in * dpi)
            height_px = int(height_in * dpi) if not maintain_aspect else None
            
            config['width'] = width_px
            config['height'] = height_px
            
            # Show pixel equivalent
            st.sidebar.caption(f"📏 = {width_px} × {int(height_in * dpi) if maintain_aspect else height_px} pixels")
    
    # Compression configuration
    if mode in ['compress', 'both']:
        st.sidebar.subheader("📦 Compression Settings")
        
        target_kb = st.sidebar.slider(
            "Target File Size (KB)",
            min_value=10,
            max_value=5000,
            value=100,
            step=10,
            help="Target MAXIMUM file size. App will reduce quality to meet this size."
        )
        config['target_kb'] = target_kb
    
    # Expand configuration
    if mode == 'expand':
        st.sidebar.subheader("📈 Expand Settings")
        st.sidebar.info("💡 Some forms require a **minimum** file size. This increases your image size.")
        
        # Unit selection
        size_unit = st.sidebar.radio("Size Unit", options=['KB', 'MB'], horizontal=True)
        
        if size_unit == 'KB':
            expand_target = st.sidebar.slider(
                "Minimum File Size (KB)",
                min_value=50,
                max_value=5000,
                value=200,
                step=50,
                help="Target MINIMUM file size. App will upscale to reach this size."
            )
            config['expand_target_kb'] = expand_target
        else:
            expand_target_mb = st.sidebar.slider(
                "Minimum File Size (MB)",
                min_value=0.5,
                max_value=10.0,
                value=1.0,
                step=0.5,
                help="Target MINIMUM file size. App will upscale to reach this size."
            )
            config['expand_target_kb'] = expand_target_mb * 1024  # Convert to KB
    
    # Output format
    st.sidebar.subheader("💾 Output Format")
    
    # Recommend PNG for expand mode (better for increasing size)
    default_format_index = 1 if mode == 'expand' else 0  # PNG for expand, JPEG for others
    
    output_format = st.sidebar.selectbox(
        "Format",
        options=['JPEG', 'PNG', 'WEBP'],
        index=default_format_index,
        help="JPEG: Best for photos | PNG: Best for expanding size | WEBP: Modern format"
    )
    config['format'] = output_format
    
    return config


def render_upload_section():
    """
    Render file upload section with size validation.
    Returns uploaded file or None.
    Clears processed results when a new image is uploaded for independent sessions.
    """
    # Create centered container
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 📤 Upload Image")
        
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=ALLOWED_FORMATS,
            help=f"Maximum file size: {MAX_FILE_SIZE_MB}MB"
        )
        
        if uploaded_file is not None:
            # Validate file size
            is_valid, error_msg = validate_file_size(uploaded_file)
            
            if not is_valid:
                st.error(error_msg)
                st.info("💡 **Tip:** Try compressing your image first using a tool like TinyPNG, or use a lower resolution photo.")
                return None
            
            # Check if this is a NEW image (different from previous)
            current_file_key = f"{uploaded_file.name}_{uploaded_file.size}"
            previous_file_key = st.session_state.get('current_file_key', None)
            
            if current_file_key != previous_file_key:
                # NEW IMAGE: Clear old processed results for independent session
                if 'processed_image' in st.session_state:
                    del st.session_state['processed_image']
                if 'metadata' in st.session_state:
                    del st.session_state['metadata']
                
                # Store the new file key
                st.session_state['current_file_key'] = current_file_key
            
            # File is valid, load and store in session state
            image = Image.open(uploaded_file)
            st.session_state['original_image'] = image
            st.session_state['uploaded_file_name'] = uploaded_file.name
            st.session_state['original_size_kb'] = uploaded_file.size / 1024
            
            st.success(f"✅ Loaded: {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")
            
            return uploaded_file
        else:
            st.info("👆 Please upload an image to get started")
            # Clear ALL session state if file removed
            keys_to_clear = ['original_image', 'processed_image', 'metadata', 
                           'uploaded_file_name', 'original_size_kb', 'current_file_key']
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]
            return None


def render_comparison_view():
    """Render Before vs After comparison view."""
    if 'original_image' not in st.session_state or 'processed_image' not in st.session_state:
        return
    
    st.markdown("### 🔍 Before vs After")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Original")
        st.image(st.session_state['original_image'], use_container_width=True)
        st.info(show_image_info(
            st.session_state['original_image'],
            "Original",
            st.session_state.get('original_size_kb')
        ))
    
    with col2:
        st.markdown("#### Optimized")
        st.image(st.session_state['processed_image'], use_container_width=True)
        
        # Show processed image info
        metadata = st.session_state.get('metadata', {})
        processed_img = st.session_state['processed_image']
        
        info_text = f"**Optimized**\n"
        info_text += f"- Dimensions: {processed_img.width} × {processed_img.height}px\n"
        
        if 'compress' in metadata:
            info_text += f"- Size: {metadata['compress']['actual_kb']:.1f} KB\n"
            info_text += f"- Quality: {metadata['compress']['quality']}%\n"
            info_text += f"- Format: {metadata['compress']['format']}"
            
            # Calculate size reduction
            original_kb = st.session_state.get('original_size_kb', 0)
            new_kb = metadata['compress']['actual_kb']
            reduction = ((original_kb - new_kb) / original_kb * 100) if original_kb > 0 else 0
            
            if reduction > 0:
                st.success(f"📉 Size reduced by {reduction:.1f}%")
        elif 'expand' in metadata:
            info_text += f"- Size: {metadata['expand']['actual_kb']:.1f} KB\n"
            info_text += f"- Method: {metadata['expand']['method']}\n"
            info_text += f"- Format: {metadata['expand']['format']}"
            
            # Calculate size increase
            original_kb = st.session_state.get('original_size_kb', 0)
            new_kb = metadata['expand']['actual_kb']
            increase = ((new_kb - original_kb) / original_kb * 100) if original_kb > 0 else 0
            
            if increase > 0:
                st.success(f"📈 Size increased by {increase:.1f}%")
        elif 'resize' in metadata and 'compressed_bytes' in metadata['resize']:
            actual_kb = len(metadata['resize']['compressed_bytes']) / 1024
            info_text += f"- Size: {actual_kb:.1f} KB\n"
            info_text += f"- Format: {metadata['resize']['format']}"
        
        st.info(info_text)


def render_download_section():
    """Render download button for processed image."""
    if 'processed_image' not in st.session_state or 'metadata' not in st.session_state:
        return
    
    metadata = st.session_state['metadata']
    original_filename = st.session_state.get('uploaded_file_name', 'image.jpg')
    
    # Get bytes and format from metadata based on operation type
    file_bytes = None
    file_format = None
    suffix = "_optimized"
    
    if 'compress' in metadata:
        file_bytes = metadata['compress']['compressed_bytes']
        file_format = metadata['compress']['format']
        suffix = "_compressed"
    elif 'expand' in metadata:
        file_bytes = metadata['expand']['compressed_bytes']
        file_format = metadata['expand']['format']
        suffix = "_expanded"
    elif 'resize' in metadata and 'compressed_bytes' in metadata['resize']:
        file_bytes = metadata['resize']['compressed_bytes']
        file_format = metadata['resize']['format']
        suffix = "_resized"
    
    if file_bytes is None:
        return
    
    # Generate output filename
    original_path = Path(original_filename)
    output_filename = f"{original_path.stem}{suffix}.{file_format.lower()}"
    
    # Determine MIME type
    mime_types = {
        'JPEG': 'image/jpeg',
        'PNG': 'image/png',
        'WEBP': 'image/webp'
    }
    mime_type = mime_types.get(file_format, 'image/jpeg')
    
    # Center the download button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.download_button(
            label=f"⬇️ Download {output_filename}",
            data=file_bytes,
            file_name=output_filename,
            mime=mime_type,
            use_container_width=True
        )


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application entry point."""
    
    # Page configuration - FormReady branding
    st.set_page_config(
        page_title="FormReady - Image Optimizer",
        page_icon="📋",
        layout="centered",
        initial_sidebar_state="auto"  # Auto-collapse on mobile
    )
    
    # Streamlined CSS for fast loading - essential styles only
    st.markdown("""
        <style>
        /* Core - Max width container */
        .stApp { max-width: 1200px; margin: 0 auto; }
        
        /* Buttons - Large touch targets */
        .stButton>button, .stDownloadButton>button {
            width: 100%;
            min-height: 52px;
            font-size: 1.05rem;
            font-weight: 600;
            border-radius: 10px;
            border: none;
            transition: all 0.15s;
        }
        .stButton>button { background-color: #6366f1; color: white; }
        .stButton>button:hover { background-color: #4f46e5; }
        .stDownloadButton>button { background-color: #10b981; }
        .stDownloadButton>button:hover { background-color: #059669; }
        
        /* File uploader */
        .stFileUploader>div>div {
            padding: 1.5rem !important;
            border-radius: 10px !important;
            border: 2px dashed #cbd5e1 !important;
        }
        
        /* Images - Rounded */
        .stImage { border-radius: 10px; overflow: hidden; }
        .stImage img { max-height: 350px; object-fit: contain; }
        
        /* Mobile responsive */
        @media (max-width: 768px) {
            [data-testid="column"] { width: 100% !important; flex: 1 1 100% !important; }
            .main .block-container { padding: 1rem !important; padding-top: 0.5rem !important; }
            .stImage img { max-height: 250px; }
        }
        
        /* Reduce top padding for header */
        .main .block-container { padding-top: 1rem !important; }
        header[data-testid="stHeader"] { display: none; }
        
        /* Hide Streamlit footer */
        footer { visibility: hidden; }
        </style>
    """, unsafe_allow_html=True)
    
    # Render header
    render_header()
    
    # Render sidebar configuration
    config = render_sidebar_config()
    
    # Render upload section
    uploaded_file = render_upload_section()
    
    # Process button (only show if image is uploaded)
    if 'original_image' in st.session_state:
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            process_button = st.button("✨ Process Image", use_container_width=True)
        
        if process_button:
            with st.spinner("🔄 Processing your image..."):
                # Process the image
                processed_img, metadata, warning = process_image(
                    st.session_state['original_image'],
                    config['mode'],
                    config
                )
                
                # Store in session state for persistence
                st.session_state['processed_image'] = processed_img
                st.session_state['metadata'] = metadata
                
                # Show warnings if any
                if warning:
                    st.warning(warning)
                else:
                    st.success("✅ Image processed successfully!")
        
        # Show comparison view if processed
        if 'processed_image' in st.session_state:
            st.markdown("---")
            render_comparison_view()
            
            st.markdown("---")
            render_download_section()
    
    # Production Footer - compact
    st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
    
    # Footer with professional styling
    current_year = "2024"
    st.markdown(f"""
        <div style='
            text-align: center; 
            padding: 0.75rem 1rem;
            background: linear-gradient(to bottom, transparent, #f8fafc);
            border-radius: 8px;
        '>
            <div style='margin-bottom: 0.5rem;'>
                <span style='font-size: 1.1rem; font-weight: 600; color: #1e293b;'>📋 FormReady</span>
            </div>
            <div style='color: #64748b; font-size: 0.8rem; margin-bottom: 0.5rem;'>
                🔒 Privacy-first
                <span style='color: #cbd5e1;'>•</span>
                ⚡ Fast
                <span style='color: #cbd5e1;'>•</span>
                🌐 Offline
            </div>
            <div style='color: #94a3b8; font-size: 0.7rem;'>
                © {current_year} FormReady • v1.0.0
            </div>
        </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
