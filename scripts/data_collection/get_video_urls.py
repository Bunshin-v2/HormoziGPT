#!/usr/bin/env python3
"""
Script to extract all video URLs from Alex Hormozi's YouTube channel
"""
import json
import subprocess
import pandas as pd
from datetime import datetime
import os

def get_channel_videos(channel_handle="@AlexHormozi"):
    """Extract all video URLs and metadata from a YouTube channel"""
    
    print(f"Extracting videos from {channel_handle}...")
    
    # Use yt-dlp to get video metadata
    cmd = [
        "python", "-m", "yt_dlp",
        "--flat-playlist",
        "--dump-json",
        "--playlist-end", "1000",  # Get up to 1000 videos
        f"https://www.youtube.com/{channel_handle}/videos"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')
        
        videos = []
        for line in lines:
            if line.strip():
                try:
                    video_data = json.loads(line)
                    videos.append({
                        'video_id': video_data.get('id'),
                        'title': video_data.get('title'),
                        'url': f"https://www.youtube.com/watch?v={video_data.get('id')}",
                        'duration': video_data.get('duration'),
                        'view_count': video_data.get('view_count'),
                        'upload_date': video_data.get('upload_date')
                    })
                except json.JSONDecodeError:
                    continue
        
        return videos
    
    except subprocess.CalledProcessError as e:
        print(f"Error running yt-dlp: {e}")
        print(f"Stderr: {e.stderr}")
        return []

def save_video_list(videos, filename="video_list.csv"):
    """Save video list to CSV file"""
    if not videos:
        print("No videos found!")
        return
    
    df = pd.DataFrame(videos)
    df.to_csv(filename, index=False)
    print(f"Saved {len(videos)} videos to {filename}")
    
    # Print some stats
    print(f"\nChannel Statistics:")
    print(f"Total videos: {len(videos)}")
    if df['duration'].notna().any():
        total_seconds = df['duration'].sum()
        hours = total_seconds // 3600
        print(f"Total duration: ~{hours} hours")
    
    return df

if __name__ == "__main__":
    # Create output directory
    output_dir = r"E:\HarmoziGPT\processed_data"
    os.makedirs(output_dir, exist_ok=True)
    
    # Get videos
    videos = get_channel_videos()
    
    # Save to CSV
    csv_path = os.path.join(output_dir, "alex_hormozi_videos.csv")
    df = save_video_list(videos, csv_path)
    
    if df is not None:
        print(f"\nFirst 5 videos:")
        print(df.head())