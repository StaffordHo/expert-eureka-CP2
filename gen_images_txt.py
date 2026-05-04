import os
import glob

def generate_image_list():
    img_dir = "val2017"
    out_file = "images.txt"
    
    if not os.path.exists(img_dir):
        print(f"Directory {img_dir} does not exist yet. Please extract the COCO dataset first.")
        return
        
    images = glob.glob(os.path.join(img_dir, "*.jpg"))
    if not images:
        print(f"No .jpg images found in {img_dir}.")
        return
        
    with open(out_file, "w") as f:
        for img in images:
            # Write absolute paths to be safe
            f.write(os.path.abspath(img) + "\n")
            
    print(f"Wrote {len(images)} image paths to {out_file}.")

if __name__ == '__main__':
    generate_image_list()
