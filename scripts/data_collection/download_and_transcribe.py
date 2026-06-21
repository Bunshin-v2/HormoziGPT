#!/usr/bin/env python3
"""
Download Alex Hormozi YouTube videos and transcribe with Whisper
Handles all 457 videos with resume capability and progress tracking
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
import subprocess

# Add whisper path if installed locally
sys.path.insert(0, r"E:\HarmoziGPT\whisper_env")

class HormoziDownloader:
    def __init__(self):
        """Initialize the downloader"""
        self.base_dir = Path(r"E:\HarmoziGPT")
        self.audio_dir = self.base_dir / "audio_files"
        self.transcript_dir = self.base_dir / "youtube_transcripts"
        self.logs_dir = self.base_dir / "logs"
        self.processed_dir = self.base_dir / "processed_data"
        
        # Create directories
        for dir_path in [self.audio_dir, self.transcript_dir, self.logs_dir]:
            dir_path.mkdir(exist_ok=True)
        
        # Setup logging
        log_file = self.logs_dir / f"download_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Progress tracking
        self.progress_file = self.logs_dir / "download_progress.json"
        self.progress = self.load_progress()
        
        # Load video list
        self.video_list = self.load_video_list()
        self.logger.info(f"Loaded {len(self.video_list)} videos to process")
        
        # Check for Whisper
        self.whisper_available = self.check_whisper()
        
    def check_whisper(self):
        """Check if Whisper is available"""
        try:
            import whisper
            self.logger.info("Whisper is available for transcription")
            return True
        except ImportError:
            self.logger.warning("Whisper not available - will download audio only")
            self.logger.warning("You can transcribe later with: pip install openai-whisper")
            return False
    
    def load_progress(self):
        """Load progress from previous run"""
        if self.progress_file.exists():
            with open(self.progress_file, 'r') as f:
                progress = json.load(f)
                self.logger.info(f"Resuming from previous run: {progress['completed']} videos completed")
                return progress
        else:
            return {
                'completed': 0,
                'failed': 0,
                'processed_videos': [],
                'failed_videos': [],
                'start_time': datetime.now().isoformat()
            }
    
    def save_progress(self):
        """Save current progress"""
        self.progress['last_update'] = datetime.now().isoformat()
        with open(self.progress_file, 'w') as f:
            json.dump(self.progress, f, indent=2)
    
    def load_video_list(self):
        """Load the list of videos to process"""
        csv_file = self.processed_dir / "alex_hormozi_videos.csv"
        if not csv_file.exists():
            self.logger.error(f"Video list not found: {csv_file}")
            return []
        
        videos = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Skip videos already processed
                if row['video_id'] not in self.progress['processed_videos']:
                    videos.append(row)
        
        self.logger.info(f"Found {len(videos)} videos to process (skipping already completed)")
        return videos
    
    def download_audio(self, video_id, title, url):
        """Download audio for a single video"""
        try:
            # Clean filename
            safe_filename = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_filename = safe_filename[:100]  # Limit length
            
            output_path = self.audio_dir / f"{video_id}_{safe_filename}.%(ext)s"
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(output_path),
                'extractaudio': True,
                'audioformat': 'wav',
                'audio_quality': '192K',
                'writeinfojson': False,
                'writesubtitles': False,
                'writeautomaticsub': False,
                'ignoreerrors': True,
                'no_warnings': True
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # Find the downloaded file
            audio_files = list(self.audio_dir.glob(f"{video_id}_*"))
            if audio_files:
                return audio_files[0]
            else:
                self.logger.warning(f"Audio file not found after download: {video_id}")
                return None
                
        except Exception as e:
            self.logger.error(f"Failed to download audio for {video_id}: {e}")
            return None
    
    def transcribe_audio(self, audio_file, video_id, title, url):
        """Transcribe audio file with Whisper"""
        if not self.whisper_available:
            self.logger.info(f"Skipping transcription for {video_id} - Whisper not available")
            return None
        
        try:
            import whisper
            
            # Load Whisper model (use base model for speed vs accuracy balance)
            model = whisper.load_model("base")
            
            self.logger.info(f"Transcribing {video_id} - {title[:50]}...")
            result = model.transcribe(str(audio_file))
            
            # Save transcript
            transcript_file = self.transcript_dir / f"{video_id}.txt"
            with open(transcript_file, 'w', encoding='utf-8') as f:
                f.write(f"Title: {title}\\n")
                f.write(f"Video ID: {video_id}\\n")
                f.write(f"URL: {url}\\n")
                f.write(f"Transcribed: {datetime.now().isoformat()}\\n")
                f.write("\\n")
                f.write(result['text'])
            
            self.logger.info(f"Saved transcript: {transcript_file}")
            return transcript_file
            
        except Exception as e:
            self.logger.error(f"Failed to transcribe {video_id}: {e}")
            return None
        finally:
            # Clean up audio file to save space
            if audio_file and audio_file.exists():
                try:
                    audio_file.unlink()
                    self.logger.info(f"Cleaned up audio file: {audio_file}")
                except:
                    pass
    
    def process_video(self, video_info):
        """Process a single video - download and transcribe"""
        video_id = video_info['video_id']
        title = video_info['title']
        url = video_info['url']
        
        self.logger.info(f"Processing {video_id} - {title[:50]}...")
        
        # Check if transcript already exists
        existing_transcript = self.transcript_dir / f"{video_id}.txt"
        if existing_transcript.exists():
            self.logger.info(f"Transcript already exists, skipping: {video_id}")
            self.progress['processed_videos'].append(video_id)
            self.progress['completed'] += 1
            return True
        
        # Download audio
        audio_file = self.download_audio(video_id, title, url)
        if not audio_file:
            self.progress['failed_videos'].append(video_id)
            self.progress['failed'] += 1
            return False
        
        # Transcribe (if Whisper available)
        if self.whisper_available:
            transcript_file = self.transcribe_audio(audio_file, video_id, title, url)
            if not transcript_file:
                self.progress['failed_videos'].append(video_id)
                self.progress['failed'] += 1
                return False
        else:
            # Just save the audio file info for later transcription
            self.logger.info(f"Audio downloaded for later transcription: {audio_file}")
        
        # Mark as completed
        self.progress['processed_videos'].append(video_id)
        self.progress['completed'] += 1
        
        return True
    
    def run(self, batch_size=10):
        """Run the download and transcription process"""
        self.logger.info("="*60)
        self.logger.info("HORMOZI VIDEO DOWNLOADER & TRANSCRIBER")
        self.logger.info("="*60)
        self.logger.info(f"Total videos to process: {len(self.video_list)}")
        self.logger.info(f"Already completed: {self.progress['completed']}")
        self.logger.info(f"Whisper available: {self.whisper_available}")
        self.logger.info("="*60)
        
        start_time = time.time()
        
        for i, video_info in enumerate(self.video_list):
            try:
                self.logger.info(f"\\nProgress: {i+1}/{len(self.video_list)} ({((i+1)/len(self.video_list)*100):.1f}%)")
                
                success = self.process_video(video_info)
                
                # Save progress every few videos
                if (i + 1) % 5 == 0:
                    self.save_progress()
                    elapsed = time.time() - start_time
                    avg_time = elapsed / (i + 1)
                    remaining = (len(self.video_list) - i - 1) * avg_time
                    self.logger.info(f"Estimated time remaining: {remaining/3600:.1f} hours")
                
                # Small delay to be respectful
                time.sleep(1)
                
            except KeyboardInterrupt:
                self.logger.info("\\nInterrupted by user. Saving progress...")
                self.save_progress()
                break
            except Exception as e:
                self.logger.error(f"Unexpected error processing video {i}: {e}")
                continue
        
        # Final save
        self.save_progress()
        
        # Summary
        total_time = time.time() - start_time
        self.logger.info("\\n" + "="*60)
        self.logger.info("PROCESSING COMPLETE")
        self.logger.info("="*60)
        self.logger.info(f"Total time: {total_time/3600:.1f} hours")
        self.logger.info(f"Videos completed: {self.progress['completed']}")
        self.logger.info(f"Videos failed: {self.progress['failed']}")
        self.logger.info(f"Success rate: {self.progress['completed']/(self.progress['completed']+self.progress['failed'])*100:.1f}%")

def main():
    """Main function"""
    try:
        downloader = HormoziDownloader()
        downloader.run()
    except Exception as e:
        print(f"Failed to start downloader: {e}")
        return 1
    return 0

if __name__ == "__main__":
    exit(main())