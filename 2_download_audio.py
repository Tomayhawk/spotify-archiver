import pandas as pd
import yt_dlp
import os
import re

# ========================================
# CONFIGURATION & PATHS
# ========================================

INPUT_CSV: str = "matched_playlist.csv"
OUTPUT_FOLDER: str = "downloads_mp3"

if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

# ========================================
# HELPER FUNCTIONS
# ========================================

def clean_filename(text: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "", str(text))

def download_audio(url: str, artist: str, title: str) -> bool:
    filename: str = f"{clean_filename(artist)} - {clean_filename(title)}"
    file_path: str = f"{OUTPUT_FOLDER}/{filename}.mp3"

    # --- SKIP LOGIC ---
    # Check if file exists AND is not empty (larger than 0 bytes)
    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        print(f"   [Skipped] Already exists: {filename}")
        return True
    # ------------------
    
    ydl_opts: dict[str, object] = {
        'format': 'bestaudio/best',
        'outtmpl': f"{OUTPUT_FOLDER}/{filename}.%(ext)s",
        'quiet': False,
        'no_warnings': True,
        'socket_timeout': 15,
        'retries': 10,
        'force_ipv4': True,
        'cookiesfrombrowser': ('firefox',),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '0',
        }],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            return True
    except Exception as e:
        print(f"\n   [Error] Could not download {filename}: {e}")
        return False


# ========================================
# MAIN EXECUTION
# ========================================

print("--- Starting Incremental MP3 Download ---")
if os.path.exists(INPUT_CSV):
    df = pd.read_csv(INPUT_CSV)
    tracks = df[(df['YouTube Link'].notna()) & (df['YouTube Link'].str.contains("http"))]
    total = len(tracks)

    for index, row in tracks.iterrows():
        artist = row.get('Artist', 'Unknown')
        title = row.get('Title', 'Unknown')
        url = row.get('YouTube Link')
        
        # We print the index so you know where you are in the list
        print(f"\n[{index+1}/{total}] Checking: {artist} - {title}")
        download_audio(url, artist, title)

    print("\nAll Done!")
else:
    print(f"Error: Could not find {INPUT_CSV}")
