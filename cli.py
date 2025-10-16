#!/usr/bin/env python3
"""
FDA Questioner CLI - Main entry point
"""
import click
from pathlib import Path
from rich.console import Console
from src.pdf_processor import PDFProcessor
from src.vector_store import VectorStore
from src.qa_system import QuestionAnswerer
import config

console = Console()


@click.group()
def cli():
    """FDA Questioner - Ask questions about your PDF documents"""
    pass


@cli.command()
@click.option('--pdf-dir', default='./', help='Directory containing PDF files')
@click.option('--reset', is_flag=True, help='Clear existing index before training')
def train(pdf_dir, reset):
    """Train the model on PDF documents"""
    console.print(f"[bold green]🚀 Starting training process...[/bold green]")
    console.print(f"[dim]PDF Directory: {pdf_dir}[/dim]")
    
    if reset:
        console.print("[yellow]⚠️  Reset flag set - will clear existing index[/yellow]")
    
    console.print()
    
    # Step 1: Extract text from PDFs
    console.print("[bold blue]Phase 1: PDF Text Extraction[/bold blue]")
    processor = PDFProcessor()
    
    pdf_path = Path(pdf_dir)
    if not pdf_path.exists():
        console.print(f"[red]❌ Error: Directory '{pdf_dir}' does not exist[/red]")
        return
    
    docs = processor.extract_from_directory(pdf_path)
    
    if not docs:
        console.print("[red]❌ No PDF documents found or processed[/red]")
        return
    
    # Step 2: Process and chunk documents
    console.print(f"\n[bold blue]Phase 2: Document Processing[/bold blue]")
    chunks = processor.process_documents(
        docs, 
        chunk_size=config.CHUNK_SIZE,
        overlap=config.CHUNK_OVERLAP
    )
    
    if not chunks:
        console.print("[red]❌ Failed to create document chunks[/red]")
        return
    
    # Step 3: Create vector store and embeddings
    console.print(f"\n[bold blue]Phase 3: Vector Store Creation[/bold blue]")
    vector_store = VectorStore()
    vector_store.add_documents(chunks, reset=reset)
    
    # Success message
    console.print(f"\n[bold green]{'='*60}[/bold green]")
    console.print(f"[bold green]✅ Training Complete![/bold green]")
    console.print(f"[bold green]{'='*60}[/bold green]")
    console.print(f"\n📊 [bold]Summary:[/bold]")
    console.print(f"  • Documents processed: {len(docs)}")
    console.print(f"  • Total chunks created: {len(chunks)}")
    console.print(f"  • Vector store: {config.VECTOR_STORE_DIR}")
    console.print(f"\n💡 [bold]Next step:[/bold] Run [cyan]python cli.py ask[/cyan] to start asking questions!")
    console.print()


@cli.command()
@click.option('--question', '-q', help='Ask a single question (non-interactive mode)')
@click.option('--use-llm', is_flag=True, help='Use LLM for better answers (requires Ollama or OpenAI)')
@click.option('--llm-type', default='ollama', type=click.Choice(['ollama', 'openai']), help='Type of LLM to use')
@click.option('--quiet', is_flag=True, help='Only show answer, no sources or metadata')
@click.option('--json', 'output_json', is_flag=True, help='Output in JSON format')
def ask(question, use_llm, llm_type, quiet, output_json):
    """Start interactive question-answering session"""
    import json as json_module
    
    # Initialize vector store and QA system
    try:
        vector_store = VectorStore()
        stats = vector_store.get_stats()
        
        if not stats["exists"]:
            if not output_json:
                console.print("[red]❌ No index found. Please train first:[/red]")
                console.print("[dim]  python cli.py train --pdf-dir ./[/dim]")
            else:
                print(json_module.dumps({"error": "No index found. Please train first."}))
            return
        
        # Silently load - only show question/answer
        
        # Initialize QA system
        qa = QuestionAnswerer(vector_store, use_llm=use_llm, llm_type=llm_type)
        
        # Single question mode
        if question:
            result = qa.answer_question(question)
            
            # JSON output mode
            if output_json:
                output_data = {
                    "question": question,
                    "answer": result['answer'],
                    "confidence": result['confidence'],
                    "method": result['method'],
                    "sources": [
                        {
                            "file": s['file'],
                            "page": s.get('page'),
                            "section": s.get('section'),
                            "chunk": s.get('chunk'),
                            "similarity": s['similarity']
                        }
                        for s in result['sources']
                    ]
                }
                print(json_module.dumps(output_data, indent=2))
                return
            
            # Quiet mode - only answer
            if quiet:
                print(result['answer'])
                return
            
            # Normal mode with sources
            console.print(f"\n[bold cyan]Question:[/bold cyan] {question}\n")
            console.print(f"\n[bold]{result['answer']}[/bold]\n")
            
            if result['sources']:
                console.print(f"[dim]Sources:[/dim]")
                for i, source in enumerate(result['sources'], 1):
                    # Build source reference
                    location_parts = []
                    
                    if 'page' in source:
                        location_parts.append(f"p.{source['page']}")
                    
                    if 'section' in source:
                        location_parts.append(f'"{source["section"]}"')
                    
                    if not location_parts and 'chunk' in source:
                        location_parts.append(f"chunk {source['chunk']}")
                    
                    location = ", ".join(location_parts) if location_parts else "N/A"
                    
                    # Shorten filename for cleaner display
                    filename = source['file']
                    if len(filename) > 50:
                        filename = "..." + filename[-47:]
                    
                    console.print(
                        f"  [dim]{i}.[/dim] {filename} [dim]({location}, {source['similarity']:.0%})[/dim]"
                    )
                
                # Only show method/confidence if not using LLM or low confidence
                if result['method'] != 'llm_generated' or result['confidence'] < 0.5:
                    console.print(f"\n[dim italic]Note: {result['method']} | Confidence: {result['confidence']:.0%}[/dim italic]")
            
            console.print()  # Extra newline for spacing
            return
        
        # Interactive mode (doesn't support quiet/json)
        if quiet or output_json:
            console.print("[yellow]Note: --quiet and --json only work with -q (single question mode)[/yellow]")
        qa.interactive_session()
        
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")


