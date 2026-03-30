"""
╔══════════════════════════════════════════════════════════════╗
║           HEIC → PNG / JPEG Batch Converter                 ║
║           Works on Windows | iPhone Photos                  ║
╚══════════════════════════════════════════════════════════════╝

Requirements (install once):
    pip install pillow pillow-heif

Usage:
    python heic_converter.py
    → Follow the prompts in your terminal
"""

import os
import sys
import time

# ── Dependency check ──────────────────────────────────────────
try:
    from PIL import Image
    import pillow_heif
except ImportError:
    print("\n[!] Missing dependencies. Installing now...\n")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow", "pillow-heif"])
    from PIL import Image
    import pillow_heif

# Register HEIF/HEIC opener with Pillow
pillow_heif.register_heif_opener()


# ── Helpers ───────────────────────────────────────────────────

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    print("=" * 60)
    print("   📱  iPhone HEIC  →  PNG / JPEG  Batch Converter")
    print("=" * 60)

def find_heic_files(folder: str) -> list[str]:
    """Recursively find all .heic / .HEIC files in a folder."""
    matches = []
    for root, _, files in os.walk(folder):
        for f in files:
            if f.lower().endswith((".heic", ".heif")):
                matches.append(os.path.join(root, f))
    return sorted(matches)

def convert_image(src_path: str, dest_path: str, fmt: str, quality: int) -> bool:
    """Convert a single HEIC file to PNG or JPEG. Returns True on success."""
    try:
        with Image.open(src_path) as img:
            # Preserve correct orientation from EXIF
            img = apply_exif_rotation(img)

            # JPEG needs RGB (no alpha channel)
            if fmt == "JPEG" and img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")

            save_kwargs = {"format": fmt}
            if fmt == "JPEG":
                save_kwargs["quality"]  = quality
                save_kwargs["subsampling"] = 0  # Highest chroma quality

            img.save(dest_path, **save_kwargs)
        return True
    except Exception as e:
        print(f"     [ERROR] {os.path.basename(src_path)}: {e}")
        return False

def apply_exif_rotation(img: Image.Image) -> Image.Image:
    """Rotate image to match EXIF orientation so photos aren't sideways."""
    try:
        exif = img.getexif()
        orientation = exif.get(274)  # Tag 274 = Orientation
        rotations = {3: 180, 6: 270, 8: 90}
        if orientation in rotations:
            img = img.rotate(rotations[orientation], expand=True)
    except Exception:
        pass
    return img

def human_size(path: str) -> str:
    size = os.path.getsize(path)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

def progress_bar(current: int, total: int, width: int = 40) -> str:
    filled = int(width * current / total)
    bar = "█" * filled + "░" * (width - filled)
    pct = current / total * 100
    return f"[{bar}] {pct:5.1f}%  ({current}/{total})"


# ── Main ──────────────────────────────────────────────────────

def main():
    clear()
    banner()
    print()

    # ── Step 1: Source folder ──────────────────────────────────
    print("  Step 1 — Source Folder")
    print("    Drag & drop your folder here, or type the full path.")
    print("    Example:  C:\\Users\\YourName\\Pictures\\iPhone")
    print()

    while True:
        src_folder = input("    Folder path: ").strip().strip('"').strip("'")
        if os.path.isdir(src_folder):
            break
        print(f"    [!] Folder not found: '{src_folder}'. Please try again.\n")

    # ── Step 2: Scan for HEIC files ────────────────────────────
    print()
    print("  Scanning for HEIC files...")
    heic_files = find_heic_files(src_folder)

    if not heic_files:
        print()
        print("    [!] No HEIC / HEIF files found in that folder (or subfolders).")
        print("        Make sure you copied your iPhone photos there and try again.")
        input("\n    Press Enter to exit.")
        return

    print(f"    Found {len(heic_files)} HEIC file(s).\n")

    # ── Step 3: Output format ──────────────────────────────────
    print("    Step 2 — Output Format")
    print("    [1] JPEG  — smaller files, great for sharing (default)")
    print("    [2] PNG   — lossless, larger files, best for editing")
    print()

    fmt_choice = input("    Your choice [1/2, press Enter for JPEG]: ").strip()
    fmt        = "PNG" if fmt_choice == "2" else "JPEG"
    ext        = ".png" if fmt == "PNG" else ".jpg"

    # JPEG quality
    quality = 95
    if fmt == "JPEG":
        print()
        q_input = input("    JPEG quality [1–100, press Enter for 95 (recommended)]: ").strip()
        if q_input.isdigit() and 1 <= int(q_input) <= 100:
            quality = int(q_input)

    # ── Step 4: Output folder ──────────────────────────────────
    print()
    print("📁  Step 3 — Output Folder")
    default_out = os.path.join(src_folder, f"Converted_{fmt}")
    print(f"    Default: {default_out}")
    custom = input("    Press Enter to use default, or type a custom path: ").strip().strip('"').strip("'")
    out_folder = custom if custom else default_out

    os.makedirs(out_folder, exist_ok=True)

    # ── Step 5: Convert ────────────────────────────────────────
    print()
    print("=" * 60)
    print(f"⚙️   Converting {len(heic_files)} files  →  {fmt}")
    print(f"    Output: {out_folder}")
    print("=" * 60)
    print()

    start      = time.time()
    success    = 0
    failed     = 0
    skipped    = 0

    for i, src in enumerate(heic_files, 1):
        base_name  = os.path.splitext(os.path.basename(src))[0]
        dest_name  = base_name + ext
        dest_path  = os.path.join(out_folder, dest_name)

        # Skip if already converted (resume-friendly)
        if os.path.exists(dest_path):
            skipped += 1
            print(f"  ⏭  Skipped (exists): {dest_name}")
        else:
            print(f"  ▶  [{i:>4}/{len(heic_files)}] {os.path.basename(src)} ", end="", flush=True)
            ok = convert_image(src, dest_path, fmt, quality)
            if ok:
                success += 1
                print(f"✔  ({human_size(dest_path)})")
            else:
                failed += 1

        # Progress bar every 10 files or at the end
        if i % 10 == 0 or i == len(heic_files):
            print(f"\n  {progress_bar(i, len(heic_files))}\n")

    elapsed = time.time() - start

    # ── Summary ────────────────────────────────────────────────
    print()
    print("=" * 60)
    print("✅  All done!")
    print(f"    Converted : {success}")
    print(f"    Skipped   : {skipped}  (already existed)")
    print(f"    Failed    : {failed}")
    print(f"    Time      : {elapsed:.1f}s")
    print(f"    Saved to  : {out_folder}")
    print("=" * 60)
    input("\n    Press Enter to exit.")


if __name__ == "__main__":
    main()