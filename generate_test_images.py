"""
Test Image Generator for ImageOptimizer
Creates sample images with various characteristics for testing.
"""

from PIL import Image, ImageDraw, ImageFont
import os


def create_test_images(output_dir="test_images"):
    """Generate test images with different sizes, formats, and characteristics."""
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"🎨 Generating test images in '{output_dir}/' folder...\n")
    
    # Test 1: Small image (for resize testing)
    small_img = Image.new('RGB', (400, 300), color='#3b82f6')
    draw = ImageDraw.Draw(small_img)
    draw.text((150, 130), "Small Test\n400×300", fill='white', align='center')
    small_img.save(f"{output_dir}/1_small_400x300.jpg", quality=95)
    print("✅ Created: 1_small_400x300.jpg (400×300, ~15KB)")
    
    # Test 2: Medium image (for compression testing)
    medium_img = Image.new('RGB', (1920, 1080), color='#10b981')
    draw = ImageDraw.Draw(medium_img)
    draw.text((850, 520), "Medium Test\n1920×1080", fill='white', align='center')
    medium_img.save(f"{output_dir}/2_medium_1920x1080.jpg", quality=95)
    print("✅ Created: 2_medium_1920x1080.jpg (1920×1080, ~200KB)")
    
    # Test 3: PNG with transparency (for format conversion testing)
    transparent_img = Image.new('RGBA', (800, 600), color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(transparent_img)
    # Draw a circle with transparency
    draw.ellipse([200, 150, 600, 450], fill=(236, 72, 153, 255))
    draw.text((300, 270), "Transparent\nBackground", fill='white', align='center')
    transparent_img.save(f"{output_dir}/3_transparent_png.png")
    print("✅ Created: 3_transparent_png.png (800×600 with transparency)")
    
    # Test 4: Large image (for compression limit testing)
    large_img = Image.new('RGB', (3000, 2000), color='#8b5cf6')
    draw = ImageDraw.Draw(large_img)
    draw.text((1350, 980), "Large Test\n3000×2000", fill='white', align='center')
    large_img.save(f"{output_dir}/4_large_3000x2000.jpg", quality=95)
    print("✅ Created: 4_large_3000x2000.jpg (3000×2000, ~800KB)")
    
    # Test 5: Image with metadata (for metadata stripping testing)
    metadata_img = Image.new('RGB', (1024, 768), color='#f59e0b')
    draw = ImageDraw.Draw(metadata_img)
    draw.text((400, 360), "Has EXIF Data\n1024×768", fill='white', align='center')
    
    # Add EXIF metadata
    from PIL.PngImagePlugin import PngInfo
    metadata = PngInfo()
    metadata.add_text("Camera", "Test Camera Model XYZ")
    metadata.add_text("GPS", "37.7749° N, 122.4194° W")
    metadata.add_text("DateTime", "2024:12:14 10:30:00")
    metadata_img.save(f"{output_dir}/5_with_metadata.png", pnginfo=metadata)
    print("✅ Created: 5_with_metadata.png (1024×768 with EXIF data)")
    
    # Test 6: Square image (for aspect ratio testing)
    square_img = Image.new('RGB', (1000, 1000), color='#ef4444')
    draw = ImageDraw.Draw(square_img)
    draw.text((430, 480), "Square\n1000×1000", fill='white', align='center')
    square_img.save(f"{output_dir}/6_square_1000x1000.jpg", quality=95)
    print("✅ Created: 6_square_1000x1000.jpg (1000×1000)")
    
    # Test 7: Very small target for impossible compression
    high_res_img = Image.new('RGB', (2560, 1440), color='#06b6d4')
    draw = ImageDraw.Draw(high_res_img)
    draw.text((1150, 700), "High Res\n2560×1440", fill='white', align='center')
    high_res_img.save(f"{output_dir}/7_highres_2560x1440.jpg", quality=95)
    print("✅ Created: 7_highres_2560x1440.jpg (2560×1440, ~600KB)")
    
    print(f"\n🎉 Test image generation complete!")
    print(f"📁 Location: {os.path.abspath(output_dir)}/")
    print(f"\n📋 Test Scenarios:")
    print("   1. Resize: Use image #1 or #6")
    print("   2. Compress: Use image #2 or #4")
    print("   3. PNG→JPEG: Use image #3 (transparency)")
    print("   4. Metadata strip: Use image #5")
    print("   5. Both modes: Use image #7")
    print("   6. Impossible compression: Try #7 with 10KB target")


if __name__ == "__main__":
    create_test_images()
