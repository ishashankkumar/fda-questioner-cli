"""
PDF Processing Module - Extract and process text from PDF files
"""
import pdfplumber
from pathlib import Path
from typing import List, Dict, Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
import logging
import re

console = Console()
logger = logging.getLogger(__name__)


class PDFProcessor:
    """Handles PDF text extraction and preprocessing"""
    
    def __init__(self):
        self.documents = []
    
    def extract_text_from_pdf(self, pdf_path: Path) -> Optional[Dict[str, str]]:
        """
        Extract text from a single PDF file with page tracking.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with filename, extracted text, and page mappings
        """
        try:
            text_content = []
            page_boundaries = []  # Track where each page starts in the text
            current_position = 0
            
            with pdfplumber.open(pdf_path) as pdf:
                console.print(f"  📄 Processing: [cyan]{pdf_path.name}[/cyan] ({len(pdf.pages)} pages)")
                
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
                        page_boundaries.append({
                            "page": page_num,
                            "start": current_position,
                            "end": current_position + len(text)
                        })
                        current_position += len(text) + 1  # +1 for newline
                
            full_text = "\n".join(text_content)
            
            if not full_text.strip():
                console.print(f"  [yellow]⚠️  Warning: No text extracted from {pdf_path.name}[/yellow]")
                return None
            
            return {
                "filename": pdf_path.name,
                "filepath": str(pdf_path.absolute()),
                "text": full_text,
                "num_characters": len(full_text),
                "page_boundaries": page_boundaries
            }
            
        except Exception as e:
            console.print(f"  [red]❌ Error processing {pdf_path.name}: {str(e)}[/red]")
            logger.error(f"Error extracting text from {pdf_path}: {e}")
            return None
    
    def extract_from_directory(self, directory: Path) -> List[Dict[str, str]]:
        """
        Extract text from all PDF files in a directory.
        
        Args:
            directory: Path to directory containing PDFs
            
        Returns:
            List of dictionaries containing extracted text and metadata
        """
        pdf_files = list(directory.glob("*.pdf"))
        
        if not pdf_files:
            console.print(f"[yellow]⚠️  No PDF files found in {directory}[/yellow]")
            return []
        
        console.print(f"\n[bold green]Found {len(pdf_files)} PDF file(s)[/bold green]")
        
        documents = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Extracting text from PDFs...", total=len(pdf_files))
            
            for pdf_file in pdf_files:
                doc = self.extract_text_from_pdf(pdf_file)
                if doc:
                    documents.append(doc)
                progress.advance(task)
        
        console.print(f"\n[bold green]✅ Successfully extracted text from {len(documents)} document(s)[/bold green]")
        
        # Print summary
        total_chars = sum(doc["num_characters"] for doc in documents)
        console.print(f"[dim]Total characters extracted: {total_chars:,}[/dim]")
        
        self.documents = documents
        return documents
    
    def clean_text(self, text: str) -> str:
        """
        Clean extracted text by removing extra whitespace and special characters.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        # Replace multiple spaces with single space
        text = " ".join(text.split())
        
        # Remove special characters but keep punctuation
        # This is a basic cleanup - can be enhanced based on needs
        text = text.replace("\x00", "")  # Remove null characters
        text = text.replace("\ufffd", "")  # Remove replacement characters
        
        return text.strip()
    
    def split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences using regex.
        
        Args:
            text: Text to split
            
        Returns:
            List of sentences
        """
        # Split on periods, exclamation marks, question marks followed by space and capital letter
        # Also split on newlines
        sentence_endings = re.compile(r'(?<=[.!?])\s+(?=[A-Z])|(?<=\n)\s*(?=[A-Z])')
        sentences = sentence_endings.split(text)
        
        # Clean and filter
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def chunk_by_sentences(self, text: str, target_chunk_size: int = 2000) -> List[str]:
        """
        Chunk text by combining complete sentences.
        Ensures no sentence is cut off mid-way.
        
        Args:
            text: Text to chunk
            target_chunk_size: Target size for chunks (will be approximate)
            
        Returns:
            List of text chunks with complete sentences
        """
        # Split into sentences
        sentences = self.split_into_sentences(text)
        
        if not sentences:
            return [text]
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence_len = len(sentence)
            
            # If adding this sentence would exceed target size and we have content
            if current_size + sentence_len > target_chunk_size and current_chunk:
                # Save current chunk
                chunks.append(' '.join(current_chunk))
                
                # Start new chunk with overlap of last sentence for context
                if current_chunk:
                    current_chunk = [current_chunk[-1], sentence]
                    current_size = len(current_chunk[-2]) + sentence_len
                else:
                    current_chunk = [sentence]
                    current_size = sentence_len
            else:
                # Add sentence to current chunk
                current_chunk.append(sentence)
                current_size += sentence_len + 1  # +1 for space
        
        # Add final chunk
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def chunk_by_paragraphs(self, text: str, target_chunk_size: int = 2000) -> List[str]:
        """
        Chunk text by paragraphs, ensuring complete semantic units.
        Better for preserving context.
        
        Args:
            text: Text to chunk
            target_chunk_size: Target size for chunks
            
        Returns:
            List of text chunks
        """
        # Split by double newlines (paragraphs) or section markers
        paragraphs = re.split(r'\n\s*\n+', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        if not paragraphs:
            return [text]
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for para in paragraphs:
            para_len = len(para)
            
            # If single paragraph is too large, split by sentences
            if para_len > target_chunk_size * 1.5:
                # If we have accumulated content, save it first
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                    current_chunk = []
                    current_size = 0
                
                # Split large paragraph into sentences
                para_chunks = self.chunk_by_sentences(para, target_chunk_size)
                chunks.extend(para_chunks)
                continue
            
            # If adding this paragraph would exceed target
            if current_size + para_len > target_chunk_size and current_chunk:
                # Save current chunk
                chunks.append('\n\n'.join(current_chunk))
                
                # Start new chunk with this paragraph
                current_chunk = [para]
                current_size = para_len
            else:
                # Add paragraph to current chunk
                current_chunk.append(para)
                current_size += para_len + 2  # +2 for newlines
        
        # Add final chunk
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks
    
    def chunk_text(self, text: str, chunk_size: int = 2000, overlap: int = 400) -> List[str]:
        """
        Split text into chunks using paragraph-based approach.
        Ensures complete sentences and semantic units.
        
        Args:
            text: Text to split
            chunk_size: Target characters per chunk
            overlap: Not used in paragraph-based chunking
            
        Returns:
            List of text chunks with complete sentences
        """
        if len(text) <= chunk_size:
            return [text]
        
        # Use paragraph-based chunking for better semantic preservation
        chunks = self.chunk_by_paragraphs(text, target_chunk_size=chunk_size)
        
        # Filter out very small chunks (less than 100 characters)
        chunks = [c for c in chunks if len(c) >= 100]
        
        return chunks if chunks else [text]
    
    def get_page_number_for_position(self, position: int, page_boundaries: List[Dict]) -> int:
        """
        Find which page a text position belongs to.
        
        Args:
            position: Character position in the full text
            page_boundaries: List of page boundary dictionaries
            
        Returns:
            Page number (1-indexed)
        """
        for page_info in page_boundaries:
            if page_info["start"] <= position < page_info["end"]:
                return page_info["page"]
        # If not found, return last page
        return page_boundaries[-1]["page"] if page_boundaries else 1
    
    def extract_section_heading(self, text: str) -> Optional[str]:
        """
        Extract section heading from chunk text if present.
        Looks for lines that appear to be headings (short, uppercase, numbered, etc.)
        
        Args:
            text: Chunk text to analyze
            
        Returns:
            Section heading or None
        """
        lines = text.strip().split('\n')
        if not lines:
            return None
        
        # Check first few lines for heading patterns
        for line in lines[:3]:
            line = line.strip()
            if not line:
                continue
                
            # Check if it looks like a heading
            # - Short line (< 100 chars)
            # - Starts with number or Roman numeral
            # - All caps or title case
            # - Ends without period (unless it's an abbreviation)
            if len(line) < 100:
                # Pattern: "1. Introduction" or "I. Overview" or "SECTION NAME"
                if (re.match(r'^[IVX]+\.', line) or  # Roman numerals
                    re.match(r'^\d+\.', line) or      # Numbers
                    line.isupper() or                 # All caps
                    (line[0].isupper() and not line.endswith('.'))):  # Title case without period
                    return line
        
        return None
    
    def process_documents(self, documents: List[Dict[str, str]], 
                         chunk_size: int = 1000, 
                         overlap: int = 200) -> List[Dict[str, any]]:
        """
        Process documents: clean text and create chunks with page and section metadata.
        
        Args:
            documents: List of document dictionaries
            chunk_size: Size of each chunk
            overlap: Overlap between chunks
            
        Returns:
            List of processed chunks with metadata
        """
        all_chunks = []
        
        console.print("\n[bold cyan]Processing documents into chunks...[/bold cyan]")
        
        for doc in documents:
            # Get page boundaries from original text
            page_boundaries = doc.get("page_boundaries", [])
            
            # Clean text
            cleaned_text = self.clean_text(doc["text"])
            original_text = doc["text"]
            
            # Create chunks
            chunks = self.chunk_text(cleaned_text, chunk_size, overlap)
            
            # Add metadata to each chunk
            for i, chunk in enumerate(chunks):
                # Try to find where this chunk appears in the original text to get page number
                # Use first 50 chars of chunk to find position
                chunk_start_sample = chunk[:50].strip()
                position_in_original = original_text.find(chunk_start_sample)
                
                page_num = None
                if position_in_original != -1 and page_boundaries:
                    page_num = self.get_page_number_for_position(position_in_original, page_boundaries)
                
                # Try to extract section heading
                section = self.extract_section_heading(chunk)
                
                chunk_metadata = {
                    "text": chunk,
                    "source": doc["filename"],
                    "filepath": doc["filepath"],
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                }
                
                # Add optional metadata
                if page_num:
                    chunk_metadata["page"] = page_num
                if section:
                    chunk_metadata["section"] = section
                
                all_chunks.append(chunk_metadata)
            
            console.print(f"  📝 {doc['filename']}: {len(chunks)} chunks created")
        
        console.print(f"\n[bold green]✅ Created {len(all_chunks)} total chunks[/bold green]")
        return all_chunks
