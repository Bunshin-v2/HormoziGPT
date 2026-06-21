#!/usr/bin/env python3
"""
Unified HormoziGPT Processing System
Single process that handles Whisper transcription and diarization with resource controls
"""
import os
import sys
import json
import time
import logging
import threading
import queue
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import psutil

class UnifiedProcessor:
    def __init__(self, config: Dict):
        """Initialize the unified processor with user configuration"""
        self.config = config
        self.base_dir = Path(r"E:\HarmoziGPT")
        self.audio_dir = self.base_dir / "audio_files"
        self.output_dir = self.base_dir / "processed_data_v2"
        self.logs_dir = self.base_dir / "logs"
        
        # Create directories
        (self.output_dir / "transcripts" / "json").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "diarization").mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        log_file = self.logs_dir / f"unified_processing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Resource management
        self.cpu_limit = config.get('cpu_limit', 80)  # CPU usage percentage limit
        self.gpu_enabled = config.get('gpu_enabled', True)
        self.max_concurrent = config.get('max_concurrent', 2)
        
        # Work queues
        self.whisper_queue = queue.Queue()
        self.diarization_queue = queue.Queue()
        
        # Progress tracking
        self.stats = {
            'transcripts_completed': 0,
            'transcripts_failed': 0,
            'diarizations_completed': 0,
            'diarizations_failed': 0,
            'start_time': datetime.now(),
            'files_processed': []
        }
        
        # Initialize processing components
        self.init_whisper()
        self.init_diarization()
        self.load_work_items()
        
    def init_whisper(self):
        """Initialize Whisper components"""
        try:
            # Add whisper to path
            sys.path.insert(0, str(self.base_dir / "whisper_env"))
            import whisper
            
            # Check device availability
            self.whisper_device = "cpu"
            if self.gpu_enabled:
                try:
                    import torch
                    if torch.cuda.is_available():
                        self.whisper_device = "cuda"
                        self.logger.info(f"GPU available for Whisper: {torch.cuda.get_device_name(0)}")
                    else:
                        self.logger.info("CUDA not available, using CPU for Whisper")
                except ImportError:
                    self.logger.info("PyTorch not available, using CPU for Whisper")
            
            # Load model
            model_size = "tiny" if self.config.get('fast_mode', False) else "base"
            self.logger.info(f"Loading Whisper {model_size} model on {self.whisper_device}...")
            self.whisper_model = whisper.load_model(model_size, device=self.whisper_device)
            self.logger.info("Whisper model loaded successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Whisper: {e}")
            self.whisper_model = None
            
    def init_diarization(self):
        """Initialize diarization components"""
        try:
            # Try to import pyannote
            from pyannote.audio import Pipeline
            
            self.diarization_pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization",
                use_auth_token=None  # You might need a HuggingFace token
            )
            self.logger.info("Diarization pipeline loaded successfully")
            
        except Exception as e:
            self.logger.warning(f"Could not load diarization pipeline: {e}")
            self.logger.info("Diarization will be disabled")
            self.diarization_pipeline = None
            
    def load_work_items(self):
        """Load audio files that need processing"""
        audio_files = list(self.audio_dir.glob("*.webm"))
        
        for audio_file in audio_files:
            video_id = audio_file.stem
            
            # Check for existing transcripts
            transcript_file = self.output_dir / "transcripts" / "json" / f"{video_id}.json"
            if not transcript_file.exists():
                self.whisper_queue.put(audio_file)
                
            # Check for existing diarization
            diarization_file = self.output_dir / "diarization" / f"{video_id}.json"
            if not diarization_file.exists() and self.diarization_pipeline:
                self.diarization_queue.put(audio_file)
        
        self.logger.info(f"Loaded {self.whisper_queue.qsize()} files for transcription")
        self.logger.info(f"Loaded {self.diarization_queue.qsize()} files for diarization")
        
    def check_resources(self) -> bool:
        """Check if system resources are within limits"""
        cpu_percent = psutil.cpu_percent(interval=1)
        if cpu_percent > self.cpu_limit:
            return False
        return True
        
    def process_whisper_file(self, audio_file: Path) -> bool:
        """Process a single file with Whisper"""
        try:
            video_id = audio_file.stem
            output_file = self.output_dir / "transcripts" / "json" / f"{video_id}.json"
            
            self.logger.info(f"Transcribing: {audio_file.name}")
            
            # Transcribe with Whisper
            result = self.whisper_model.transcribe(
                str(audio_file),
                language="en",
                word_timestamps=True,
                fp16=False  # Use FP32 for CPU compatibility
            )
            
            # Save results
            output_data = {
                'video_id': video_id,
                'file_name': audio_file.name,
                'transcription': result,
                'processed_at': datetime.now().isoformat(),
                'model_size': "base" if not self.config.get('fast_mode', False) else "tiny",
                'device': self.whisper_device
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
                
            self.stats['transcripts_completed'] += 1
            self.stats['files_processed'].append(video_id)
            self.logger.info(f"✓ Completed transcription: {video_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"✗ Failed transcription {audio_file.name}: {e}")
            self.stats['transcripts_failed'] += 1
            return False
            
    def process_diarization_file(self, audio_file: Path) -> bool:
        """Process a single file with diarization"""
        try:
            video_id = audio_file.stem
            output_file = self.output_dir / "diarization" / f"{video_id}.json"
            
            self.logger.info(f"Diarizing: {audio_file.name}")
            
            # Run diarization
            diarization = self.diarization_pipeline(str(audio_file))
            
            # Convert to serializable format
            segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segments.append({
                    'start': float(turn.start),
                    'end': float(turn.end),
                    'speaker': speaker
                })
            
            # Save results
            output_data = {
                'video_id': video_id,
                'file_name': audio_file.name,
                'segments': segments,
                'processed_at': datetime.now().isoformat()
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
                
            self.stats['diarizations_completed'] += 1
            self.logger.info(f"✓ Completed diarization: {video_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"✗ Failed diarization {audio_file.name}: {e}")
            self.stats['diarizations_failed'] += 1
            return False
            
    def worker_thread(self, worker_type: str):
        """Worker thread for processing files"""
        if worker_type == "whisper":
            work_queue = self.whisper_queue
            process_func = self.process_whisper_file
        elif worker_type == "diarization":
            work_queue = self.diarization_queue
            process_func = self.process_diarization_file
        else:
            return
            
        while True:
            try:
                # Check resource limits
                if not self.check_resources():
                    self.logger.info(f"{worker_type} worker waiting for resources...")
                    time.sleep(10)
                    continue
                    
                # Get work item
                try:
                    audio_file = work_queue.get(timeout=5)
                except queue.Empty:
                    break
                    
                # Process the file
                success = process_func(audio_file)
                work_queue.task_done()
                
                # Brief pause between files
                time.sleep(2)
                
            except Exception as e:
                self.logger.error(f"Worker {worker_type} error: {e}")
                break
                
    def print_status(self):
        """Print current processing status"""
        elapsed = datetime.now() - self.stats['start_time']
        whisper_remaining = self.whisper_queue.qsize()
        diarization_remaining = self.diarization_queue.qsize() if self.diarization_pipeline else 0
        
        print(f"\n{'='*60}")
        print(f"HORMOZI PROCESSING STATUS")
        print(f"{'='*60}")
        print(f"Runtime: {elapsed}")
        print(f"CPU Usage: {psutil.cpu_percent()}%")
        print(f"Memory Usage: {psutil.virtual_memory().percent}%")
        print(f"")
        print(f"TRANSCRIPTION:")
        print(f"  Completed: {self.stats['transcripts_completed']}")
        print(f"  Failed: {self.stats['transcripts_failed']}")
        print(f"  Remaining: {whisper_remaining}")
        print(f"")
        if self.diarization_pipeline:
            print(f"DIARIZATION:")
            print(f"  Completed: {self.stats['diarizations_completed']}")
            print(f"  Failed: {self.stats['diarizations_failed']}")
            print(f"  Remaining: {diarization_remaining}")
        else:
            print(f"DIARIZATION: Disabled (no pipeline available)")
        print(f"{'='*60}")
        
    def run(self):
        """Run the unified processing system"""
        self.logger.info("="*60)
        self.logger.info("STARTING UNIFIED HORMOZI PROCESSING")
        self.logger.info("="*60)
        self.logger.info(f"CPU Limit: {self.cpu_limit}%")
        self.logger.info(f"GPU Enabled: {self.gpu_enabled}")
        self.logger.info(f"Max Concurrent: {self.max_concurrent}")
        self.logger.info(f"Whisper Device: {getattr(self, 'whisper_device', 'N/A')}")
        self.logger.info(f"Diarization: {'Enabled' if self.diarization_pipeline else 'Disabled'}")
        self.logger.info("="*60)
        
        if not self.whisper_model:
            self.logger.error("No processing components available. Exiting.")
            return
            
        # Start worker threads
        threads = []
        
        # Always start whisper workers
        for i in range(min(self.max_concurrent, 2)):
            thread = threading.Thread(target=self.worker_thread, args=("whisper",))
            thread.daemon = True
            thread.start()
            threads.append(thread)
            
        # Start diarization worker if available
        if self.diarization_pipeline and self.max_concurrent > 1:
            thread = threading.Thread(target=self.worker_thread, args=("diarization",))
            thread.daemon = True
            thread.start()
            threads.append(thread)
            
        # Status monitoring
        try:
            while any(t.is_alive() for t in threads):
                self.print_status()
                time.sleep(30)  # Update every 30 seconds
                
        except KeyboardInterrupt:
            self.logger.info("Processing interrupted by user")
            
        # Final status
        self.print_status()
        self.logger.info("Processing complete!")


def get_user_config():
    """Interactive configuration menu"""
    print("\n" + "="*60)
    print("HORMOZI PROCESSING CONFIGURATION")
    print("="*60)
    
    config = {}
    
    # CPU Usage Limit
    print("\n1. CPU Usage Limit:")
    print("   1) Conservative (60% max)")
    print("   2) Balanced (80% max)")  
    print("   3) Aggressive (95% max)")
    
    while True:
        choice = input("\nSelect CPU usage (1-3): ").strip()
        if choice == "1":
            config['cpu_limit'] = 60
            break
        elif choice == "2":
            config['cpu_limit'] = 80
            break
        elif choice == "3":
            config['cpu_limit'] = 95
            break
        print("Invalid choice. Please enter 1, 2, or 3.")
    
    # GPU Usage
    print("\n2. GPU Usage:")
    print("   1) Enable GPU (if available)")
    print("   2) CPU only")
    
    while True:
        choice = input("\nSelect GPU usage (1-2): ").strip()
        if choice == "1":
            config['gpu_enabled'] = True
            break
        elif choice == "2":
            config['gpu_enabled'] = False
            break
        print("Invalid choice. Please enter 1 or 2.")
    
    # Processing Mode
    print("\n3. Processing Mode:")
    print("   1) Quality (base models, slower)")
    print("   2) Speed (tiny models, faster)")
    
    while True:
        choice = input("\nSelect mode (1-2): ").strip()
        if choice == "1":
            config['fast_mode'] = False
            break
        elif choice == "2":
            config['fast_mode'] = True
            break
        print("Invalid choice. Please enter 1 or 2.")
    
    # Concurrent Workers
    print("\n4. Concurrent Workers:")
    print("   1) Single worker (lowest resource usage)")
    print("   2) Two workers (balanced)")
    print("   3) Three workers (higher resource usage)")
    
    while True:
        choice = input("\nSelect workers (1-3): ").strip()
        if choice == "1":
            config['max_concurrent'] = 1
            break
        elif choice == "2":
            config['max_concurrent'] = 2
            break
        elif choice == "3":
            config['max_concurrent'] = 3
            break
        print("Invalid choice. Please enter 1, 2, or 3.")
    
    # Summary
    print("\n" + "="*60)
    print("CONFIGURATION SUMMARY:")
    print(f"  CPU Limit: {config['cpu_limit']}%")
    print(f"  GPU: {'Enabled' if config['gpu_enabled'] else 'CPU Only'}")
    print(f"  Mode: {'Quality' if not config['fast_mode'] else 'Speed'}")
    print(f"  Workers: {config['max_concurrent']}")
    print("="*60)
    
    confirm = input("\nProceed with this configuration? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Configuration cancelled.")
        return None
        
    return config


if __name__ == "__main__":
    try:
        # Get user configuration
        config = get_user_config()
        if not config:
            sys.exit(0)
            
        # Start processing
        processor = UnifiedProcessor(config)
        processor.run()
        
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)