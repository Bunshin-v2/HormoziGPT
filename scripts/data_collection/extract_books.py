#!/usr/bin/env python3
"""
Extract text from Alex Hormozi's PDF books
"""
import PyPDF2
import os
from pathlib import Path

def extract_pdf_text(pdf_path):
    """Extract text from a PDF file"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            
            print(f"Processing {pdf_path.name} - {len(pdf_reader.pages)} pages...")
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    text += page_text + "\n"
                    
                    # Progress indicator
                    if (page_num + 1) % 10 == 0:
                        print(f"  Processed {page_num + 1}/{len(pdf_reader.pages)} pages")
                        
                except Exception as e:
                    print(f"  Error on page {page_num + 1}: {e}")
                    continue
            
            word_count = len(text.split())
            print(f"  Extracted {word_count:,} words from {pdf_path.name}")
            
            return text, word_count
            
    except Exception as e:
        print(f"Error processing {pdf_path}: {e}")
        return "", 0

def extract_all_books():
    """Extract text from all PDF books"""
    
    books_dir = Path(r"E:\HarmoziGPT\Alex Harmozi Books")
    output_dir = Path(r"E:\HarmoziGPT\processed_data")
    output_dir.mkdir(exist_ok=True)
    
    # Find all PDF files
    pdf_files = list(books_dir.glob("*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {books_dir}")
        return
    
    print(f"Found {len(pdf_files)} PDF files:")
    for pdf in pdf_files:
        print(f"  - {pdf.name}")
    
    all_book_text = ""
    total_words = 0
    book_summaries = []
    
    # Process each book
    for pdf_path in pdf_files:
        print(f"\n{'='*50}")
        print(f"Processing: {pdf_path.name}")
        print(f"{'='*50}")
        
        book_text, word_count = extract_pdf_text(pdf_path)
        
        if book_text:
            # Clean the book title for filename
            book_title = pdf_path.stem.replace(" ", "_")
            
            # Save individual book text
            book_file = output_dir / f"{book_title}.txt"
            with open(book_file, 'w', encoding='utf-8') as f:
                f.write(f"Book: {pdf_path.stem}\n")
                f.write(f"Word Count: {word_count:,}\n")
                f.write("="*50 + "\n\n")
                f.write(book_text)
            
            print(f"  Saved to: {book_file}")
            
            # Add to combined text
            all_book_text += f"\n\n{'='*50}\n"
            all_book_text += f"BOOK: {pdf_path.stem.upper()}\n"
            all_book_text += f"{'='*50}\n\n"
            all_book_text += book_text
            
            total_words += word_count
            
            book_summaries.append({
                'title': pdf_path.stem,
                'file': str(book_file),
                'words': word_count
            })
    
    # Save combined book text
    if all_book_text:
        combined_file = output_dir / "all_books_combined.txt"
        with open(combined_file, 'w', encoding='utf-8') as f:
            f.write(f"ALL ALEX HORMOZI BOOKS - COMBINED\n")
            f.write(f"Total Word Count: {total_words:,}\n")
            f.write(f"Books Included: {len(book_summaries)}\n")
            f.write("="*50 + "\n")
            for book in book_summaries:
                f.write(f"- {book['title']}: {book['words']:,} words\n")
            f.write("="*50 + "\n\n")
            f.write(all_book_text)
        
        print(f"\n{'='*50}")
        print(f"EXTRACTION COMPLETE")
        print(f"{'='*50}")
        print(f"Books processed: {len(book_summaries)}")
        print(f"Total words extracted: {total_words:,}")
        print(f"Combined file: {combined_file}")
        print(f"\nIndividual files:")
        for book in book_summaries:
            print(f"  - {book['title']}: {book['words']:,} words")
        
        return combined_file, total_words, book_summaries
    
    else:
        print("No text extracted from any books!")
        return None, 0, []

if __name__ == "__main__":
    extract_all_books()