import os
import requests
import zipfile
import sys

def download_file(url, local_filename):
    print(f"Downloading {url} to {local_filename}...")
    with requests.get(url, stream=True) as r:
        r.raise_for_status()
        total_length = int(r.headers.get('content-length', 0))
        dl = 0
        with open(local_filename, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192): 
                if chunk:
                    dl += len(chunk)
                    f.write(chunk)
                    done = int(50 * dl / total_length)
                    sys.stdout.write(f"\r[{'=' * done}{' ' * (50-done)}] {dl/(1024*1024):.1f}MB / {total_length/(1024*1024):.1f}MB")
                    sys.stdout.flush()
    print("\nDownload finished.")

def extract_zip(zip_path, extract_to="."):
    print(f"Extracting {zip_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print("Extraction complete.")

if __name__ == "__main__":
    val_url = "http://images.cocodataset.org/zips/val2017.zip"
    ann_url = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
    
    val_zip = "val2017.zip"
    ann_zip = "annotations_trainval2017.zip"
    
    # Download
    if not os.path.exists("val2017"):
        if not os.path.exists(val_zip):
            download_file(val_url, val_zip)
        extract_zip(val_zip)
    else:
        print("val2017 image directory already exists.")
        
    if not os.path.exists("annotations"):
        if not os.path.exists(ann_zip):
            download_file(ann_url, ann_zip)
        extract_zip(ann_zip)
    else:
        print("annotations directory already exists.")
