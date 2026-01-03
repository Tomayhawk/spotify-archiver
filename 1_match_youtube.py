import pandas as pd
import yt_dlp
import time

# ========================================
# CONFIGURATION
# ========================================

INPUT_CSV: str = "spotify_playlist.csv" # from extension
OUTPUT_CSV: str = "matched_playlist.csv" # add YouTube links
TOLERANCE_SECONDS: int = 5  # accept videos within 5 seconds of Spotify track

# ========================================
# HELPER FUNCTIONS
# ========================================

# converts "MM:SS" (str) to seconds (int)
def parse_duration(duration_str: str) -> int:
    try:
        parts: list[str] = list(map(int, str(duration_str).split(':')))
        if len(parts) == 2: # MM:SS
            return parts[0] * 60 + parts[1]
        elif len(parts) == 3: # HH:MM:SS
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
    except (ValueError, IndexError):
        pass
    return 0

# search YouTube for the best matching video
# returns (video_url, status_string)
def search_youtube(query: str, target_duration: int) -> tuple[str, str]:
    # YouTube-DL options
    ydl_opts: dict[str, object] = {
        'default_search': 'ytsearch3', # fetch top 3 results
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'ignoreerrors': True,
        'cookiesfrombrowser': ('firefox',),
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # gets metadata without downloading the video
            result: dict = ydl.extract_info(query, download = False)

            # guard clause: ensures results
            if not result or 'entries' not in result:
                return "Not Found", "No Results"

            best_url = None
            closest_diff = float('inf')

            # Iterate through results to find the best duration match
            for entry in result['entries']:
                if not entry: 
                    continue
                
                vid_duration = entry.get('duration', 0)
                diff = abs(vid_duration - target_duration)

                # 1. Exact Match: Within tolerance
                if diff <= TOLERANCE_SECONDS:
                    return entry['webpage_url'], "Match (Exact)"
                
                # 2. Fallback: Track the closest one just in case
                if diff < closest_diff:
                    closest_diff = diff
                    best_url = entry['webpage_url']

            # 3. No Exact Match: Return the closest guess
            if best_url:
                return best_url, f"Match (Diff: {closest_diff:.1f}s)"
            
    except Exception as e:
        # Helpful debug for the "Sign in" error
        if "Sign in" in str(e):
            print(f"\n[!] Error: YouTube rejected the request. Check cookie settings.")
        else:
            print(f"\n[!] Error searching for '{query}': {e}")
    
    return "Not Found", "Failed"

# ========================================
# MAIN EXECUTION
# ========================================

print("Loading CSV...")
df = pd.read_csv(INPUT_CSV)

# Ensure we have the columns we need
if 'YouTube Link' not in df.columns:
    df['YouTube Link'] = ""
if 'Match Status' not in df.columns:
    df['Match Status'] = ""

total = len(df)
print(f"Found {total} tracks. Starting search...")

for index, row in df.iterrows():
    # Skip if already found (allows you to stop and resume script)
    if pd.notna(row['YouTube Link']) and row['YouTube Link'] != "":
        continue

    artist = row.get('Artist', '')
    title = row.get('Title', '')
    duration_str = row.get('Length', '0:00')
    
    # Clean up strings
    if pd.isna(artist): artist = ""
    if pd.isna(title): title = ""
    
    search_query = f"{artist} - {title} audio"
    target_seconds = parse_duration(duration_str)

    print(f"[{index+1}/{total}] Searching: {search_query} ({duration_str})...")

    url, status = search_youtube(search_query, target_seconds)
    
    # Save to DataFrame
    df.at[index, 'YouTube Link'] = url
    df.at[index, 'Match Status'] = status

    print(f"   -> Found: {status}")

    # Save Progress every 5 tracks so you don't lose data
    if index % 5 == 0:
        df.to_csv(OUTPUT_CSV, index=False)
    
    # IMPORTANT: Sleep to prevent IP Ban
    time.sleep(2) 

# Final Save
df.to_csv(OUTPUT_CSV, index=False)
print("Done! Saved to", OUTPUT_CSV)
