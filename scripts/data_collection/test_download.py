#!/usr/bin/env python3
"""
Test script to download and process just a few videos first
"""
import sys
import os
sys.path.append(r"E:\HarmoziGPT\scripts\data_collection")

from download_and_transcribe import HormoziDownloader

def test_downloader():
    """Test the downloader with just the first 3 videos"""
    print("Testing downloader with first 3 videos...")
    
    downloader = HormoziDownloader()
    
    # Limit to first 3 videos for testing
    test_videos = downloader.video_list[:3]
    downloader.video_list = test_videos
    
    print(f"Testing with {len(test_videos)} videos:")
    for i, video in enumerate(test_videos, 1):
        print(f"  {i}. {video['title'][:60]}...")
    
    print("\nStarting test run...")
    downloader.run()
    
    print("\nTest completed! Check the logs and audio_files directories.")

if __name__ == "__main__":
    test_downloader()