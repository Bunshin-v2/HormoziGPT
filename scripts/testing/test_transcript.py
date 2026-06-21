#!/usr/bin/env python3
"""
Test script to try downloading a few transcripts
"""
import pandas as pd
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound

def test_transcript_download():
    """Test downloading transcripts for first 5 videos"""
    
    # Load video list
    df = pd.read_csv(r"E:\HarmoziGPT\processed_data\alex_hormozi_videos.csv")
    
    # Test first 5 videos
    for index, row in df.head(5).iterrows():
        video_id = row['video_id']
        title = row['title']
        
        print(f"\nTesting video {index + 1}: {title[:50]}...")
        print(f"Video ID: {video_id}")
        
        try:
            # Try to get transcript
            ytt_api = YouTubeTranscriptApi()
            transcript = ytt_api.fetch(video_id)
            full_text = ' '.join([snippet.text for snippet in transcript])
            word_count = len(full_text.split())
            
            print(f"SUCCESS: {word_count} words")
            print(f"First 200 chars: {full_text[:200]}...")
            
        except TranscriptsDisabled:
            print("FAILED: Transcripts disabled")
        except NoTranscriptFound:
            print("FAILED: No transcript found")
        except Exception as e:
            print(f"FAILED: {str(e)}")

if __name__ == "__main__":
    test_transcript_download()