#!/usr/bin/env python3
"""
Combine all Alex Hormozi content (books + YouTube transcripts) into training datasets
"""
import os
import json
from pathlib import Path
import pandas as pd
from datetime import datetime

def combine_all_content():
    """Combine books and YouTube transcripts into comprehensive dataset"""
    
    processed_dir = Path(r"E:\HarmoziGPT\processed_data")
    transcripts_dir = Path(r"E:\HarmoziGPT\youtube_transcripts")
    
    all_content = []
    total_words = 0
    
    print("COMBINING ALL ALEX HORMOZI CONTENT")
    print("="*50)
    
    # 1. Add all books
    print("\n1. Processing Books...")
    book_files = [
        "$100M_OFFERS.txt",
        "100M_Leads_How_to_Get_Strangers_To_Want_To_Buy_Your_Stuff_by_Alex_Hormozi.txt", 
        "100M_Lost_Chapters_by_Alex_Hormozi.txt",
        "100M-Money-Models-How-to-Make-Money-Alex-Hormozi.txt"
    ]
    
    for book_file in book_files:
        book_path = processed_dir / book_file
        if book_path.exists():
            with open(book_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract book title from filename
            book_title = book_file.replace('.txt', '').replace('_', ' ')
            
            # Count words (skip header lines)
            lines = content.split('\n')
            text_start = 3  # Skip "Book:", "Word Count:", "===" lines
            actual_content = '\n'.join(lines[text_start:])
            word_count = len(actual_content.split())
            
            all_content.append({
                'source': 'book',
                'title': book_title,
                'content': actual_content,
                'word_count': word_count,
                'url': f"Book: {book_title}"
            })
            
            total_words += word_count
            print(f"  + {book_title}: {word_count:,} words")
    
    # 2. Add all YouTube transcripts
    print(f"\n2. Processing YouTube Transcripts...")
    transcript_files = list(transcripts_dir.glob("*.txt"))
    
    for transcript_file in transcript_files:
        with open(transcript_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse transcript file
        lines = content.split('\n')
        
        title = ""
        video_id = ""
        url = ""
        
        # Extract metadata
        for i, line in enumerate(lines):
            if line.startswith('Title: '):
                title = line.replace('Title: ', '')
            elif line.startswith('Video ID: '):
                video_id = line.replace('Video ID: ', '')
            elif line.startswith('URL: '):
                url = line.replace('URL: ', '')
            elif line.strip() == '' and i > 0:
                # Start of actual transcript
                transcript_text = '\n'.join(lines[i+1:])
                break
        
        if transcript_text.strip():
            word_count = len(transcript_text.split())
            
            all_content.append({
                'source': 'youtube',
                'title': title or f"Video {video_id}",
                'content': transcript_text,
                'word_count': word_count,
                'url': url,
                'video_id': video_id
            })
            
            total_words += word_count
            print(f"  + {title[:50]}...: {word_count:,} words")
    
    print(f"\n3. Creating Combined Dataset...")
    print(f"  Total sources: {len(all_content)}")
    print(f"  Total words: {total_words:,}")
    
    # Sort by word count (longest first)
    all_content.sort(key=lambda x: x['word_count'], reverse=True)
    
    # 4. Create different output formats
    
    # A. Full text file (for RAG)
    full_text_file = processed_dir / "hormozi_complete_dataset.txt"
    with open(full_text_file, 'w', encoding='utf-8') as f:
        f.write(f"ALEX HORMOZI COMPLETE CONTENT DATASET\\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n")
        f.write(f"Total Sources: {len(all_content)}\\n")
        f.write(f"Total Words: {total_words:,}\\n")
        f.write("="*80 + "\\n\\n")
        
        for item in all_content:
            f.write(f"{'='*80}\\n")
            f.write(f"SOURCE: {item['source'].upper()}\\n")
            f.write(f"TITLE: {item['title']}\\n")
            f.write(f"WORDS: {item['word_count']:,}\\n")
            f.write(f"URL: {item['url']}\\n")
            f.write(f"{'='*80}\\n\\n")
            f.write(item['content'])
            f.write("\\n\\n")
    
    # B. JSON file (structured data)
    json_file = processed_dir / "hormozi_complete_dataset.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump({
            'metadata': {
                'total_sources': len(all_content),
                'total_words': total_words,
                'generated': datetime.now().isoformat(),
                'sources': {
                    'books': len([x for x in all_content if x['source'] == 'book']),
                    'youtube': len([x for x in all_content if x['source'] == 'youtube'])
                }
            },
            'content': all_content
        }, f, ensure_ascii=False, indent=2)
    
    # C. Training JSONL (for fine-tuning)
    jsonl_file = processed_dir / "hormozi_training.jsonl"
    with open(jsonl_file, 'w', encoding='utf-8') as f:
        for item in all_content:
            # Split content into chunks for training
            words = item['content'].split()
            chunk_size = 500  # words per chunk
            
            for i in range(0, len(words), chunk_size):
                chunk = ' '.join(words[i:i + chunk_size])
                if len(chunk.split()) > 50:  # Only chunks with substantial content
                    training_example = {
                        "messages": [
                            {"role": "user", "content": "What would Alex Hormozi say about this topic?"},
                            {"role": "assistant", "content": chunk}
                        ]
                    }
                    f.write(json.dumps(training_example, ensure_ascii=False) + '\\n')
    
    # D. CSV summary
    csv_file = processed_dir / "hormozi_content_summary.csv"
    df = pd.DataFrame(all_content)
    df.to_csv(csv_file, index=False)
    
    print(f"\\n4. Files Created:")
    print(f"  + Complete dataset: {full_text_file}")
    print(f"  + JSON format: {json_file}")
    print(f"  + Training JSONL: {jsonl_file}")
    print(f"  + CSV summary: {csv_file}")
    
    print(f"\\n{'='*50}")
    print(f"DATASET CREATION COMPLETE!")
    print(f"{'='*50}")
    print(f"Total content: {total_words:,} words")
    print(f"Books: {len([x for x in all_content if x['source'] == 'book'])} ({sum(x['word_count'] for x in all_content if x['source'] == 'book'):,} words)")
    print(f"YouTube: {len([x for x in all_content if x['source'] == 'youtube'])} ({sum(x['word_count'] for x in all_content if x['source'] == 'youtube'):,} words)")
    
    return all_content, total_words

if __name__ == "__main__":
    combine_all_content()