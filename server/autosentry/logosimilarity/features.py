# features.py
from PIL import Image
import imagehash

def extract_features(image_path):
    """
    Extract perceptual hash (phash) as feature vector for an image.
    Returns imagehash object.
    """
    try:
        img = Image.open(image_path).convert("RGB")
        return imagehash.phash(img)  # perceptual hash
    except Exception as e:
        print(f"[features] Error processing {image_path}: {e}")
        return None
