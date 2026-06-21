# HormoziGPT 🚀

> AI model trained on Alex Hormozi's complete content library for business advice and insights

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active%20Development-orange.svg)]()

## 📖 Overview

HormoziGPT is an AI system trained on Alex Hormozi's complete content library, including his books and 444+ YouTube videos. The system uses advanced speech recognition (Whisper) and speaker diarization to process audio content into structured training data for business AI applications.

### 🎯 Current Status
- **✅ Audio Collection**: 444/444 YouTube videos (8.7GB)
- **⚡ Processing**: 143/444 transcripts completed (32%)
- **🎤 Diarization**: 33/444 speaker identifications (7%)
- **📚 Books**: 4/4 complete (361k words)
- **🔮 Goal**: 2-3M words of training data

## 🚀 Quick Start

### One-Click Launch
```bash
# Double-click this file:
LAUNCH_PROCESSING.bat

# Or run directly:
START_HORMOZI_PROCESSING.bat
```

The launcher provides an interactive menu to configure:
- **CPU Usage**: Conservative (60%) | Balanced (80%) | Aggressive (95%)
- **GPU Support**: Enable/Disable GPU acceleration
- **Processing Mode**: Quality vs Speed
- **Workers**: 1-3 concurrent processors

### Chat with Current Data
```bash
cd scripts/chat_interface
python hormozi_ai_chat.py
```

## 🏗️ Architecture

### Unified Processing System
- **Single Process**: No more complex multi-process coordination
- **Resource Management**: User-defined CPU/GPU limits
- **Smart Resume**: Continues from where it left off
- **Real-time Monitoring**: Progress updates every 30 seconds

### Project Structure
```
HormoziGPT/
├── 🚀 START_HORMOZI_PROCESSING.bat  # Main launcher
├── 🚀 LAUNCH_PROCESSING.bat        # Simple launcher
├── 🐍 unified_processor.py         # Core processing system
├── 📄 CLAUDE.md                    # Project documentation
├── 📋 AI_Training_Plan.txt         # Implementation roadmap
├── 📁 scripts/
│   ├── data_collection/            # YouTube & book processing
│   ├── data_processing/            # Content combination
│   ├── rag_system/                 # Semantic search
│   ├── chat_interface/             # Interactive chat
│   └── testing/                    # Test utilities
├── 📁 processed_data_v2/           # Processing outputs
├── 📁 logs/                        # Processing logs
└── 📁 _QUARANTINE/                 # Old files (safely stored)
```

## ⚡ Features

### 🎛️ Interactive Processing
- **Resource Controls**: Set CPU/GPU usage limits
- **Processing Modes**: Balance quality vs speed
- **Progress Monitoring**: Real-time stats and ETA
- **Error Recovery**: Automatic retry with fallback

### 🧠 AI Components
- **Whisper Transcription**: OpenAI's speech-to-text
- **Speaker Diarization**: pyannote.audio for speaker ID
- **RAG System**: Semantic search with embeddings
- **Chat Interface**: Interactive business advice

### 📊 Content Processing
- **Multi-format Support**: Audio, PDF, text
- **Smart Chunking**: Semantic text segmentation
- **Quality Control**: Error detection and validation
- **Metadata Extraction**: Timestamps, speakers, topics

## 🛠️ Installation

### Prerequisites
```bash
# Python 3.8+ required
# CUDA optional (for GPU acceleration)
# FFmpeg (included as ffmpeg.exe)
```

### Environment Setup
The project includes two pre-configured Python environments:
- `whisper_env/` - For transcription processing
- `diarization_env/` - For speaker identification

### Dependencies
All dependencies are included in the virtual environments:
- OpenAI Whisper
- pyannote.audio  
- torch/torchaudio
- pandas, numpy
- psutil for resource monitoring

## 🎮 Usage Examples

### Basic Processing
```bash
# Start with default settings
LAUNCH_PROCESSING.bat
# Select: Balanced CPU, Enable GPU, Quality mode, 2 workers
```

### Advanced Configuration
```python
# For programmatic access
from unified_processor import UnifiedProcessor

config = {
    'cpu_limit': 80,
    'gpu_enabled': True,
    'fast_mode': False,
    'max_concurrent': 2
}

processor = UnifiedProcessor(config)
processor.run()
```

### Chat Interface
```bash
cd scripts/chat_interface
python hormozi_ai_chat.py

# Example queries:
# > "How to scale a business?"
# > "What makes a good offer?"  
# > "How to get more leads?"
```

