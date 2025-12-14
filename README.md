# 🎨 ImageOptimizer

A professional **Smart Image Resizer & Compressor** built with Streamlit for students and professionals to easily prepare images for online forms, portals, and websites.

## ✨ Features

- **📐 Pixel-Perfect Resizing**: Resize images by exact dimensions with optional aspect ratio preservation
- **📦 Smart Compression**: Target specific file sizes (KB) using binary search optimization
- **🔒 Privacy-First**: Automatically strips EXIF metadata (GPS, camera info, timestamps)
- **💾 Multi-Format Support**: Export to JPEG, PNG, or WebP
- **🚀 Production-Ready**: Memory-optimized for Streamlit Cloud Free Tier
- **🎯 Clean UI**: Modern, minimalist interface inspired by Stripe and Apple design

## 🛡️ Production Safeguards

1. **Memory Management**: 10MB upload limit prevents OOM crashes
2. **Metadata Stripping**: Removes hidden EXIF data for privacy and true size reduction
3. **Session State Persistence**: Processed images survive Streamlit re-runs

## 🚀 Quick Start

### Fastest Way to Test

**Windows:**
```bash
# Double-click or run:
quick_start.bat
```

**Linux/Mac:**
```bash
chmod +x quick_start.sh
./quick_start.sh
```

This will:
1. Activate your virtual environment
2. Install dependencies
3. Generate test images
4. Launch the app

### Manual Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Generate test images (optional)
python generate_test_images.py

# Run the app
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### Streamlit Cloud Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete step-by-step guide.

## 📖 Usage

1. **Upload**: Select an image (max 10MB)
2. **Configure**: Choose processing mode in the sidebar
   - **Compress**: Set target file size (KB)
   - **Resize**: Set dimensions (width/height)
   - **Both**: Resize then compress
3. **Process**: Click "Process Image" button
4. **Compare**: View before/after comparison
5. **Download**: Save your optimized image

## 🧪 Testing

### Generate Test Images

```bash
python generate_test_images.py
```

This creates 7 test images in `test_images/` folder:

| Image | Purpose | Specifications |
|-------|---------|---------------|
| 1_small_400x300.jpg | Resize testing | 400×300, ~15KB |
| 2_medium_1920x1080.jpg | Compression testing | 1920×1080, ~200KB |
| 3_transparent_png.png | Format conversion | 800×600, transparent |
| 4_large_3000x2000.jpg | Large image test | 3000×2000, ~800KB |
| 5_with_metadata.png | Metadata stripping | 1024×768, has EXIF |
| 6_square_1000x1000.jpg | Aspect ratio test | 1000×1000 |
| 7_highres_2560x1440.jpg | Both modes | 2560×1440, ~600KB |

### Test Scenarios

1. **Memory Guard**: Try uploading a >10MB file → should reject
2. **Resize**: Use #1, resize to 800×600 → verify dimensions
3. **Compress**: Use #2, target 100KB → verify size ≤100KB
4. **Transparency**: Use #3, output as JPEG → white background
5. **Metadata**: Use #5, compress → check EXIF removed
6. **Both modes**: Use #7, resize + compress → both work

## 🏗️ Architecture (Easy to Extend!)

The codebase is modular to allow easy feature additions without modifying existing code:

### Adding New Features

**Example: Adding a "Sharpen" filter**

```python
# 1. Add new processing function (independent module)
def sharpen_image(image, amount=1.0):
    """Apply sharpening filter to image."""
    from PIL import ImageFilter
    return image.filter(ImageFilter.SHARPEN)

# 2. Update sidebar config
def render_sidebar_config():
    # ... existing code ...
    if mode in ['filter', 'both']:
        st.sidebar.subheader("✨ Filters")
        apply_sharpen = st.sidebar.checkbox("Apply Sharpening")
        config['apply_sharpen'] = apply_sharpen
    return config

# 3. Update process_image orchestrator
def process_image(original_image, mode, config):
    # ... existing code ...
    
    # Step 3: Apply filters if requested
    if config.get('apply_sharpen'):
        processed_image = sharpen_image(processed_image)
    
    # ... rest of existing code ...
```

**Other Extension Ideas:**
- Watermarking
- Batch processing multiple images
- Custom crop tool
- Format conversion only
- Image filters (grayscale, sepia, etc.)
- Quality comparison slider

### Code Structure

```
app.py
├── Configuration & Constants
├── Helper Functions
│   ├── get_image_size_kb()
│   ├── validate_file_size()
│   └── show_image_info()
├── Image Processing (Independent Modules)
│   ├── strip_metadata()
│   ├── convert_rgba_to_rgb()
│   ├── resize_image()
│   ├── compress_image()
│   └── process_image() [orchestrator]
├── UI Components (Modular & Reusable)
│   ├── render_header()
│   ├── render_sidebar_config()
│   ├── render_upload_section()
│   ├── render_comparison_view()
│   └── render_download_section()
└── Main Application
```

## 🔧 Technical Details

### Compression Algorithm

Uses **binary search** to find optimal quality parameter:
1. Try maximum quality (95)
2. If too large, reduce quality; if too small, increase
3. Converge to target size within 5% tolerance
4. Max 15 iterations for performance

### Memory Optimization

- 10MB upload limit (configured in `.streamlit/config.toml`)
- Processes images in memory (no disk I/O)
- Session state prevents re-processing on UI interactions

### Metadata Stripping

Creates new clean image container using `Image.new()` to ensure:
- No GPS coordinates
- No camera model/settings
- No timestamps
- Achieves true file size reduction (EXIF can be 40KB+)

## 📦 Dependencies

- `streamlit>=1.28.0` - Web framework
- `Pillow>=10.0.0` - Image processing

## 🤝 Contributing

This project is designed for easy extension. Feel free to:
1. Add new image processing functions
2. Create new UI components
3. Extend the configuration options
4. Add batch processing capabilities

## 📄 License

MIT License - Feel free to use for personal or commercial projects!

---

**Built with ❤️ using Streamlit | Privacy-first: All processing happens locally**
