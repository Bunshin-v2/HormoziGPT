#!/usr/bin/env python3
"""
Create a RAG (Retrieval Augmented Generation) system using the processed transcripts
This will be more effective than fine-tuning for this use case.
"""
import os
import json
import pandas as pd
from pathlib import Path

def create_basic_rag_system():
    """Create a simple RAG system that can answer questions like Alex Hormozi"""
    
    print("Creating Alex Hormozi RAG System...")
    
    # Check if we have processed transcripts
    transcript_dir = Path("E:/HarmoziGPT/youtube_transcripts")
    processed_dir = Path("E:/HarmoziGPT/processed_data")
    
    # Count available transcript files
    transcript_files = list(transcript_dir.glob("*.txt"))
    print(f"Found {len(transcript_files)} transcript files")
    
    if len(transcript_files) == 0:
        print("No transcript files found yet. Please wait for download to complete.")
        return
    
    # For now, create a simple search-based system
    all_content = []
    
    print("Processing transcript files...")
    for transcript_file in transcript_files:
        try:
            with open(transcript_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Parse the file structure
            lines = content.split('\\n')
            
            # Extract metadata and transcript
            metadata = {}
            transcript_start = 0
            
            for i, line in enumerate(lines):
                if line.startswith('Title: '):
                    metadata['title'] = line.replace('Title: ', '')
                elif line.startswith('Video ID: '):
                    metadata['video_id'] = line.replace('Video ID: ', '')
                elif line.startswith('URL: '):
                    metadata['url'] = line.replace('URL: ', '')
                elif line.strip() == '' and i > 0:
                    transcript_start = i + 1
                    break
            
            # Get the actual transcript text
            transcript_text = '\\n'.join(lines[transcript_start:])
            
            # Split into chunks (simple approach)
            sentences = transcript_text.split('. ')
            current_chunk = ""
            
            for sentence in sentences:
                if len(current_chunk) + len(sentence) < 1000:  # Keep chunks under 1000 chars
                    current_chunk += sentence + ". "
                else:
                    if current_chunk.strip():
                        all_content.append({
                            'text': current_chunk.strip(),
                            'title': metadata.get('title', 'Unknown'),
                            'video_id': metadata.get('video_id', ''),
                            'url': metadata.get('url', ''),
                            'word_count': len(current_chunk.split())
                        })
                    current_chunk = sentence + ". "
            
            # Add the last chunk
            if current_chunk.strip():
                all_content.append({
                    'text': current_chunk.strip(),
                    'title': metadata.get('title', 'Unknown'),
                    'video_id': metadata.get('video_id', ''),
                    'url': metadata.get('url', ''),
                    'word_count': len(current_chunk.split())
                })
                
        except Exception as e:
            print(f"Error processing {transcript_file}: {e}")
            continue
    
    print(f"Created {len(all_content)} content chunks")
    
    # Save the processed chunks
    chunks_file = processed_dir / "hormozi_rag_chunks.json"
    with open(chunks_file, 'w', encoding='utf-8') as f:
        json.dump(all_content, f, ensure_ascii=False, indent=2)
    
    print(f"Saved RAG chunks to: {chunks_file}")
    
    # Create a simple search function
    search_script = processed_dir / "hormozi_search.py"
    with open(search_script, 'w', encoding='utf-8') as f:
        f.write('''#!/usr/bin/env python3
"""
Simple search function for Alex Hormozi content
"""
import json
import re
from pathlib import Path

def search_hormozi_content(query, max_results=5):
    """Search for relevant content based on query"""
    
    # Load the chunks
    chunks_file = Path(__file__).parent / "hormozi_rag_chunks.json"
    with open(chunks_file, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
    
    query_words = query.lower().split()
    results = []
    
    for chunk in chunks:
        text_lower = chunk['text'].lower()
        
        # Simple scoring based on word matches
        score = 0
        for word in query_words:
            if word in text_lower:
                score += text_lower.count(word)
        
        if score > 0:
            results.append({
                'score': score,
                'text': chunk['text'],
                'title': chunk['title'],
                'url': chunk['url']
            })
    
    # Sort by score and return top results
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:max_results]

def ask_hormozi(question):
    """Ask a question and get Alex Hormozi's perspective"""
    print(f"\\nQuestion: {question}")
    print("\\nAlex Hormozi's relevant content:\\n" + "="*50)
    
    results = search_hormozi_content(question)
    
    if not results:
        print("No relevant content found for this question.")
        return
    
    for i, result in enumerate(results, 1):
        print(f"\\n[{i}] From: {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Content: {result['text'][:500]}{'...' if len(result['text']) > 500 else ''}")

if __name__ == "__main__":
    # Example usage
    ask_hormozi("How to scale a business?")
    ask_hormozi("What is the best marketing strategy?")
    ask_hormozi("How to increase revenue?")
''')
    
    print(f"Created search script: {search_script}")
    
    # Calculate some stats
    total_words = sum(chunk['word_count'] for chunk in all_content)
    unique_videos = len(set(chunk['video_id'] for chunk in all_content))
    
    print(f"\\n=== RAG SYSTEM STATS ===")
    print(f"Total chunks: {len(all_content)}")
    print(f"Total words: {total_words:,}")
    print(f"Unique videos processed: {unique_videos}")
    print(f"Average words per chunk: {total_words // len(all_content) if all_content else 0}")
    
    print("\\nRAG system created! You can now:")
    print("1. Run: python processed_data/hormozi_search.py")
    print("2. Use the search functions to find relevant content")
    print("3. Build on this foundation for more advanced AI features")

if __name__ == "__main__":
    create_basic_rag_system()