#!/usr/bin/env python3
"""
Build a RAG (Retrieval Augmented Generation) system for Alex Hormozi content
This creates a semantic search system that can find relevant content and generate responses
"""
import json
import os
from pathlib import Path
import re

def setup_rag_system():
    """Create a simple but effective RAG system"""
    
    processed_dir = Path(r"E:\HarmoziGPT\processed_data")
    
    print("BUILDING ALEX HORMOZI RAG SYSTEM")
    print("="*50)
    
    # 1. Load the dataset
    json_file = processed_dir / "hormozi_complete_dataset.json"
    if not json_file.exists():
        print("ERROR: Dataset file not found. Run combine_all_content.py first.")
        return
    
    print("1. Loading dataset...")
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    content_items = data['content']
    total_words = data['metadata']['total_words']
    
    print(f"   Loaded {len(content_items)} content pieces ({total_words:,} words)")
    
    # 2. Chunk the content for better retrieval
    print("\n2. Creating text chunks...")
    chunks = []
    
    for item in content_items:
        # Split content into smaller chunks (500 words each with 50 word overlap)
        text = item['content']
        words = text.split()
        
        chunk_size = 500
        overlap = 50
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            if len(chunk_words) > 100:  # Only keep substantial chunks
                chunk_text = ' '.join(chunk_words)
                
                chunks.append({
                    'text': chunk_text,
                    'source': item['source'],
                    'title': item['title'],
                    'url': item.get('url', ''),
                    'word_count': len(chunk_words),
                    'chunk_id': len(chunks)
                })
    
    print(f"   Created {len(chunks)} text chunks")
    
    # 3. Create simple keyword-based search (lightweight alternative to embeddings)
    print("\n3. Building search index...")
    
    # Create keyword index
    keyword_index = {}
    
    for i, chunk in enumerate(chunks):
        # Extract keywords (remove common words)
        text_lower = chunk['text'].lower()
        words = re.findall(r'\b[a-z]{3,}\b', text_lower)
        
        # Remove common words
        stopwords = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 
                    'her', 'was', 'one', 'our', 'out', 'day', 'get', 'use', 'man', 'new',
                    'now', 'way', 'may', 'say', 'each', 'which', 'their', 'time', 'will',
                    'about', 'would', 'there', 'could', 'other', 'after', 'first', 'well',
                    'also', 'just', 'because', 'good', 'each', 'those', 'people', 'think',
                    'where', 'being', 'here', 'should', 'through', 'when', 'much', 'before'}
        
        keywords = [w for w in words if w not in stopwords and len(w) > 3]
        
        # Add to index
        for keyword in keywords:
            if keyword not in keyword_index:
                keyword_index[keyword] = []
            keyword_index[keyword].append(i)
    
    # 4. Save the RAG system
    rag_data = {
        'chunks': chunks,
        'keyword_index': keyword_index,
        'metadata': {
            'total_chunks': len(chunks),
            'total_keywords': len(keyword_index),
            'source_distribution': {
                'books': len([c for c in chunks if c['source'] == 'book']),
                'youtube': len([c for c in chunks if c['source'] == 'youtube'])
            }
        }
    }
    
    rag_file = processed_dir / "hormozi_rag_system.json"
    with open(rag_file, 'w', encoding='utf-8') as f:
        json.dump(rag_data, f, ensure_ascii=False, indent=2)
    
    print(f"   Indexed {len(keyword_index):,} unique keywords")
    print(f"   Saved RAG system to: {rag_file}")
    
    # 5. Create the search interface
    create_search_interface(processed_dir)
    
    print(f"\n{'='*50}")
    print(f"RAG SYSTEM COMPLETE!")
    print(f"{'='*50}")
    print(f"Chunks: {len(chunks):,}")
    print(f"Keywords: {len(keyword_index):,}")
    print(f"Books: {rag_data['metadata']['source_distribution']['books']} chunks")
    print(f"YouTube: {rag_data['metadata']['source_distribution']['youtube']} chunks")
    
    return rag_data

def create_search_interface(processed_dir):
    """Create a search interface script"""
    
    search_script = processed_dir / "hormozi_search.py"
    
    search_code = '''#!/usr/bin/env python3
"""
Alex Hormozi Content Search System
Usage: python hormozi_search.py "your question here"
"""
import json
import sys
import re
from pathlib import Path
from collections import Counter

def load_rag_system():
    """Load the RAG system"""
    rag_file = Path(__file__).parent / "hormozi_rag_system.json"
    with open(rag_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def search_content(query, max_results=5):
    """Search for relevant content using keyword matching"""
    
    rag_data = load_rag_system()
    chunks = rag_data['chunks']
    keyword_index = rag_data['keyword_index']
    
    # Extract keywords from query
    query_lower = query.lower()
    query_words = re.findall(r'\\b[a-z]{3,}\\b', query_lower)
    
    # Find relevant chunks
    chunk_scores = Counter()
    
    for word in query_words:
        if word in keyword_index:
            for chunk_id in keyword_index[word]:
                # Score based on keyword frequency and importance
                chunk_text = chunks[chunk_id]['text'].lower()
                word_count = chunk_text.count(word)
                chunk_scores[chunk_id] += word_count
    
    # Get top results
    top_chunks = chunk_scores.most_common(max_results)
    
    results = []
    for chunk_id, score in top_chunks:
        chunk = chunks[chunk_id]
        results.append({
            'score': score,
            'text': chunk['text'],
            'source': chunk['source'],
            'title': chunk['title'],
            'url': chunk['url'],
            'word_count': chunk['word_count']
        })
    
    return results

def ask_hormozi(question):
    """Ask Alex Hormozi a question"""
    
    print(f"\\nQUESTION: {question}")
    print("="*60)
    
    results = search_content(question)
    
    if not results:
        print("No relevant content found for this question.")
        print("Try different keywords or a more specific question.")
        return
    
    print(f"\\nFound {len(results)} relevant pieces of content:\\n")
    
    for i, result in enumerate(results, 1):
        print(f"[{i}] FROM: {result['title']} ({result['source'].upper()})")
        print(f"URL: {result['url']}")
        print(f"RELEVANCE: {result['score']} | WORDS: {result['word_count']}")
        print("CONTENT:")
        
        # Show first 400 characters
        content = result['text'][:400]
        if len(result['text']) > 400:
            content += "..."
        
        print(f'"{content}"')
        print("-" * 60)

def main():
    """Main function"""
    
    if len(sys.argv) < 2:
        print("Alex Hormozi Content Search")
        print("Usage: python hormozi_search.py \\"your question here\\"")
        print("\\nExample questions:")
        print('  python hormozi_search.py "How to scale a business"')
        print('  python hormozi_search.py "Marketing strategies"') 
        print('  python hormozi_search.py "Increase revenue"')
        return
    
    question = " ".join(sys.argv[1:])
    ask_hormozi(question)

if __name__ == "__main__":
    main()
'''
    
    with open(search_script, 'w', encoding='utf-8') as f:
        f.write(search_code)
    
    print(f"   Created search interface: {search_script}")

if __name__ == "__main__":
    setup_rag_system()