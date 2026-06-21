#!/usr/bin/env python3
"""
Improved RAG System for HormoziGPT
Uses semantic embeddings instead of just keyword matching
"""
import json
import re
import numpy as np
from pathlib import Path
from collections import defaultdict, Counter
from datetime import datetime
import pickle

# Try to import sentence transformers (fallback to keyword if not available)
try:
    from sentence_transformers import SentenceTransformer
    import faiss
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    print("Warning: sentence-transformers not installed. Falling back to keyword search.")
    print("For better results: pip install sentence-transformers faiss-cpu")
    EMBEDDINGS_AVAILABLE = False

class ImprovedRAGSystem:
    def __init__(self, base_dir=None):
        """Initialize the improved RAG system"""
        self.base_dir = Path(base_dir) if base_dir else Path(r"E:\HarmoziGPT")
        self.processed_dir = self.base_dir / "processed_data"
        self.rag_dir = self.base_dir / "rag_system"
        self.rag_dir.mkdir(exist_ok=True)
        
        # Load data
        self.chunks = []
        self.embeddings = None
        self.faiss_index = None
        self.keyword_index = {}
        
        # Initialize embedding model if available
        if EMBEDDINGS_AVAILABLE:
            print("Loading sentence transformer model...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')  # Fast and good
            print("Embedding model loaded!")
        else:
            self.embedding_model = None
        
        self.load_or_build_rag_system()
    
    def load_content_data(self):
        """Load content from the dataset"""
        dataset_file = self.processed_dir / "hormozi_complete_dataset.json"
        
        if not dataset_file.exists():
            raise FileNotFoundError(f"Dataset not found: {dataset_file}")
        
        with open(dataset_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return data['content']
    
    def create_chunks(self, content_items, chunk_size=300, overlap=50):
        """Create text chunks for better retrieval"""
        chunks = []
        chunk_id = 0
        
        print(f"Creating chunks from {len(content_items)} content items...")
        
        for item in content_items:
            text = item['content']
            words = text.split()
            
            # Create overlapping chunks
            for i in range(0, len(words), chunk_size - overlap):
                chunk_words = words[i:i + chunk_size]
                if len(chunk_words) >= 50:  # Only keep substantial chunks
                    chunk_text = ' '.join(chunk_words)
                    
                    # Clean the text
                    chunk_text = self.clean_text(chunk_text)
                    
                    chunks.append({
                        'id': chunk_id,
                        'text': chunk_text,
                        'source': item['source'],
                        'title': item['title'],
                        'url': item.get('url', ''),
                        'word_count': len(chunk_words),
                        'start_word': i,
                        'end_word': min(i + chunk_size, len(words))
                    })
                    chunk_id += 1
        
        print(f"Created {len(chunks)} text chunks")
        return chunks
    
    def clean_text(self, text):
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\\w\\s\\.,!?;:-]', ' ', text)
        # Remove excessive punctuation
        text = re.sub(r'[.]{3,}', '...', text)
        return text.strip()
    
    def build_keyword_index(self):
        """Build keyword-based search index"""
        print("Building keyword search index...")
        keyword_index = defaultdict(list)
        
        # Common stopwords
        stopwords = {'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 
                    'her', 'was', 'one', 'our', 'out', 'day', 'get', 'use', 'man', 'new',
                    'now', 'way', 'may', 'say', 'each', 'which', 'their', 'time', 'will',
                    'about', 'would', 'there', 'could', 'other', 'after', 'first', 'well',
                    'also', 'just', 'because', 'good', 'each', 'those', 'people', 'think',
                    'where', 'being', 'here', 'should', 'through', 'when', 'much', 'before',
                    'more', 'than', 'into', 'been', 'have', 'this', 'that', 'with', 'from',
                    'they', 'know', 'want', 'been', 'has', 'were', 'said', 'what', 'your'}
        
        for chunk in self.chunks:
            text_lower = chunk['text'].lower()
            words = re.findall(r'\\b[a-z]{3,}\\b', text_lower)
            
            # Filter out stopwords and get important keywords
            keywords = [w for w in words if w not in stopwords and len(w) > 2]
            
            # Add keywords to index
            for keyword in keywords:
                keyword_index[keyword].append(chunk['id'])
        
        print(f"Indexed {len(keyword_index):,} unique keywords")
        return dict(keyword_index)
    
    def build_embeddings(self):
        """Build semantic embeddings for all chunks"""
        if not EMBEDDINGS_AVAILABLE or not self.embedding_model:
            print("Embeddings not available, skipping...")
            return None, None
        
        print(f"Building embeddings for {len(self.chunks)} chunks...")
        
        # Extract texts
        texts = [chunk['text'] for chunk in self.chunks]
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        
        # Build FAISS index for fast similarity search
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)  # Inner product (cosine similarity)
        
        # Normalize for cosine similarity
        faiss.normalize_L2(embeddings)
        index.add(embeddings.astype(np.float32))
        
        print(f"Built FAISS index with {index.ntotal} vectors")
        return embeddings, index
    
    def save_rag_system(self):
        """Save the RAG system to disk"""
        rag_data = {
            'chunks': self.chunks,
            'keyword_index': self.keyword_index,
            'metadata': {
                'total_chunks': len(self.chunks),
                'total_keywords': len(self.keyword_index),
                'embeddings_available': EMBEDDINGS_AVAILABLE,
                'created': datetime.now().isoformat(),
                'source_distribution': {
                    source: len([c for c in self.chunks if c['source'] == source])
                    for source in set(c['source'] for c in self.chunks)
                }
            }
        }
        
        # Save main data
        rag_file = self.rag_dir / "improved_rag_system.json"
        with open(rag_file, 'w', encoding='utf-8') as f:
            json.dump(rag_data, f, ensure_ascii=False, indent=2)
        
        print(f"Saved RAG system to {rag_file}")
        
        # Save embeddings separately if available
        if self.embeddings is not None and self.faiss_index is not None:
            embeddings_file = self.rag_dir / "embeddings.npy"
            faiss_file = self.rag_dir / "faiss_index.bin"
            
            np.save(embeddings_file, self.embeddings)
            faiss.write_index(self.faiss_index, str(faiss_file))
            
            print(f"Saved embeddings to {embeddings_file}")
            print(f"Saved FAISS index to {faiss_file}")
    
    def load_rag_system(self):
        """Load existing RAG system from disk"""
        rag_file = self.rag_dir / "improved_rag_system.json"
        
        if not rag_file.exists():
            return False
        
        try:
            with open(rag_file, 'r', encoding='utf-8') as f:
                rag_data = json.load(f)
            
            self.chunks = rag_data['chunks']
            self.keyword_index = rag_data['keyword_index']
            
            print(f"Loaded {len(self.chunks)} chunks and {len(self.keyword_index)} keywords")
            
            # Load embeddings if available
            if EMBEDDINGS_AVAILABLE and rag_data['metadata'].get('embeddings_available', False):
                embeddings_file = self.rag_dir / "embeddings.npy"
                faiss_file = self.rag_dir / "faiss_index.bin"
                
                if embeddings_file.exists() and faiss_file.exists():
                    self.embeddings = np.load(embeddings_file)
                    self.faiss_index = faiss.read_index(str(faiss_file))
                    print(f"Loaded embeddings and FAISS index")
                else:
                    print("Embeddings files not found, will rebuild...")
                    return False
            
            return True
            
        except Exception as e:
            print(f"Failed to load RAG system: {e}")
            return False
    
    def load_or_build_rag_system(self):
        """Load existing system or build new one"""
        if self.load_rag_system():
            print("RAG system loaded successfully!")
            return
        
        print("Building new RAG system...")
        
        # Load content data
        content_items = self.load_content_data()
        
        # Create chunks
        self.chunks = self.create_chunks(content_items)
        
        # Build keyword index
        self.keyword_index = self.build_keyword_index()
        
        # Build embeddings if available
        if EMBEDDINGS_AVAILABLE:
            self.embeddings, self.faiss_index = self.build_embeddings()
        
        # Save everything
        self.save_rag_system()
        
        print("RAG system built and saved!")
    
    def search_semantic(self, query, max_results=5):
        """Search using semantic embeddings"""
        if not EMBEDDINGS_AVAILABLE or self.faiss_index is None:
            return []
        
        # Encode query
        query_embedding = self.embedding_model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.faiss_index.search(query_embedding.astype(np.float32), max_results)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.chunks):
                chunk = self.chunks[idx]
                results.append({
                    'chunk_id': chunk['id'],
                    'score': float(score),
                    'text': chunk['text'],
                    'source': chunk['source'],
                    'title': chunk['title'],
                    'url': chunk['url'],
                    'search_type': 'semantic'
                })
        
        return results
    
    def search_keyword(self, query, max_results=5):
        """Search using keyword matching"""
        query_lower = query.lower()
        query_words = re.findall(r'\\b[a-z]{3,}\\b', query_lower)
        
        # Score chunks based on keyword matches
        chunk_scores = Counter()
        
        for word in query_words:
            if word in self.keyword_index:
                for chunk_id in self.keyword_index[word]:
                    chunk_text = self.chunks[chunk_id]['text'].lower()
                    word_count = chunk_text.count(word)
                    # Boost score for exact phrase matches
                    if query_lower in chunk_text:
                        word_count *= 2
                    chunk_scores[chunk_id] += word_count
        
        # Get top results
        top_chunks = chunk_scores.most_common(max_results)
        
        results = []
        for chunk_id, score in top_chunks:
            chunk = self.chunks[chunk_id]
            results.append({
                'chunk_id': chunk['id'],
                'score': score,
                'text': chunk['text'],
                'source': chunk['source'],
                'title': chunk['title'],
                'url': chunk['url'],
                'search_type': 'keyword'
            })
        
        return results
    
    def search_hybrid(self, query, max_results=5):
        """Combine semantic and keyword search"""
        # Get results from both methods
        semantic_results = self.search_semantic(query, max_results)
        keyword_results = self.search_keyword(query, max_results)
        
        # Combine and deduplicate
        combined_results = {}
        
        # Add semantic results with higher weight
        for result in semantic_results:
            chunk_id = result['chunk_id']
            combined_results[chunk_id] = result
            combined_results[chunk_id]['combined_score'] = result['score'] * 0.7
        
        # Add keyword results
        for result in keyword_results:
            chunk_id = result['chunk_id']
            if chunk_id in combined_results:
                # Combine scores if already exists
                combined_results[chunk_id]['combined_score'] += result['score'] * 0.3
                combined_results[chunk_id]['search_type'] = 'hybrid'
            else:
                combined_results[chunk_id] = result
                combined_results[chunk_id]['combined_score'] = result['score'] * 0.3
        
        # Sort by combined score
        final_results = list(combined_results.values())
        final_results.sort(key=lambda x: x['combined_score'], reverse=True)
        
        return final_results[:max_results]
    
    def search(self, query, max_results=5, method='auto'):
        """Main search function"""
        if method == 'auto':
            # Use hybrid if embeddings available, otherwise keyword
            method = 'hybrid' if EMBEDDINGS_AVAILABLE and self.faiss_index is not None else 'keyword'
        
        if method == 'semantic':
            return self.search_semantic(query, max_results)
        elif method == 'keyword':
            return self.search_keyword(query, max_results)
        elif method == 'hybrid':
            return self.search_hybrid(query, max_results)
        else:
            raise ValueError(f"Unknown search method: {method}")

def main():
    """Test the improved RAG system"""
    print("Building Improved RAG System for HormoziGPT...")
    rag = ImprovedRAGSystem()
    
    print("\\nTesting search functionality...")
    
    test_queries = [
        "How to scale a business",
        "What is a grand slam offer",
        "Lead generation strategies",
        "Increase revenue"
    ]
    
    for query in test_queries:
        print(f"\\n{'='*60}")
        print(f"Query: {query}")
        print(f"{'='*60}")
        
        results = rag.search(query, max_results=3)
        
        for i, result in enumerate(results, 1):
            print(f"\\n[{i}] Score: {result.get('combined_score', result['score']):.3f} ({result['search_type']})")
            print(f"Source: {result['source']} - {result['title'][:50]}...")
            print(f"Text: {result['text'][:200]}...")

if __name__ == "__main__":
    main()