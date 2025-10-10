import os
import shutil
import schedule
import time
import json
from pathlib import Path
from datetime import datetime

# File type categories
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx", ".csv", ".rtf"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm"],
    "Audio": [".mp3", ".wav", ".aac", ".flac", ".m4a", ".ogg"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Programs": [".exe", ".msi", ".dmg", ".pkg", ".deb"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".php", ".json", ".xml"]
}

# Global variable to track moves for undo
undo_stack = []
UNDO_FILE = "file_organizer_undo.json"


def save_undo_info():
    """Save undo information to file"""
    with open(UNDO_FILE, 'w') as f:
        json.dump(undo_stack, f)


def load_undo_info():
    """Load undo information from file"""
    global undo_stack
    try:
        with open(UNDO_FILE, 'r') as f:
            undo_stack = json.load(f)
    except FileNotFoundError:
        undo_stack = []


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

    # Clear previous undo info for this session
    current_undo = []

    # Organize files
    for file_path in target_path.iterdir():
        if file_path.is_file() and file_path.name != "desktop.ini":
            file_extension = file_path.suffix.lower()
            original_path = str(file_path)

            # Find the right category for this file
            moved = False
            for category, extensions in FILE_CATEGORIES.items():
                if file_extension in extensions:
                    destination = target_path / category / file_path.name
                    final_destination = destination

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

                        # Record move for undo
                        current_undo.append({
                            'original': original_path,
                            'new_location': str(destination),
                            'filename': file_path.name
                        })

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

                    # Record move for undo
                    current_undo.append({
                        'original': original_path,
                        'new_location': str(destination),
                        'filename': file_path.name
                    })

                    print(f"✅ Moved: {file_path.name} → Other/")
                except Exception as e:
                    error_files.append((file_path.name, str(e)))

    # Save this batch of moves to undo stack
    if current_undo:
        undo_stack.append({
            'timestamp': datetime.now().isoformat(),
            'folder': str(target_path),
            'moves': current_undo
        })
        save_undo_info()

    # Print summary
    print("-" * 50)
    print(f"📊 Summary: {len(moved_files)} files organized")
    if error_files:
        print(f"❌ Errors: {len(error_files)} files couldn't be moved")
        for file, error in error_files:
            print(f"   {file}: {error}")

    return len(moved_files)


def undo_last_organization():
    """Undo the last organization operation"""
    global undo_stack

    if not undo_stack:
        print("❌ Nothing to undo! No organization history found.")
        return False

    last_operation = undo_stack.pop()
    moves = last_operation['moves']
    folder = last_operation['folder']

    print(f"🔄 Undoing last organization in: {folder}")
    print(f"📅 Date: {last_operation['timestamp']}")
    print("-" * 50)

    successful_undos = 0
    failed_undos = []

    for move in reversed(moves):  # Reverse to undo in correct order
        try:
            # Move file back to its original location
            shutil.move(move['new_location'], move['original'])
            print(f"✅ Restored: {move['filename']}")
            successful_undos += 1
        except Exception as e:
            failed_undos.append((move['filename'], str(e)))
            print(f"❌ Failed to restore: {move['filename']} - {e}")

    # Save updated undo stack
    save_undo_info()

    print("-" * 50)
    print(f"📊 Undo complete: {successful_undos} files restored")
    if failed_undos:
        print(f"⚠️  {len(failed_undos)} files couldn't be restored")

    return successful_undos > 0


def show_undo_history():
    """Show organization history that can be undone"""
    if not undo_stack:
        print("No organization history found.")
        return

    print("📋 Organization History:")
    print("-" * 50)
    for i, operation in enumerate(reversed(undo_stack), 1):
        print(f"{i}. {operation['timestamp']} - {len(operation['moves'])} files in {operation['folder']}")


def clear_undo_history():
    """Clear all undo history"""
    global undo_stack
    undo_stack = []
    try:
        os.remove(UNDO_FILE)
        print("✅ Undo history cleared!")
    except FileNotFoundError:
        print("No undo history to clear.")


def setup_schedule():
    """Set up automatic scheduling"""
    print("🕒 Setting up automatic organization...")
    print("The organizer will run every day at 8:00 AM")

    schedule.every().day.at("08:00").do(organize_folder)

    return schedule


def main():
    # Load previous undo history
    load_undo_info()

    print("🚀 Personal File Organizer")
    print("=" * 50)

    while True:
        print("\nOptions:")
        print("1. Organize Downloads folder now")
        print("2. Organize custom folder")
        print("3. Undo last organization")
        print("4. Show organization history")
        print("5. Clear undo history")
        print("6. Run automatically (schedule)")
        print("7. Exit")

        choice = input("\nChoose an option (1-7): ").strip()

        if choice == "1":
            organize_folder("Downloads")

        elif choice == "2":
            folder = input("Enter folder path: ").strip()
            organize_folder(folder)

        elif choice == "3":
            undo_last_organization()

        elif choice == "4":
            show_undo_history()

        elif choice == "5":
            clear_undo_history()

        elif choice == "6":
            scheduler = setup_schedule()
            print("Scheduler started! Press Ctrl+C to stop.")
            try:
                while True:
                    scheduler.run_pending()
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\nScheduler stopped.")

        elif choice == "7":
            print("Goodbye! 👋")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()