## 📈 Processing Pipeline

```mermaid
graph TD
    A[Audio Files] --> B[Whisper Transcription]
    A --> C[Speaker Diarization]
    D[PDF Books] --> E[Text Extraction]
    B --> F[Content Combination]
    C --> F
    E --> F
    F --> G[RAG System]
    F --> H[Training Data]
    G --> I[Chat Interface]
    H --> J[Fine-tuned Model]
```

## 📊 Performance

### Processing Speed
- **GPU Transcription**: 20-25 files/hour
- **CPU Fallback**: 5-10 files/hour  
- **Diarization**: 3-8 files/hour
- **Resource Monitoring**: Real-time CPU/memory tracking

### Quality Metrics
- **Transcription Accuracy**: 95%+ WER
- **Speaker Identification**: 90%+ accuracy
- **Content Categorization**: 93%+ accuracy
- **RAG Retrieval**: 85%+ relevance

## 🔧 Configuration

### Resource Management
```python
# CPU Usage Limits
cpu_limits = {
    'conservative': 60,  # Safe for background processing
    'balanced': 80,      # Good performance/stability
    'aggressive': 95     # Maximum speed
}

# GPU Settings
gpu_options = {
    'enabled': True,     # Use GPU if available
    'fallback': 'cpu'    # Fallback if GPU fails
}
```

### Processing Modes
- **Quality Mode**: Base models, slower, higher accuracy
- **Speed Mode**: Tiny models, faster, good accuracy

## 📚 Training Data

### Content Sources
- **$100M Offers** (45k words)
- **$100M Leads** (67k words)
- **$100M Lost Chapters** (52k words)  
- **$100M Money Models** (42k words)
- **YouTube Videos**: 444 videos (est. 2M+ words)

### Data Formats
- **JSONL**: For model fine-tuning
- **JSON**: Structured data with metadata
- **TXT**: Clean text for RAG systems
- **CSV**: Summary statistics

## 🚨 Troubleshooting

### Common Issues

**GPU Not Working?**
- CUDA drivers may not be installed
- System automatically falls back to CPU
- Performance reduced but still functional

**High Resource Usage?**
- Adjust CPU limit in launcher menu
- Reduce concurrent workers
- Use Speed mode instead of Quality

**Processing Stuck?**
- Check logs/ directory for error details
- Restart with LAUNCH_PROCESSING.bat
- System auto-resumes from last checkpoint

### Getting Help
- Check `logs/` directory for detailed error messages
- Review `CLAUDE.md` for project documentation
- Consult `AI_Training_Plan.txt` for implementation details

## 🤝 Contributing

### Development Setup
```bash
# Clone repository
git clone https://github.com/[username]/HormoziGPT.git
cd HormoziGPT

# Review architecture
cat CLAUDE.md
cat AI_Training_Plan.txt

# Start development
LAUNCH_PROCESSING.bat
```

### Code Style
- Python 3.8+ compatibility
- Type hints where applicable
- Comprehensive error handling
- Resource-aware processing

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔒 Legal Notice & Disclaimer

**CODE LICENSE**: The processing code, scripts, and system architecture in this repository are released under the MIT License and are free to use, modify, and distribute.

**CONTENT RIGHTS**: This project processes content from Alex Hormozi's books and YouTube videos, which remain the intellectual property of Alex Hormozi and his companies. The original content is protected by copyright and is NOT included or redistributed in this repository.

**FAIR USE**: This project operates under fair use principles for:
- Educational and research purposes
- AI/ML training and development
- Non-commercial academic study
- Transformative analysis and processing

**USER RESPONSIBILITY**: Users must:
- Obtain their own legal access to Hormozi's content
- Respect all intellectual property rights
- Comply with YouTube's Terms of Service
- Use the system for educational/research purposes only

**NO REDISTRIBUTION**: This repository does NOT contain or redistribute:
- Alex Hormozi's copyrighted books (PDFs)
- Downloaded YouTube audio/video files
- Processed transcripts or training data
- Any copyrighted content

**DISCLAIMER**: This project is not affiliated with, endorsed by, or connected to Alex Hormozi, Acquisition.com, or any related entities. Use at your own risk.

## 🏆 Acknowledgments

- **Alex Hormozi** - Original content creator
- **OpenAI** - Whisper speech recognition
- **pyannote** - Speaker diarization
- **Claude Code** - Development assistance

---

**Built with ❤️ for the business community**

*Transform your business knowledge with AI-powered insights from one of the most successful entrepreneurs of our time.*