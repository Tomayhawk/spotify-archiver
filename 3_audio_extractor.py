import os
import subprocess
import sys

# ========================================
# CONFIGURATION & PATHS
# ========================================

INPUT_FOLDER: str = "downloads_mp4"
OUTPUT_FOLDER: str = "converted_mp3"
BITRATE: str = "320k"  # High quality MP3

# Ensure output folder exists
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

# Ensure input folder exists
if not os.path.exists(INPUT_FOLDER):
    print(f"Error: Input folder '{INPUT_FOLDER}' does not exist.")
    sys.exit(1)

# ========================================
# HELPER FUNCTIONS
# ========================================

def convert_to_mp3(input_path: str, output_path: str) -> str:
    """
    Runs the FFmpeg command to convert video to audio.
    -i: Input file
    -vn: Disable video recording (audio only)
    -acodec: Audio codec (libmp3lame)
    -ab: Audio bitrate
    -q:a: Quality scale (0 is best VBR, but we use strict bitrate here)
    -loglevel: Quiet output
    """
    
    # Check if target file already exists
    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        return "Exists"

    cmd: list[str] = [
        "ffmpeg",
        "-i", input_path,
        "-vn",                   # No video
        "-acodec", "libmp3lame", # Use MP3 codec
        "-b:a", BITRATE,         # Set bitrate
        "-loglevel", "error",    # Less noise in console
        "-y",                    # Overwrite if exists (though we check above)
        output_path
    ]

    try:
        subprocess.run(cmd, check=True)
        return "Success"
    except subprocess.CalledProcessError:
        return "Error"
    except FileNotFoundError:
        print("Error: FFmpeg is not installed or not in PATH.")
        sys.exit(1)

# ========================================
# MAIN EXECUTION
# ========================================

files = [f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith(".mp4")]
total = len(files)

print(f"Found {total} MP4 files to convert.\n")

for i, filename in enumerate(files):
    # Setup paths
    input_file = os.path.join(INPUT_FOLDER, filename)
    
    # Change extension from .mp4 to .mp3
    name_without_ext = os.path.splitext(filename)[0]
    output_file = os.path.join(OUTPUT_FOLDER, name_without_ext + ".mp3")
    
    print(f"[{i+1}/{total}] Converting: {filename} ... ", end="", flush=True)
    
    status = convert_to_mp3(input_file, output_file)
    
    if status == "Success":
        print("Done!")
    elif status == "Exists":
        print("Skipped (Already converted)")
    else:
        print("Failed!")

print(f"\nAll operations complete. Check the '{OUTPUT_FOLDER}' folder.")
