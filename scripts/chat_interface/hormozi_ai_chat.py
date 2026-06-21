#!/usr/bin/env python3
"""
Alex Hormozi AI Chat Interface
An interactive chat system powered by Hormozi's content
"""
import json
import re
from pathlib import Path
from collections import Counter

class HormoziAI:
    def __init__(self):
        """Initialize the Hormozi AI system"""
        self.load_rag_system()
        self.conversation_history = []
        
    def load_rag_system(self):
        """Load the RAG system"""
        rag_file = Path("processed_data/hormozi_rag_system.json")
        
        if not rag_file.exists():
            print("ERROR: RAG system not found. Please run build_rag_system.py first.")
            exit(1)
            
        with open(rag_file, 'r', encoding='utf-8') as f:
            self.rag_data = json.load(f)
        
        self.chunks = self.rag_data['chunks']
        self.keyword_index = self.rag_data['keyword_index']
        
        print(f"+ Loaded {len(self.chunks)} content pieces")
        print(f"+ Indexed {len(self.keyword_index):,} keywords")
        
    def search_content(self, query, max_results=3):
        """Search for relevant content"""
        query_lower = query.lower()
        query_words = re.findall(r'\b[a-z]{3,}\b', query_lower)
        
        # Find relevant chunks
        chunk_scores = Counter()
        
        for word in query_words:
            if word in self.keyword_index:
                for chunk_id in self.keyword_index[word]:
                    chunk_text = self.chunks[chunk_id]['text'].lower()
                    word_count = chunk_text.count(word)
                    chunk_scores[chunk_id] += word_count
        
        # Get top results
        top_chunks = chunk_scores.most_common(max_results)
        
        results = []
        for chunk_id, score in top_chunks:
            chunk = self.chunks[chunk_id]
            results.append({
                'score': score,
                'text': chunk['text'],
                'source': chunk['source'],
                'title': chunk['title'],
                'url': chunk.get('url', ''),
                'word_count': chunk['word_count']
            })
        
        return results
    
    def generate_response(self, question):
        """Generate a response based on Hormozi's content"""
        results = self.search_content(question)
        
        if not results:
            return "I don't have specific content about that topic. Try asking about business scaling, marketing, offers, leads, or revenue."
        
        # Combine the most relevant content
        response_parts = []
        
        response_parts.append(f"Based on Alex Hormozi's teachings:\n")
        
        for i, result in enumerate(results, 1):
            source_type = "[Book]" if result['source'] == 'book' else "[YouTube]"
            title = result['title'][:60] + "..." if len(result['title']) > 60 else result['title']
            
            # Get the most relevant part of the text
            text = result['text'][:300] + "..." if len(result['text']) > 300 else result['text']
            
            response_parts.append(f"\n{source_type}: {title}")
            response_parts.append(f'"{text}"')
        
        return '\n'.join(response_parts)
    
    def chat(self):
        """Start an interactive chat session"""
        print("\n" + "="*60)
        print("ALEX HORMOZI AI CHAT")
        print("="*60)
        print("Ask me anything about business, marketing, scaling, or offers!")
        print("Type 'quit' to exit, 'help' for commands")
        print("-"*60)
        
        while True:
            try:
                question = input("\nYou: ").strip()
                
                if not question:
                    continue
                    
                if question.lower() in ['quit', 'exit', 'q']:
                    print("\nThanks for chatting! Good luck building your empire!")
                    break
                    
                if question.lower() in ['help', 'h']:
                    self.show_help()
                    continue
                    
                if question.lower() in ['stats', 'info']:
                    self.show_stats()
                    continue
                
                print(f"\nAlex Hormozi AI:")
                print("-"*40)
                
                response = self.generate_response(question)
                print(response)
                
                self.conversation_history.append({
                    'question': question,
                    'response': response
                })
                
            except KeyboardInterrupt:
                print("\n\nThanks for chatting!")
                break
            except Exception as e:
                print(f"\nError: {e}")
                continue
    
    def show_help(self):
        """Show help information"""
        print("\nCOMMANDS:")
        print("- help/h     - Show this help")
        print("- stats/info - Show system stats") 
        print("- quit/exit  - Exit the chat")
        print("\nEXAMPLE QUESTIONS:")
        print("- How to scale a business?")
        print("- What makes a good offer?")
        print("- How to get more leads?")
        print("- How to increase revenue?")
        print("- What is value equation?")
        
    def show_stats(self):
        """Show system statistics"""
        books = len([c for c in self.chunks if c['source'] == 'book'])
        youtube = len([c for c in self.chunks if c['source'] == 'youtube'])
        
        print(f"\nHORMOZI AI STATS:")
        print(f"- Total content pieces: {len(self.chunks):,}")
        print(f"- Book content: {books:,} chunks")
        print(f"- YouTube content: {youtube:,} chunks")
        print(f"- Keywords indexed: {len(self.keyword_index):,}")
        print(f"- Questions asked: {len(self.conversation_history)}")

def main():
    """Main function"""
    try:
        ai = HormoziAI()
        ai.chat()
    except Exception as e:
        print(f"Failed to start Hormozi AI: {e}")

if __name__ == "__main__":
    main()