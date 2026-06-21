#!/usr/bin/env python3
"""
Script to download transcripts from Alex Hormozi's YouTube videos
"""
import pandas as pd
import os
import json
import time
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from tqdm import tqdm
import re

def extract_video_id(url):
    """Extract video ID from YouTube URL"""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
        r'([a-zA-Z0-9_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def download_transcript(video_id, title="Unknown"):
    """Download transcript for a single video"""
    try:
        # Try to get transcript (prefer English)
        ytt_api = YouTubeTranscriptApi()
        transcript = ytt_api.fetch(video_id)
        
        # Combine all transcript text
        full_text = ' '.join([snippet.text for snippet in transcript])
        
        return {
            'success': True,
            'transcript': full_text,
            'word_count': len(full_text.split()),
            'duration': transcript[-1].start + transcript[-1].duration if transcript else 0
        }
        
    except TranscriptsDisabled:
        return {'success': False, 'error': 'Transcripts disabled'}
    except NoTranscriptFound:
        return {'success': False, 'error': 'No transcript found'}
    except Exception as e:
        return {'success': False, 'error': str(e)}

def download_all_transcripts(csv_file):
    """Download transcripts for all videos in the CSV"""
    
    # Load video list
    df = pd.read_csv(csv_file)
    print(f"Loading {len(df)} videos from {csv_file}")
    
    # Create output directory
    transcript_dir = r"E:\HarmoziGPT\youtube_transcripts"
    os.makedirs(transcript_dir, exist_ok=True)
    
    # Track results
    results = []
    successful_downloads = 0
    failed_downloads = 0
    total_words = 0
    
    # Process each video with progress bar
    for index, row in tqdm(df.iterrows(), total=len(df), desc="Downloading transcripts"):
        video_id = row['video_id']
        title = row['title']
        
        # Skip if already processed
        transcript_file = os.path.join(transcript_dir, f"{video_id}.txt")
        if os.path.exists(transcript_file):
            continue
            
        # Download transcript
        result = download_transcript(video_id, title)
        
        if result['success']:
            # Save transcript to file
            with open(transcript_file, 'w', encoding='utf-8') as f:
                f.write(f"Title: {title}\n")
                f.write(f"Video ID: {video_id}\n")
                f.write(f"URL: https://www.youtube.com/watch?v={video_id}\n")
                f.write(f"Word Count: {result['word_count']}\n\n")
                f.write(result['transcript'])
            
            successful_downloads += 1
            total_words += result['word_count']
            
            # Save metadata
            results.append({
                'video_id': video_id,
                'title': title,
                'success': True,
                'word_count': result['word_count'],
                'error': None
            })
        else:
            failed_downloads += 1
            results.append({
                'video_id': video_id,
                'title': title,
                'success': False,
                'word_count': 0,
                'error': result['error']
            })
        
        # Small delay to be respectful
        time.sleep(0.1)
        
        # Print progress every 50 videos
        if (index + 1) % 50 == 0:
            print(f"Progress: {successful_downloads} successful, {failed_downloads} failed")
    
    # Save results
    results_df = pd.DataFrame(results)
    results_file = os.path.join(r"E:\HarmoziGPT\processed_data", "transcript_results.csv")
    results_df.to_csv(results_file, index=False)
    
    # Print final stats
    print(f"\n=== DOWNLOAD COMPLETE ===")
    print(f"Successful downloads: {successful_downloads}")
    print(f"Failed downloads: {failed_downloads}")
    print(f"Total words extracted: {total_words:,}")
    print(f"Results saved to: {results_file}")
    
    return results_df

if __name__ == "__main__":
    csv_file = r"E:\HarmoziGPT\processed_data\alex_hormozi_videos.csv"
    results = download_all_transcripts(csv_file)