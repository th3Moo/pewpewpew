import os
from PIL import Image
from PIL.ExifTags import TAGS

# Disclaimer: This code is for educational purposes only.
# Unauthorized use or malicious intent is illegal and unethical.

def get_exif_data(image_path):
    """Extracts EXIF data from an image file."""
    exif_data = {}
    try:
        with Image.open(image_path) as img:
            if hasattr(img, '_getexif'):
                exifinfo = img._getexif()
                if exifinfo:
                    for tag, value in exifinfo.items():
                        decoded = TAGS.get(tag, tag)
                        exif_data[decoded] = value
    except Exception as e:
        print(f"Error reading EXIF data from {image_path}: {e}")
    return exif_data

def strip_exif_data(image_path, output_path=None):
    """Strips EXIF data from an image and saves it to a new file."""
    if not output_path:
        base, ext = os.path.splitext(image_path)
        output_path = f"{base}_stripped{ext}"

    try:
        with Image.open(image_path) as img:
            data = list(img.getdata())
            image_without_exif = Image.new(img.mode, img.size)
            image_without_exif.putdata(data)
            image_without_exif.save(output_path)
        print(f"[*] EXIF data stripped from '{image_path}'. Saved to '{output_path}'")
        return True
    except Exception as e:
        print(f"Error stripping EXIF data from {image_path}: {e}")
        return False

if __name__ == "__main__":
    # Example Usage:
    # Create a dummy image for testing if you don't have one with EXIF data
    # from PIL import Image, ImageDraw, ImageFont
    # img = Image.new('RGB', (60, 30), color = 'red')
    # d = ImageDraw.Draw(img)
    # d.text((10,10), "Hello", fill=(255,255,0))
    # img.save("test_image.jpg", exif=b'Exif\x00\x00MM\x00*\x00\x00\x00\x08\x00\x01\x01\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00')

    # Replace 'your_image.jpg' with the path to your image file
    image_to_process = "test_image.jpg" # You might need to create this file or use an existing one

    # Check if the example image exists, if not, create a placeholder
    if not os.path.exists(image_to_process):
        print(f"[!] '{image_to_process}' not found. Creating a dummy image for demonstration.")
        try:
            from PIL import Image, ImageDraw
            dummy_img = Image.new('RGB', (100, 50), color = 'blue')
            d = ImageDraw.Draw(dummy_img)
            d.text((10,20), "Dummy Image", fill=(255,255,255))
            dummy_img.save(image_to_process)
            print(f"[*] Dummy image '{image_to_process}' created.")
        except ImportError:
            print("[!] Pillow library not found. Please install it: pip install Pillow")
            print("[!] Cannot create dummy image. Please provide your own image file.")
            exit()

    print(f"\n--- Original EXIF Data for '{image_to_process}' ---")
    original_exif = get_exif_data(image_to_process)
    if original_exif:
        for key, value in original_exif.items():
            print(f"  {key}: {value}")
    else:
        print("  No EXIF data found or error occurred.")

    print("\n--- Stripping EXIF Data ---")
    stripped_image_path = "test_image_stripped.jpg"
    if strip_exif_data(image_to_process, stripped_image_path):
        print(f"\n--- EXIF Data for Stripped Image '{stripped_image_path}' ---")
        stripped_exif = get_exif_data(stripped_image_path)
        if stripped_exif:
            for key, value in stripped_exif.items():
                print(f"  {key}: {value}")
        else:
            print("  No EXIF data found (as expected) or error occurred.")
    else:
        print("  Failed to strip EXIF data.")