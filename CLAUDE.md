# HormoziGPT - Claude Configuration

## Project Overview
Building an AI model trained on Alex Hormozi's content to answer business questions in his style.

## Current Status
- **Content Collected**: All 444 YouTube audio files downloaded (8.7GB)
- **Processing**: 143/444 transcripts completed, 33/444 diarizations completed
- **System**: Unified processing system with resource management

## Clean Project Structure
```
E:\HarmoziGPT\
├── 📁 scripts/
│   ├── data_collection/     # YouTube downloading & URL extraction
│   ├── data_processing/     # Content combination & book extraction  
│   ├── rag_system/         # RAG implementation
│   ├── chat_interface/     # Chat system
│   └── testing/            # Test utilities
├── 📁 Alex Harmozi Books/  # 4 PDF books (✅ extracted)
├── 📁 audio_files/         # 444 YouTube audio files (✅ complete)
├── 📁 processed_data_v2/   # Current processing outputs
│   ├── transcripts/        # Whisper transcription results
│   └── diarization/        # Speaker identification results
├── 📁 logs/                # Processing logs
├── 📁 whisper_env/         # Python environment for transcription
├── 📁 diarization_env/     # Python environment for diarization
├── 📁 _QUARANTINE/         # Old/redundant files (safely stored)
├── 🚀 START_HORMOZI_PROCESSING.bat  # MAIN LAUNCHER
├── 🚀 LAUNCH_PROCESSING.bat        # Simple launcher
├── 🐍 unified_processor.py         # Unified processing system
├── 📄 AI_Training_Plan.txt         # Detailed implementation plan
└── 🔧 ffmpeg.exe                   # Audio processing tool
```

## How to Use the System

### **🚀 Start Processing (Primary Method)**
```bash
# Double-click this file or run:
LAUNCH_PROCESSING.bat

# Or directly:
START_HORMOZI_PROCESSING.bat
```

**Interactive Menu Options:**
- **CPU Limit**: Conservative (60%) | Balanced (80%) | Aggressive (95%)
- **GPU Usage**: Enable GPU | CPU Only
- **Processing Mode**: Quality (slower) | Speed (faster)  
- **Workers**: 1-3 concurrent workers

### **📊 Current Chat System**
```bash
cd "E:\HarmoziGPT\scripts\chat_interface"
python hormozi_ai_chat.py
```

## Processing Progress
- **Audio Files**: 444/444 complete (8.7GB)
- **Transcriptions**: 143/444 complete (32%)
- **Diarizations**: 33/444 complete (7%) 
- **Books Extracted**: 4/4 complete (361k words)

## Next Steps (Priority Order)
1. **Complete Processing**: Run unified system to finish remaining 301 transcripts
2. **Combine All Data**: Process into training datasets
3. **Implement RAG**: Build semantic search system
4. **Train Model**: Fine-tune or use RAG approach

## Key Features
- ✅ **Unified Processing**: Single system handles everything
- ✅ **Resource Management**: CPU/GPU usage controls
- ✅ **Smart Resume**: Continues from where it left off
- ✅ **Real-time Monitoring**: Progress updates and resource tracking
- ✅ **Clean Architecture**: No redundant files or processes

## Quarantined Items
Moved to `_QUARANTINE/` for safety:
- Old batch processing files
- Individual processing scripts (replaced by unified system)
- Redundant data directories  
- Cache and temporary files

## Training Data Available
- **Books**: 4 complete books (361k words)
- **Audio**: 444 YouTube videos (8.7GB)
- **Transcripts**: 143 completed, 301 in progress
- **Estimated Total**: 2-3M words when complete


please also read E:\HarmoziGPT\AI_Training_Plan.txt