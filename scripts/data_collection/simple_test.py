#!/usr/bin/env python3
"""
Simple test to check if downloads work
"""
import yt_dlp
from pathlib import Path

def simple_download_test():
    """Test downloading just one video"""
    
    video_id = "OUI12JmD-lM"  # From our CSV
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    audio_dir = Path(r"E:\HarmoziGPT\audio_files")
    audio_dir.mkdir(exist_ok=True)
    
    output_path = audio_dir / f"{video_id}_test.%(ext)s"
    
    print(f"Testing download of video: {video_id}")
    print(f"URL: {url}")
    print(f"Output: {output_path}")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': str(output_path),
        'extractaudio': True,
        'audioformat': 'wav',
        'audio_quality': '96K',
        'writeinfojson': False,
        'writesubtitles': False,
        'writeautomaticsub': False,
        'ignoreerrors': True,
        'no_warnings': True
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        # Check result
        audio_files = list(audio_dir.glob(f"{video_id}_*"))
        if audio_files:
            file_size = audio_files[0].stat().st_size / (1024*1024)
            print(f"SUCCESS: Downloaded {audio_files[0].name} ({file_size:.1f} MB)")
            
            # Clean up
            audio_files[0].unlink()
            print("Cleaned up test file")
            return True
        else:
            print("FAILED: No audio file found")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    simple_download_test()