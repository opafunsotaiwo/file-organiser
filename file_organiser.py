import os
import shutil
import schedule
import time
from pathlib import Path
from datetime import datetime

# File type categories - you can customize these!
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx", ".csv", ".rtf"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm"],
    "Audio": [".mp3", ".wav", ".aac", ".flac", ".m4a", ".ogg"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Programs": [".exe", ".msi", ".dmg", ".pkg", ".deb"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".php", ".json", ".xml"]
}


def organize_folder(folder_path="Downloads"):
    """Organize files in the specified folder"""

    # Get the full path (default to Downloads folder)
    if folder_path == "Downloads":
        target_path = Path.home() / "Downloads"
    else:
        target_path = Path(folder_path)

    if not target_path.exists():
        print(f"Error: Folder '{target_path}' doesn't exist!")
        return

    print(f"📁 Organizing: {target_path}")
    print("-" * 50)

    # Create category folders if they don't exist
    for category in FILE_CATEGORIES:
        (target_path / category).mkdir(exist_ok=True)

    moved_files = []
    error_files = []

    # Organize files
    for file_path in target_path.iterdir():
        if file_path.is_file() and file_path.name != "desktop.ini":
            file_extension = file_path.suffix.lower()

            # Find the right category for this file
            moved = False
            for category, extensions in FILE_CATEGORIES.items():
                if file_extension in extensions:
                    destination = target_path / category / file_path.name

                    # Handle duplicate files
                    if destination.exists():
                        base_name = file_path.stem
                        counter = 1
                        while destination.exists():
                            new_name = f"{base_name}_{counter}{file_extension}"
                            destination = target_path / category / new_name
                            counter += 1

                    try:
                        shutil.move(str(file_path), str(destination))
                        moved_files.append((file_path.name, category))
                        print(f"✅ Moved: {file_path.name} → {category}/")
                        moved = True
                    except Exception as e:
                        error_files.append((file_path.name, str(e)))
                    break

            # If file type not in categories, put in "Other"
            if not moved and file_path.exists():
                try:
                    other_folder = target_path / "Other"
                    other_folder.mkdir(exist_ok=True)
                    destination = other_folder / file_path.name
                    shutil.move(str(file_path), str(destination))
                    moved_files.append((file_path.name, "Other"))
                    print(f"✅ Moved: {file_path.name} → Other/")
                except Exception as e:
                    error_files.append((file_path.name, str(e)))

    # Print summary
    print("-" * 50)
    print(f"📊 Summary: {len(moved_files)} files organized")
    if error_files:
        print(f"❌ Errors: {len(error_files)} files couldn't be moved")
        for file, error in error_files:
            print(f"   {file}: {error}")


def setup_schedule():
    """Set up automatic scheduling"""
    print("🕒 Setting up automatic organization...")
    print("The organizer will run every day at 8:00 AM")

    # Schedule daily at 8 AM
    schedule.every().day.at("08:00").do(organize_folder)

    # You can add more schedules:
    # schedule.every(1).hours.do(organize_folder)
    # schedule.every().monday.do(organize_folder)

    return schedule


def main():
    print("🚀 Personal File Organizer")
    print("=" * 50)

    while True:
        print("\nOptions:")
        print("1. Organize Downloads folder now")
        print("2. Organize custom folder")
        print("3. Run automatically (schedule)")
        print("4. Exit")

        choice = input("\nChoose an option (1-4): ").strip()

        if choice == "1":
            organize_folder("Downloads")

        elif choice == "2":
            folder = input("Enter folder path: ").strip()
            organize_folder(folder)

        elif choice == "3":
            scheduler = setup_schedule()
            print("Scheduler started! Press Ctrl+C to stop.")
            try:
                while True:
                    scheduler.run_pending()
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\nScheduler stopped.")

        elif choice == "4":
            print("Goodbye! 👋")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()