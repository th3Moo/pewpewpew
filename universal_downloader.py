import requests
import os

def download_file(url, destination_folder="downloads", filename=None):
    """
    Downloads a file from a given URL to a specified destination folder.

    WARNING: This tool is intended for ethical hacking and educational purposes only.
    Downloading copyrighted material or malicious software may be illegal and unethical.
    """
    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)

    if filename is None:
        filename = url.split('/')[-1] or 'downloaded_file'

    filepath = os.path.join(destination_folder, filename)

    try:
        print(f"Attempting to download {url} to {filepath}")
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(filepath, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        print(f"Successfully downloaded {filename}")
    except requests.exceptions.RequestException as e:
        print(f"Error downloading {url}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # Example usage:
    # Download a hypothetical image
    print("\n--- Downloading a hypothetical image ---")
    download_file("http://example.com/image.jpg", filename="example_image.jpg")

    # Download a hypothetical document
    print("\n--- Downloading a hypothetical document ---")
    download_file("http://example.com/document.pdf")

    # Attempt to download from a non-existent URL
    print("\n--- Attempting to download from a non-existent URL ---")
    download_file("http://nonexistent-domain.com/file.txt")