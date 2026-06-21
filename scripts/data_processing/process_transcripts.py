#!/usr/bin/env python3
"""
Process downloaded transcripts into training-ready dataset
"""
import os
import json
import pandas as pd
import re
from tqdm import tqdm

def clean_transcript_text(text):
    """Clean transcript text for training"""
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Fix common transcript issues
    text = text.replace(' \n', '\n')
    text = text.replace('\n ', '\n')
    
    # Remove transcript artifacts
    text = re.sub(r'\[.*?\]', '', text)  # Remove [Music], [Applause] etc
    text = re.sub(r'\(.*?\)', '', text)  # Remove (inaudible) etc
    
    # Fix spacing around punctuation
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = re.sub(r'([,.!?])\s*([A-Z])', r'\1 \2', text)
    
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

def chunk_text(text, max_words=512, overlap=50):
    """Split text into chunks for training"""
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), max_words - overlap):
        chunk_words = words[i:i + max_words]
        if len(chunk_words) > 50:  # Skip very short chunks
            chunks.append(' '.join(chunk_words))
    
    return chunks

def process_transcript_file(file_path):
    """Process a single transcript file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split header from transcript
        lines = content.split('\n')
        
        # Extract metadata
        metadata = {}
        transcript_start = 0
        for i, line in enumerate(lines):
            if line.startswith('Title: '):
                metadata['title'] = line.replace('Title: ', '')
            elif line.startswith('Video ID: '):
                metadata['video_id'] = line.replace('Video ID: ', '')
            elif line.startswith('URL: '):
                metadata['url'] = line.replace('URL: ', '')
            elif line.startswith('Word Count: '):
                metadata['word_count'] = int(line.replace('Word Count: ', ''))
            elif line.strip() == '' and i > 0:
                transcript_start = i + 1
                break
        
        # Get transcript text
        transcript_text = '\n'.join(lines[transcript_start:])
        
        # Clean text
        cleaned_text = clean_transcript_text(transcript_text)
        
        # Create chunks
        chunks = chunk_text(cleaned_text)
        
        return {
            'success': True,
            'metadata': metadata,
            'full_text': cleaned_text,
            'chunks': chunks
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def create_training_dataset():
    """Create training dataset from all transcripts"""
    
    transcript_dir = r"E:\HarmoziGPT\youtube_transcripts"
    output_dir = r"E:\HarmoziGPT\processed_data"
    
    # Get all transcript files
    transcript_files = [f for f in os.listdir(transcript_dir) if f.endswith('.txt')]
    print(f"Processing {len(transcript_files)} transcript files...")
    
    # Process all files
    all_chunks = []
    all_metadata = []
    total_words = 0
    
    for filename in tqdm(transcript_files, desc="Processing transcripts"):
        file_path = os.path.join(transcript_dir, filename)
        result = process_transcript_file(file_path)
        
        if result['success']:
            metadata = result['metadata']
            chunks = result['chunks']
            
            # Add chunks with metadata
            for i, chunk in enumerate(chunks):
                all_chunks.append({
                    'video_id': metadata.get('video_id', ''),
                    'title': metadata.get('title', ''),
                    'url': metadata.get('url', ''),
                    'chunk_id': i,
                    'text': chunk,
                    'word_count': len(chunk.split())
                })
            
            all_metadata.append({
                'video_id': metadata.get('video_id', ''),
                'title': metadata.get('title', ''),
                'url': metadata.get('url', ''),
                'total_chunks': len(chunks),
                'total_words': len(result['full_text'].split())
            })
            
            total_words += len(result['full_text'].split())
    
    # Save chunks dataset
    chunks_df = pd.DataFrame(all_chunks)
    chunks_file = os.path.join(output_dir, "hormozi_chunks.csv")
    chunks_df.to_csv(chunks_file, index=False)
    
    # Save metadata
    metadata_df = pd.DataFrame(all_metadata)
    metadata_file = os.path.join(output_dir, "video_metadata.csv")
    metadata_df.to_csv(metadata_file, index=False)
    
    # Create JSONL for fine-tuning
    jsonl_file = os.path.join(output_dir, "hormozi_training.jsonl")
    with open(jsonl_file, 'w', encoding='utf-8') as f:
        for _, row in chunks_df.iterrows():
            training_example = {
                "messages": [
                    {"role": "user", "content": "What would Alex Hormozi say about this topic?"},
                    {"role": "assistant", "content": row['text']}
                ]
            }
            f.write(json.dumps(training_example, ensure_ascii=False) + '\n')
    
    # Create full text file
    full_text_file = os.path.join(output_dir, "hormozi_full_text.txt")
    with open(full_text_file, 'w', encoding='utf-8') as f:
        for _, row in chunks_df.iterrows():
            f.write(row['text'] + '\n\n')
    
    print(f"\n=== PROCESSING COMPLETE ===")
    print(f"Total videos processed: {len(all_metadata)}")
    print(f"Total text chunks: {len(all_chunks)}")
    print(f"Total words: {total_words:,}")
    print(f"Average words per chunk: {total_words // len(all_chunks) if all_chunks else 0}")
    print(f"\nFiles created:")
    print(f"- Chunks CSV: {chunks_file}")
    print(f"- Metadata CSV: {metadata_file}")
    print(f"- Training JSONL: {jsonl_file}")
    print(f"- Full text: {full_text_file}")
    
    return chunks_df, metadata_df

if __name__ == "__main__":
    chunks_df, metadata_df = create_training_dataset()