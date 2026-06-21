#!/usr/bin/env python3
"""
Test downloading videos that don't have transcripts yet
"""
import csv
import os
from pathlib import Path

def find_unprocessed_videos(limit=3):
    """Find videos that don't have transcripts yet"""
    
    base_dir = Path(r"E:\HarmoziGPT")
    csv_file = base_dir / "processed_data" / "alex_hormozi_videos.csv"
    transcript_dir = base_dir / "youtube_transcripts"
    
    # Get existing transcript video IDs
    existing_ids = set()
    for transcript_file in transcript_dir.glob("*.txt"):
        video_id = transcript_file.stem
        existing_ids.add(video_id)
    
    print(f"Found {len(existing_ids)} existing transcripts")
    
    # Find videos without transcripts
    unprocessed = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['video_id'] not in existing_ids:
                unprocessed.append(row)
                if len(unprocessed) >= limit:
                    break
    
    print(f"Found {len(unprocessed)} unprocessed videos (showing first {limit}):")
    for i, video in enumerate(unprocessed, 1):
        print(f"  {i}. {video['video_id']} - {video['title'][:60]}...")
    
    return unprocessed

def test_audio_download():
    """Test downloading audio for videos without transcripts"""
    import yt_dlp
    
    videos = find_unprocessed_videos(2)  # Test with just 2 videos
    
    if not videos:
        print("No unprocessed videos found!")
        return
    
    audio_dir = Path(r"E:\HarmoziGPT\audio_files")
    
    for video in videos:
        video_id = video['video_id']
        title = video['title']
        url = video['url']
        
        print(f"\\nTesting download: {video_id} - {title[:50]}...")
        
        # Clean filename
        safe_filename = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_filename = safe_filename[:50]  # Shorter for test
        
        output_path = audio_dir / f"{video_id}_{safe_filename}.%(ext)s"
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': str(output_path),
            'extractaudio': True,
            'audioformat': 'wav',
            'audio_quality': '96K',  # Lower quality for test
            'writeinfojson': False,
            'writesubtitles': False,
            'writeautomaticsub': False,
            'ignoreerrors': True,
            'no_warnings': False  # Show warnings for debugging
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print(f"Downloading audio from: {url}")
                ydl.download([url])
                
            # Check if file was created
            audio_files = list(audio_dir.glob(f"{video_id}_*"))
            if audio_files:
                file_size = audio_files[0].stat().st_size / (1024*1024)  # MB
                print(f"✅ Successfully downloaded: {audio_files[0].name} ({file_size:.1f} MB)")
                
                # Clean up test file
                audio_files[0].unlink()
                print(f"🗑️  Cleaned up test file")
            else:
                print(f"❌ No audio file found after download")
                
        except Exception as e:
            print(f"❌ Download failed: {e}")

if __name__ == "__main__":
    print("Testing audio downloads for unprocessed videos...")
    test_audio_download()