@cli.command()
def list():
    """List all indexed documents"""
    console.print("[bold cyan]📚 Indexed Documents[/bold cyan]\n")
    
    vector_store = VectorStore()
    stats = vector_store.get_stats()
    
    if not stats["exists"]:
        console.print("[yellow]⚠️  No documents indexed yet[/yellow]")
        console.print("[dim]Run 'python cli.py train' to index documents[/dim]")
        return
    
    info = stats["collection_info"]
    if info:
        console.print(f"[bold]Documents:[/bold]")
        for i, source in enumerate(info["sources"], 1):
            console.print(f"  {i}. {source}")
        
        console.print(f"\n[bold]Statistics:[/bold]")
        console.print(f"  • Total chunks: {info['num_chunks']}")
        console.print(f"  • Embedding model: {info['embedding_model']}")
    else:
        console.print(f"[bold]Total chunks:[/bold] {stats['num_chunks']}")


@cli.command()
def clear():
    """Clear the document index"""
    console.print("[bold red]🗑️  Clearing document index...[/bold red]\n")
    
    vector_store = VectorStore()
    stats = vector_store.get_stats()
    
    if not stats["exists"]:
        console.print("[yellow]⚠️  No index to clear[/yellow]")
        return
    
    # Confirm
    console.print(f"This will delete {stats['num_chunks']} chunks from the index.")
    confirm = click.confirm("Are you sure?", default=False)
    
    if confirm:
        if vector_store.clear():
            console.print("\n[bold green]✅ Index cleared successfully[/bold green]")
        else:
            console.print("\n[bold red]❌ Failed to clear index[/bold red]")
    else:
        console.print("\n[dim]Operation cancelled[/dim]")


@cli.command()
def status():
    """Show index statistics"""
    console.print("[bold magenta]📊 Index Status[/bold magenta]\n")
    
    vector_store = VectorStore()
    stats = vector_store.get_stats()
    
    if not stats["exists"]:
        console.print("[yellow]⚠️  No index found[/yellow]")
        console.print("[dim]Run 'python cli.py train' to create an index[/dim]")
        return
    
    info = stats["collection_info"]
    
    console.print(f"[bold green]✅ Index is ready[/bold green]\n")
    console.print(f"[bold]Storage:[/bold] {config.VECTOR_STORE_DIR}")
    console.print(f"[bold]Total chunks:[/bold] {stats['num_chunks']}")
    
    if info:
        console.print(f"[bold]Documents:[/bold] {len(info['sources'])}")
        console.print(f"[bold]Embedding model:[/bold] {info['embedding_model']}")
        console.print(f"\n[bold]Indexed files:[/bold]")
        for source in info["sources"]:
            console.print(f"  • {source}")
    
    console.print(f"\n[dim]Ready to answer questions! Run 'python cli.py ask'[/dim]")


if __name__ == '__main__':
    cli()
