import requests
import os
import hashlib
from urllib.parse import urlparse
import mimetypes

def get_filename_from_url(url, content_type=None):
    """
    Extract filename from URL or generate one based on content type
    """
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    
    if not filename or '.' not in filename:
        # Generate filename based on content type or default to 'image'
        extension = mimetypes.guess_extension(content_type) if content_type else '.jpg'
        filename = f"downloaded_image{extension}"
    
    return filename

def calculate_file_hash(content):
    """
    Calculate MD5 hash of file content for duplicate detection
    """
    return hashlib.md5(content).hexdigest()

def is_safe_to_download(response):
    """
    Check if the response is safe to download based on headers and content
    """
    content_type = response.headers.get('content-type', '')
    
    # Check if content is an image
    if not content_type.startswith('image/'):
        return False, f"Content type is not an image: {content_type}"
    
    # Check content length to avoid excessively large files
    content_length = response.headers.get('content-length')
    if content_length:
        max_size = 10 * 1024 * 1024  # 10MB limit
        if int(content_length) > max_size:
            return False, f"File too large: {content_length} bytes"
    
    return True, ""

def download_image(url, download_dir="Fetched_Images"):
    """
    Download an image from a URL and save it to the specified directory
    Returns success status, message, and filepath if successful
    """
    try:
        # Create directory if it doesn't exist
        os.makedirs(download_dir, exist_ok=True)
        
        # Fetch the image with a timeout and set a user-agent header
        headers = {
            'User-Agent': 'UbuntuImageFetcher/1.0 (Community Image Collection Tool)'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()  # Raise exception for bad status codes
        
        # Check if response is safe to download
        is_safe, reason = is_safe_to_download(response)
        if not is_safe:
            return False, reason, None
        
        # Extract filename from URL or generate one
        filename = get_filename_from_url(url, response.headers.get('content-type'))
        filepath = os.path.join(download_dir, filename)
        
        # Check for duplicates by content hash
        content_hash = calculate_file_hash(response.content)
        hash_filepath = os.path.join(download_dir, f".hashes")
        
        # Load existing hashes if file exists
        existing_hashes = set()
        if os.path.exists(hash_filepath):
            with open(hash_filepath, 'r') as f:
                existing_hashes = set(f.read().splitlines())
        
        # Skip if duplicate exists
        if content_hash in existing_hashes:
            return False, "Duplicate image already exists", None
        
        # Save the image
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        # Save the hash to prevent future duplicates
        with open(hash_filepath, 'a') as f:
            f.write(content_hash + '\n')
        
        return True, filename, filepath
        
    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {e}", None
    except Exception as e:
        return False, f"An error occurred: {e}", None

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URLs from user
    urls_input = input("Please enter image URLs (separated by commas): ")
    urls = [url.strip() for url in urls_input.split(',') if url.strip()]
    
    if not urls:
        print("No URLs provided. Exiting.")
        return
    
    successful_downloads = 0
    
    for url in urls:
        print(f"\nProcessing: {url}")
        success, message, filepath = download_image(url)
        
        if success:
            print(f"✓ Successfully fetched: {message}")
            print(f"✓ Image saved to {filepath}")
            successful_downloads += 1
        else:
            print(f"✗ {message}")
    
    print(f"\nDownloaded {successful_downloads} of {len(urls)} images")
    
    if successful_downloads > 0:
        print("Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()