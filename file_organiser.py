import os
import shutil
from pathlib import Path

# File type categories
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".7z", ".tar"],
    "Programs": [".exe", ".msi", ".dmg"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp"]
}


def organize_downloads_folder():
    # You can change this path to any folder you want to organize
    downloads_path = Path.home() / "Downloads"

    # Create category folders if they don't exist
    for category in FILE_CATEGORIES:
        (downloads_path / category).mkdir(exist_ok=True)

    # Organize files
    for file_path in downloads_path.iterdir():
        if file_path.is_file():
            file_extension = file_path.suffix.lower()

            # Find the right category for this file
            moved = False
            for category, extensions in FILE_CATEGORIES.items():
                if file_extension in extensions:
                    destination = downloads_path / category / file_path.name

                    # Handle duplicate files
                    if destination.exists():
                        base_name = file_path.stem
                        counter = 1
                        while destination.exists():
                            new_name = f"{base_name}_{counter}{file_extension}"
                            destination = downloads_path / category / new_name
                            counter += 1

                    shutil.move(str(file_path), str(destination))
                    print(f"Moved: {file_path.name} → {category}/")
                    moved = True
                    break

            # If file type not in categories, put in "Other"
            if not moved:
                other_folder = downloads_path / "Other"
                other_folder.mkdir(exist_ok=True)
                destination = other_folder / file_path.name
                shutil.move(str(file_path), str(destination))
                print(f"Moved: {file_path.name} → Other/")


if __name__ == "__main__":
    print("Organizing your Downloads folder...")
    organize_downloads_folder()
    print("Done! Your files are now organized.")