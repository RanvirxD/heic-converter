"""
╔══════════════════════════════════════════════════════════════╗
║           HEIC File Deleter — After Conversion              ║
║           Deletes original .heic files safely               ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import sys

def find_heic_files(folder: str) -> list[str]:
    matches = []
    for root, _, files in os.walk(folder):
        for f in files:
            if f.lower().endswith((".heic", ".heif")):
                matches.append(os.path.join(root, f))
    return sorted(matches)

def human_size(bytes_total: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes_total < 1024:
            return f"{bytes_total:.1f} {unit}"
        bytes_total /= 1024
    return f"{bytes_total:.1f} TB"

def main():
    print("=" * 60)
    print("   🗑️   HEIC File Deleter — Safe Cleanup After Conversion")
    print("=" * 60)
    print()

    # ── Step 1: Folder ─────────────────────────────────────────
    print("📂  Enter the folder containing your original HEIC files.")
    print("    (Same folder you used during conversion)")
    print()

    while True:
        folder = input("    Folder path: ").strip().strip('"').strip("'")
        if os.path.isdir(folder):
            break
        print(f"    [!] Folder not found. Try again.\n")

    # ── Step 2: Scan ───────────────────────────────────────────
    print()
    print("🔍  Scanning for HEIC files...")
    heic_files = find_heic_files(folder)

    if not heic_files:
        print("    [!] No HEIC files found. Nothing to delete.")
        input("\n    Press Enter to exit.")
        return

    total_size = sum(os.path.getsize(f) for f in heic_files)

    print(f"    Found : {len(heic_files)} HEIC file(s)")
    print(f"    Size  : {human_size(total_size)} will be freed")
    print()

    # ── Step 3: Safety check — are PNGs/JPEGs present? ────────
    converted_folder_png  = os.path.join(folder, "Converted_PNG")
    converted_folder_jpeg = os.path.join(folder, "Converted_JPEG")

    png_exists  = os.path.isdir(converted_folder_png)
    jpeg_exists = os.path.isdir(converted_folder_jpeg)

    if not png_exists and not jpeg_exists:
        print("  ⚠️  WARNING: No 'Converted_PNG' or 'Converted_JPEG' folder")
        print("      found inside this folder. Are you sure you already")
        print("      converted these files?")
        print()
        confirm_anyway = input("    Type YES to proceed anyway, or press Enter to cancel: ").strip()
        if confirm_anyway.upper() != "YES":
            print("\n    Cancelled. No files deleted.")
            input("    Press Enter to exit.")
            return
    else:
        conv_folder = converted_folder_png if png_exists else converted_folder_jpeg
        converted_files = [f for f in os.listdir(conv_folder)
                           if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        print(f"  ✅  Converted folder found: {conv_folder}")
        print(f"      Contains {len(converted_files)} converted image(s)")

        if len(converted_files) < len(heic_files):
            print()
            print(f"  ⚠️  WARNING: {len(heic_files)} HEIC files but only")
            print(f"      {len(converted_files)} converted images found.")
            print("      Some files may not have been converted yet!")
            print()
            confirm_anyway = input("    Type YES to proceed anyway, or press Enter to cancel: ").strip()
            if confirm_anyway.upper() != "YES":
                print("\n    Cancelled. No files deleted.")
                input("    Press Enter to exit.")
                return

    # ── Step 4: Final confirmation ─────────────────────────────
    print()
    print("=" * 60)
    print(f"  About to PERMANENTLY delete {len(heic_files)} HEIC files")
    print(f"  from: {folder}")
    print(f"  This will free up {human_size(total_size)}")
    print("=" * 60)
    print()
    confirm = input("  Type DELETE to confirm, or press Enter to cancel: ").strip()

    if confirm.upper() != "DELETE":
        print("\n  Cancelled. No files deleted.")
        input("  Press Enter to exit.")
        return

    # ── Step 5: Delete ─────────────────────────────────────────
    print()
    deleted = 0
    failed  = 0

    for f in heic_files:
        try:
            os.remove(f)
            print(f"  🗑  Deleted: {os.path.basename(f)}")
            deleted += 1
        except Exception as e:
            print(f"  [ERROR] Could not delete {os.path.basename(f)}: {e}")
            failed += 1

    # ── Summary ────────────────────────────────────────────────
    print()
    print("=" * 60)
    print(" Done!")
    print(f"    Deleted : {deleted} file(s)")
    print(f"    Failed  : {failed}")
    print(f"    Freed   : {human_size(total_size)}")
    print("=" * 60)
    input("\n    Press Enter to exit.")

if __name__ == "__main__":
    main()