import cv2
import os
import argparse
from pathlib import Path

class ImageCropper:
    def __init__(self, output_size):
        self.output_size = output_size
        self.ref_point = []
        self.cropping = False
        self.image = None
        self.clone = None
        self.current_rect = None

    def click_and_crop(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.ref_point = [(x, y)]
            self.cropping = True

        elif event == cv2.EVENT_MOUSEMOVE:
            if self.cropping:
                # Calculate square coordinates
                start_x, start_y = self.ref_point[0]
                h, w = self.image.shape[:2]
                
                dx = x - start_x
                dy = y - start_y
                
                side = max(abs(dx), abs(dy))
                
                # Constrain side length by image boundaries
                if dx > 0:
                    side = min(side, w - start_x - 1)
                else:
                    side = min(side, start_x)
                    
                if dy > 0:
                    side = min(side, h - start_y - 1)
                else:
                    side = min(side, start_y)

                end_x = start_x + (side if dx > 0 else -side)
                end_y = start_y + (side if dy > 0 else -side)
                
                self.current_rect = (start_x, start_y, end_x, end_y)
                
                # Display preview
                temp_img = self.clone.copy()
                cv2.rectangle(temp_img, (start_x, start_y), (end_x, end_y), (0, 255, 0), 2)
                
                # Show dimensions
                dim_text = f"{side}x{side}"
                cv2.putText(temp_img, dim_text, (min(start_x, end_x), min(start_y, end_y) - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                cv2.imshow("Image", temp_img)

        elif event == cv2.EVENT_LBUTTONUP:
            # Finalize the square selection
            start_x, start_y = self.ref_point[0]
            h, w = self.image.shape[:2]
            
            dx = x - start_x
            dy = y - start_y
            side = max(abs(dx), abs(dy))
            
            # Constrain side length by image boundaries (same as mousemove)
            if dx > 0:
                side = min(side, w - start_x - 1)
            else:
                side = min(side, start_x)
                
            if dy > 0:
                side = min(side, h - start_y - 1)
            else:
                side = min(side, start_y)
            
            end_x = start_x + (side if dx > 0 else -side)
            end_y = start_y + (side if dy > 0 else -side)
            
            self.ref_point.append((end_x, end_y))
            self.cropping = False

            # Draw final rectangle
            cv2.rectangle(self.clone, self.ref_point[0], self.ref_point[1], (0, 255, 0), 2)
            cv2.imshow("Image", self.clone)

    def process_image(self, image_path, output_dir, current_idx, total_count):
        self.image = cv2.imread(str(image_path))
        if self.image is None:
            print(f"Error loading image: {image_path}")
            return False

        self.clone = self.image.copy()
        self.ref_point = []
        cv2.namedWindow("Image")
        cv2.setMouseCallback("Image", self.click_and_crop)

        print(f"Processing: {image_path.name}")

        while True:
            # Create a display copy to draw the UI overlay
            display_img = self.clone.copy()
            
            # Draw semi-transparent UI overlay at the top left
            overlay = display_img.copy()
            cv2.rectangle(overlay, (0, 0), (400, 100), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.6, display_img, 0.4, 0, display_img)
            
            # Text instructions on screen
            font = cv2.FONT_HERSHEY_SIMPLEX
            cv2.putText(display_img, f"Image {current_idx}/{total_count}: {image_path.name}", (10, 25), font, 0.6, (255, 255, 255), 1)
            cv2.putText(display_img, "S: Save | R: Reset | Q: Skip | Esc: Exit", (10, 55), font, 0.5, (0, 255, 255), 1)
            
            if len(self.ref_point) == 2:
                cv2.putText(display_img, "Region Selected. Press 'S' to Save.", (10, 85), font, 0.5, (0, 255, 0), 1)
            else:
                cv2.putText(display_img, "Drag mouse to select square region.", (10, 85), font, 0.5, (200, 200, 200), 1)

            cv2.imshow("Image", display_img)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("r"):
                self.clone = self.image.copy()
                self.ref_point = []
                print("Selection reset.")

            elif key == ord("q"):
                print("Skipped.")
                break

            elif key == 27: # Esc
                print("Exiting...")
                cv2.destroyAllWindows()
                return "EXIT"

            elif key == ord("s"):
                if len(self.ref_point) == 2:
                    # Sort coordinates for cropping
                    x1, y1 = self.ref_point[0]
                    x2, y2 = self.ref_point[1]
                    
                    left, right = min(x1, x2), max(x1, x2)
                    top, bottom = min(y1, y2), max(y1, y2)
                    
                    # Ensure within bounds
                    h, w = self.image.shape[:2]
                    left = max(0, left)
                    top = max(0, top)
                    right = min(w, right)
                    bottom = min(h, bottom)
                    
                    if right - left > 0 and bottom - top > 0:
                        roi = self.image[top:bottom, left:right]
                        # Resize to output size
                        final_img = cv2.resize(roi, (self.output_size, self.output_size), interpolation=cv2.INTER_AREA)
                        
                        # Use original filename
                        output_path = output_dir / image_path.name
                        
                        cv2.imwrite(str(output_path), final_img)
                        print(f"Saved to: {output_path}")
                        break
                    else:
                        print("Invalid selection. Try again.")
                else:
                    print("No selection made. Press 's' after selecting a region.")

        cv2.destroyAllWindows()
        return True

def select_folder(title):
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()  # Hide the main tkinter window
    root.attributes("-topmost", True)  # Force dialog to the front
    folder_selected = filedialog.askdirectory(title=title)
    root.destroy()
    return folder_selected

def main():
    parser = argparse.ArgumentParser(description="Manual Image Cropping Tool")
    parser.add_argument("--input_dir", type=str, help="Path to source images folder")
    parser.add_argument("--output_dir", type=str, help="Path to save cropped images")
    parser.add_argument("--size", type=int, default=224, help="Target output size (square)")
    
    args = parser.parse_args()

    input_dir = args.input_dir
    output_dir = args.output_dir

    if not input_dir:
        print("Select the input folder containing original images...")
        input_dir = select_folder("Select Input Folder (Source Images)")
        if not input_dir:
            print("No input folder selected. Exiting.")
            return

    if not output_dir:
        print("Select the output folder to save cropped images...")
        output_dir = select_folder("Select Output Folder (Save Cropped Images)")
        if not output_dir:
            print("No output folder selected. Exiting.")
            return

    # Check if input and output directories are the same
    if Path(input_dir).resolve() == Path(output_dir).resolve():
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        messagebox.showerror("Error", "Input and Output folders cannot be the same! Please select a different output folder.")
        root.destroy()
        print("Error: Input and Output folders cannot be the same.")
        return

    if args.size <= 0:
        print("Error: Size must be a positive integer.")
        return

    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    if not input_path.exists():
        print(f"Input directory does not exist: {args.input_dir}")
        return

    output_path.mkdir(parents=True, exist_ok=True)

    valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp')
    image_files = sorted([f for f in input_path.iterdir() if f.suffix.lower() in valid_extensions])

    if not image_files:
        print(f"No valid images found in {args.input_dir}")
        return

    cropper = ImageCropper(args.size)
    total_images = len(image_files)

    for i, img_file in enumerate(image_files, 1):
        result = cropper.process_image(img_file, output_path, i, total_images)
        if result == "EXIT":
            break

if __name__ == "__main__":
    main()
