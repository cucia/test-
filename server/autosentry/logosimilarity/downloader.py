# downloader.py
import os
import requests

def download_logo(logo_url, save_dir="media/logos/"):
    """
    Download the logo image from the given URL and save it locally.
    Returns the local file path.
    """
    try:
        os.makedirs(save_dir, exist_ok=True)
        filename = logo_url.split("/")[-1].split("?")[0] or "logo.png"
        filepath = os.path.join(save_dir, filename)

        response = requests.get(logo_url, timeout=10, stream=True)
        if response.status_code == 200:
            with open(filepath, "wb") as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
            return filepath
        else:
            raise Exception(f"Failed to download {logo_url}, status={response.status_code}")
    except Exception as e:
        print(f"[downloader] Error: {e}")
        return None
