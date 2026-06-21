#!/usr/bin/env python3
"""
Improved Book Extraction v2 for Alex Hormozi's Books
Extracts only educational content, removes boilerplate and legal text
"""

import pdfplumber
import re
import json
from pathlib import Path
from datetime import datetime
import logging

class BookExtractorV2:
    def __init__(self, books_dir=None, output_dir=None):
        """Initialize the improved book extractor"""
        self.books_dir = Path(books_dir) if books_dir else Path(r"E:\HarmoziGPT\Alex Harmozi Books")
        self.output_dir = Path(output_dir) if output_dir else Path(r"E:\HarmoziGPT\processed_data_v2")
        
        # Create output directories
        self.books_output = self.output_dir / "books"
        self.clean_dir = self.books_output / "clean"
        self.clean_dir.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # Patterns for content to remove
        self.removal_patterns = {
            'copyright': [
                r'copyright\s*©.*?\d{4}.*?all rights reserved.*?artificial technologies.*?\d+',
                r'reproduction or translation.*?copyright owner is unlawful.*?acquisition\.com.*?llc.*?all rights reserved.*?artificial technologies.*?\d+'
            ],
            'disclaimers': [
                r'disclaimer\s+the information provided in this book[\s\S]*?artificial technologies.*?\d+',
                r'hypothetical performance results have many inherent limitations[\s\S]*?hypothetical performance.*?\d+'
            ],
            'testimonials_and_intro': [
                r'what people have said about alex hormozi[\s\S]*?disclaimer\s+the information',
                r'"alex is my husband\.".*?"alex wrote a book\. i have read many books\.".*?magazine critic'
            ],
            'dedications': [
                r'guiding principles.*?charlie munger.*?\d+\s+a quick word.*?philia\.\s*\d+',
                r'leila:.*?here\'s to a life filled with the impossible.*?trevor:.*?philia\.\s*\d+'
            ],
            'toc': [
                r'contents\s+start here.*?free goodies\s+\d+\s+\d+\s+start here',
                r'\d+\s+start here.*?free goodies\s+\d+\s+\d+\s+start here'
            ],
            'page_numbers': [
                r'^\s*\d+\s*$',
                r'\s+\d+\s+(?=[A-Z])',
                r'\s+\d+\s*\n'
            ]
        }
        
        # Patterns for chapter detection
        self.chapter_patterns = [
            r'\n(chapter \d+[^\n]*)\n',
            r'\n(section [ivx]+[^\n]*)\n',
            r'\n(\d+\.\s+[A-Z][^\n]*)\n'
        ]

    def clean_spacing(self, text):
        """Fix spacing issues from poor OCR"""
        # Fix spaced out words like "A l l  r i g h t s" -> "All rights"
        text = re.sub(r'\b([A-Za-z])\s+([a-z])\s+([a-z])\s*([a-z])?\s*([a-z])?\b', 
                     lambda m: ''.join(g for g in m.groups() if g is not None), text)
        
        # Fix excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        
        # Fix broken words at line breaks
        text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)
        
        return text.strip()

    def find_content_boundaries(self, text):
        """Find where the actual educational content starts and ends"""
        
        # Markers that indicate educational content starts
        content_start_markers = [
            r'the world breaks everyone',
            r'i stared at the ceiling in the dark',
            r'start here',
            r'section i:',
            r'chapter 1[^0-9]',
            r'let me tell you a story',
            r'i want to start by',
            r'if i ask most people'
        ]
        
        # Markers that indicate non-educational content (should be after)
        content_end_markers = [
            r'about the author',
            r'also by alex hormozi',
            r'free resources',
            r'visit.*acquisition\.com',
            r'thank you for reading',
            r'if you enjoyed this book'
        ]
        
        # Find the earliest content start
        start_pos = len(text)
        start_marker = None
        for marker in content_start_markers:
            match = re.search(marker, text, re.IGNORECASE)
            if match and match.start() < start_pos:
                start_pos = match.start()
                start_marker = marker
        
        # Find the earliest content end after start_pos
        end_pos = len(text)
        end_marker = None
        for marker in content_end_markers:
            match = re.search(marker, text[start_pos:], re.IGNORECASE)
            if match and match.start() + start_pos < end_pos:
                end_pos = match.start() + start_pos
                end_marker = marker
        
        if start_pos < len(text):
            self.logger.info(f"Found content start at position {start_pos:,} with marker: {start_marker}")
        
        if end_pos < len(text):
            self.logger.info(f"Found content end at position {end_pos:,} with marker: {end_marker}")
        
        return start_pos, end_pos
    
    def remove_boilerplate(self, text):
        """Remove ONLY actual legal/copyright boilerplate - keep 90%+ of book content"""
        original_length = len(text)
        removed_sections = []
        
        # Conservative removal of ONLY actual boilerplate sections
        # Remove copyright notice (usually at very beginning)
        copyright_pattern = r'(copyright\s*©.*?\d{4}.*?all rights reserved[^.]*\.?\s*no part of this publication.*?(?=\n\s*\n|acquisition\.com|start here|section|chapter|table of contents))'
        matches = re.findall(copyright_pattern, text, re.IGNORECASE | re.DOTALL)
        if matches:
            removed_sections.extend([('copyright', match) for match in matches])
            text = re.sub(copyright_pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove standalone disclaimer blocks (but not disclaimers mixed with content)
        disclaimer_pattern = r'(disclaimer[\s\n]+the information provided in this book is for educational.*?(?=\n\s*\n[A-Z][a-z]{2,}|guiding principles|contents|start here))'
        matches = re.findall(disclaimer_pattern, text, re.IGNORECASE | re.DOTALL)
        if matches:
            removed_sections.extend([('disclaimer', match) for match in matches])
            text = re.sub(disclaimer_pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove hypothetical performance warnings (usually standalone blocks)
        hypo_pattern = r'(hypothetical performance results have many inherent limitations.*?preparation of hypothetical performance\.?\s*)'
        matches = re.findall(hypo_pattern, text, re.IGNORECASE | re.DOTALL)
        if matches:
            removed_sections.extend([('hypothetical_warnings', match) for match in matches])
            text = re.sub(hypo_pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove testimonial sections (but only obvious ones at the beginning)
        testimonial_pattern = r'(what people have said about alex hormozi.*?"alex wrote a book.*?".*?magazine critic)'
        matches = re.findall(testimonial_pattern, text, re.IGNORECASE | re.DOTALL)
        if matches:
            removed_sections.extend([('testimonials', match) for match in matches])
            text = re.sub(testimonial_pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
        
        # Clean up scattered page numbers (but be careful not to remove numbered lists)
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n\s*\d+\s*\n(?=[A-Z])', '\n\n', text)
        
        # Clean up extra whitespace after removals
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        text = text.strip()
        
        removed_length = original_length - len(text)
        removal_percentage = removed_length/original_length*100
        
        # Warn if we removed too much (should be <10% for most books)
        if removal_percentage > 15:
            self.logger.warning(f"WARNING: Removed {removal_percentage:.1f}% - this seems like too much! Check if actual content was deleted.")
        
        self.logger.info(f"Removed {removed_length:,} characters ({removal_percentage:.1f}%) of boilerplate content")
        
        return text, removed_sections
    
    def remove_boilerplate_regex(self, text):
        """Fallback regex-based removal"""
        original_length = len(text)
        removed_sections = []
        
        # Apply removal patterns
        for category, patterns in self.removal_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
                if matches:
                    removed_sections.extend([(category, match) for match in matches])
                text = re.sub(pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
        
        # Clean up extra whitespace after removals
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        text = text.strip()
        
        removed_length = original_length - len(text)
        self.logger.info(f"Removed {removed_length:,} characters ({removed_length/original_length*100:.1f}%) using regex patterns")
        
        return text, removed_sections

    def detect_chapters(self, text):
        """Detect and extract chapter structure"""
        chapters = []
        current_pos = 0
        
        for pattern in self.chapter_patterns:
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            
            for i, match in enumerate(matches):
                chapter_title = match.group(1).strip()
                chapter_start = match.start()
                
                # Find chapter end (next chapter or end of text)
                if i + 1 < len(matches):
                    chapter_end = matches[i + 1].start()
                else:
                    chapter_end = len(text)
                
                chapter_content = text[chapter_start:chapter_end].strip()
                
                # Clean the chapter content
                chapter_content = re.sub(pattern, '', chapter_content, count=1, flags=re.IGNORECASE)
                chapter_content = chapter_content.strip()
                
                if len(chapter_content) > 500:  # Only keep substantial chapters
                    chapters.append({
                        'title': chapter_title,
                        'content': chapter_content,
                        'word_count': len(chapter_content.split()),
                        'start_pos': chapter_start,
                        'end_pos': chapter_end
                    })
        
        return chapters

    def extract_pdf(self, pdf_path):
        """Extract text from PDF using pdfplumber"""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                total_pages = len(pdf.pages)
                
                self.logger.info(f"Extracting from {pdf_path.name} ({total_pages} pages)")
                
                for i, page in enumerate(pdf.pages):
                    try:
                        page_text = page.extract_text() or ""
                        text += page_text + "\n"
                        
                        if (i + 1) % 20 == 0:
                            self.logger.info(f"  Processed {i + 1}/{total_pages} pages")
                            
                    except Exception as e:
                        self.logger.warning(f"  Error on page {i + 1}: {e}")
                        continue
                
                return text
                
        except Exception as e:
            self.logger.error(f"Failed to extract from {pdf_path}: {e}")
            return ""

    def process_book(self, pdf_path):
        """Process a single book through the full pipeline"""
        self.logger.info(f"Processing: {pdf_path.name}")
        
        # Step 1: Extract raw text
        raw_text = self.extract_pdf(pdf_path)
        if not raw_text:
            return None
        
        # Step 2: Clean spacing issues
        cleaned_text = self.clean_spacing(raw_text)
        
        # Step 3: Remove boilerplate content
        educational_text, removed_sections = self.remove_boilerplate(cleaned_text)
        
        # Step 4: Detect chapter structure
        chapters = self.detect_chapters(educational_text)
        
        # Step 5: Create book metadata
        book_title = pdf_path.stem
        book_data = {
            'title': book_title,
            'source_file': str(pdf_path),
            'processed_date': datetime.now().isoformat(),
            'total_words': len(educational_text.split()),
            'chapters': len(chapters),
            'removed_sections': len(removed_sections),
            'quality_metrics': {
                'original_length': len(raw_text),
                'cleaned_length': len(educational_text),
                'compression_ratio': len(educational_text) / len(raw_text) if raw_text else 0
            }
        }
        
        # Step 6: Save individual chapter files
        chapter_files = []
        for i, chapter in enumerate(chapters):
            chapter_filename = f"{book_title}_chapter_{i+1:02d}_{re.sub(r'[^a-zA-Z0-9]', '_', chapter['title'][:30])}.txt"
            chapter_path = self.clean_dir / chapter_filename
            
            with open(chapter_path, 'w', encoding='utf-8') as f:
                f.write(f"Book: {book_title}\n")
                f.write(f"Chapter: {chapter['title']}\n")
                f.write(f"Word Count: {chapter['word_count']:,}\n")
                f.write("="*60 + "\n\n")
                f.write(chapter['content'])
            
            chapter_files.append({
                'file': str(chapter_path),
                'title': chapter['title'],
                'word_count': chapter['word_count']
            })
        
        book_data['chapter_files'] = chapter_files
        
        # Step 7: Save complete educational content
        complete_file = self.clean_dir / f"{book_title}_complete_clean.txt"
        with open(complete_file, 'w', encoding='utf-8') as f:
            f.write(f"Book: {book_title}\n")
            f.write(f"Total Word Count: {book_data['total_words']:,}\n")
            f.write(f"Chapters: {len(chapters)}\n")
            f.write("="*60 + "\n\n")
            f.write(educational_text)
        
        book_data['complete_file'] = str(complete_file)
        
        # Step 8: Save removed content for validation
        removed_file = self.books_output / f"{book_title}_removed_content.txt"
        with open(removed_file, 'w', encoding='utf-8') as f:
            f.write(f"Removed Content from: {book_title}\n")
            f.write("="*60 + "\n\n")
            for category, content in removed_sections:
                f.write(f"CATEGORY: {category.upper()}\n")
                f.write("-" * 30 + "\n")
                f.write(content[:500] + "...\n\n")
        
        self.logger.info(f"✅ Processed {book_title}: {book_data['total_words']:,} educational words, {len(chapters)} chapters")
        
        return book_data

    def extract_all_books(self):
        """Extract all books and create comprehensive dataset"""
        pdf_files = list(self.books_dir.glob("*.pdf"))
        
        if not pdf_files:
            self.logger.error(f"No PDF files found in {self.books_dir}")
            return
        
        self.logger.info(f"Found {len(pdf_files)} PDF files to process")
        
        all_books = []
        total_educational_words = 0
        
        for pdf_path in pdf_files:
            book_data = self.process_book(pdf_path)
            if book_data:
                all_books.append(book_data)
                total_educational_words += book_data['total_words']
        
        # Create comprehensive metadata
        dataset_metadata = {
            'extraction_date': datetime.now().isoformat(),
            'extractor_version': '2.0',
            'total_books': len(all_books),
            'total_educational_words': total_educational_words,
            'books': all_books,
            'extraction_settings': {
                'removed_content_types': list(self.removal_patterns.keys()),
                'chapter_detection_enabled': True,
                'spacing_correction_enabled': True
            }
        }
        
        # Save metadata
        metadata_file = self.books_output / "extraction_metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(dataset_metadata, f, indent=2, ensure_ascii=False)
        
        # Create quality report
        report_file = self.books_output / "quality_report.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("BOOK EXTRACTION QUALITY REPORT v2.0\n")
            f.write("="*60 + "\n\n")
            f.write(f"Extraction Date: {dataset_metadata['extraction_date']}\n")
            f.write(f"Total Books Processed: {len(all_books)}\n")
            f.write(f"Total Educational Words: {total_educational_words:,}\n\n")
            
            f.write("BOOK SUMMARIES:\n")
            f.write("-" * 30 + "\n")
            for book in all_books:
                f.write(f"📚 {book['title']}\n")
                f.write(f"   Words: {book['total_words']:,}\n")
                f.write(f"   Chapters: {book['chapters']}\n")
                f.write(f"   Compression: {book['quality_metrics']['compression_ratio']:.1%}\n")
                f.write(f"   Removed Sections: {book['removed_sections']}\n\n")
        
        self.logger.info(f"🎉 EXTRACTION COMPLETE!")
        self.logger.info(f"📚 Books processed: {len(all_books)}")
        self.logger.info(f"📝 Educational words: {total_educational_words:,}")
        self.logger.info(f"📁 Output directory: {self.books_output}")
        
        return dataset_metadata

def main():
    """Main execution function"""
    extractor = BookExtractorV2()
    dataset = extractor.extract_all_books()
    
    if dataset:
        print("\n" + "="*60)
        print("EXTRACTION SUMMARY")
        print("="*60)
        print(f"Books processed: {dataset['total_books']}")
        print(f"Educational words: {dataset['total_educational_words']:,}")
        print(f"Output location: {extractor.books_output}")
        
        print("\nFILES CREATED:")
        print(f"📁 Clean chapters: {extractor.clean_dir}")
        print(f"📊 Metadata: extraction_metadata.json")
        print(f"📋 Quality report: quality_report.txt")
        print(f"🗑️ Removed content: *_removed_content.txt")

if __name__ == "__main__":
    main()