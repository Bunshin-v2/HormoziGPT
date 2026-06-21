#!/usr/bin/env python3
"""
Download all 444 remaining Hormozi videos as audio files
Run this in the background - it will take ~8-12 hours
"""
import os
import sys
import csv
import json
import time
import logging
from pathlib import Path
from datetime import datetime
import yt_dlp

class AudioDownloader:
    def __init__(self):
        """Initialize the audio downloader"""
        self.base_dir = Path(r"E:\HarmoziGPT")
        self.audio_dir = self.base_dir / "audio_files"
        self.transcript_dir = self.base_dir / "youtube_transcripts"
        self.logs_dir = self.base_dir / "logs"
        self.processed_dir = self.base_dir / "processed_data"
        
        # Create directories
        for dir_path in [self.audio_dir, self.transcript_dir, self.logs_dir]:
            dir_path.mkdir(exist_ok=True)
        
        # Setup logging
        self.log_file = self.logs_dir / f"audio_download_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Progress tracking
        self.progress_file = self.logs_dir / "audio_download_progress.json"
        self.progress = self.load_progress()
        
        # Load video list
        self.video_list = self.load_unprocessed_videos()
        
    def load_progress(self):
        """Load progress from previous run"""
        if self.progress_file.exists():
            with open(self.progress_file, 'r') as f:
                progress = json.load(f)
                self.logger.info(f"Resuming from previous run: {progress['completed']} completed, {progress['failed']} failed")
                return progress
        else:
            return {
                'completed': 0,
                'failed': 0,
                'skipped': 0,
                'processed_videos': [],
                'failed_videos': [],
                'start_time': datetime.now().isoformat()
            }
    
    def save_progress(self):
        """Save current progress"""
        self.progress['last_update'] = datetime.now().isoformat()
        with open(self.progress_file, 'w') as f:
            json.dump(self.progress, f, indent=2)
    
    def load_unprocessed_videos(self):
        """Load videos that need audio downloaded"""
        csv_file = self.processed_dir / "alex_hormozi_videos.csv"
        if not csv_file.exists():
            self.logger.error(f"Video list not found: {csv_file}")
            return []
        
        # Get existing transcript video IDs
        existing_transcript_ids = set()
        for transcript_file in self.transcript_dir.glob("*.txt"):
            video_id = transcript_file.stem
            existing_transcript_ids.add(video_id)
        
        # Get existing audio video IDs  
        existing_audio_ids = set()
        for audio_file in self.audio_dir.glob("*.webm"):
            # Extract video ID from filename (first part before underscore)
            video_id = audio_file.stem.split('_')[0]
            existing_audio_ids.add(video_id)
        
        # Load videos that don't have transcripts OR audio
        videos = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                video_id = row['video_id']
                # Skip if already processed or in previous runs
                if (video_id not in existing_transcript_ids and 
                    video_id not in existing_audio_ids and
                    video_id not in self.progress['processed_videos']):
                    videos.append(row)
        
        self.logger.info(f"Found {len(existing_transcript_ids)} existing transcripts")
        self.logger.info(f"Found {len(existing_audio_ids)} existing audio files")
        self.logger.info(f"Need to download {len(videos)} more videos")
        return videos
    
    def download_single_audio(self, video_info):
        """Download audio for a single video"""
        video_id = video_info['video_id']
        title = video_info['title']
        url = video_info['url']
        
        try:
            # Clean filename - keep it short and safe
            safe_filename = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_filename = safe_filename[:50]  # Keep it short
            
            output_path = self.audio_dir / f"{video_id}_{safe_filename}.%(ext)s"
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(output_path),
                'extractaudio': False,  # Keep as webm to save processing time
                'audio_quality': '128K',  # Good balance of quality/size
                'writeinfojson': False,
                'writesubtitles': False,
                'writeautomaticsub': False,
                'ignoreerrors': True,
                'no_warnings': True,
                'retries': 3,
                'sleep_interval': 1,
                'max_sleep_interval': 5,
            }
            
            self.logger.info(f"Downloading: {video_id} - {title[:40]}...")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Check if file was created
            audio_files = list(self.audio_dir.glob(f"{video_id}_*"))
            if audio_files:
                file_size = audio_files[0].stat().st_size / (1024*1024)
                self.logger.info(f"Success: {audio_files[0].name} ({file_size:.1f} MB)")
                return True
            else:
                self.logger.warning(f"No audio file found after download: {video_id}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to download {video_id}: {e}")
            return False
    
    def run(self, delay_between_downloads=2):
        """Run the audio download process"""
        self.logger.info("=" * 60)
        self.logger.info("HORMOZI AUDIO DOWNLOADER")
        self.logger.info("=" * 60)
        self.logger.info(f"Videos to download: {len(self.video_list)}")
        self.logger.info(f"Estimated time: {len(self.video_list) * 0.5 / 60:.1f} - {len(self.video_list) * 1.5 / 60:.1f} hours")
        self.logger.info(f"Log file: {self.log_file}")
        self.logger.info("=" * 60)
        
        if not self.video_list:
            self.logger.info("No videos to download! All done.")
            return
        
        start_time = time.time()
        
        for i, video_info in enumerate(self.video_list):
            try:
                video_id = video_info['video_id']
                
                # Progress info
                percent = (i + 1) / len(self.video_list) * 100
                self.logger.info(f"Progress: {i + 1}/{len(self.video_list)} ({percent:.1f}%)")
                
                # Download
                success = self.download_single_audio(video_info)
                
                # Update progress
                if success:
                    self.progress['completed'] += 1
                    self.progress['processed_videos'].append(video_id)
                else:
                    self.progress['failed'] += 1
                    self.progress['failed_videos'].append(video_id)
                
                # Save progress periodically
                if (i + 1) % 10 == 0:
                    self.save_progress()
                    elapsed = time.time() - start_time
                    avg_time = elapsed / (i + 1)
                    remaining_time = (len(self.video_list) - i - 1) * avg_time
                    self.logger.info(f"Estimated time remaining: {remaining_time / 3600:.1f} hours")
                    
                    # Show disk usage
                    audio_files = list(self.audio_dir.glob("*.webm"))
                    if audio_files:
                        total_size = sum(f.stat().st_size for f in audio_files) / (1024**3)  # GB
                        self.logger.info(f"Audio files: {len(audio_files)}, Total size: {total_size:.1f} GB")
                
                # Delay between downloads to be respectful
                time.sleep(delay_between_downloads)
                
            except KeyboardInterrupt:
                self.logger.info("Interrupted by user. Saving progress...")
                self.save_progress()
                break
            except Exception as e:
                self.logger.error(f"Unexpected error on video {i}: {e}")
                continue
        
        # Final save and summary
        self.save_progress()
        
        total_time = time.time() - start_time
        self.logger.info("=" * 60)
        self.logger.info("DOWNLOAD COMPLETE")
        self.logger.info("=" * 60)
        self.logger.info(f"Total time: {total_time / 3600:.1f} hours")
        self.logger.info(f"Completed: {self.progress['completed']}")
        self.logger.info(f"Failed: {self.progress['failed']}")
        self.logger.info(f"Success rate: {self.progress['completed'] / (self.progress['completed'] + self.progress['failed']) * 100:.1f}%")
        
        # Show final disk usage
        audio_files = list(self.audio_dir.glob("*.webm"))
        if audio_files:
            total_size = sum(f.stat().st_size for f in audio_files) / (1024**3)  # GB
            self.logger.info(f"Final: {len(audio_files)} audio files, {total_size:.1f} GB total")

def main():
    """Main function"""
    try:
        downloader = AudioDownloader()
        downloader.run(delay_between_downloads=2)
    except Exception as e:
        print(f"Failed to start audio downloader: {e}")
        return 1
    return 0

if __name__ == "__main__":
    exit(main())