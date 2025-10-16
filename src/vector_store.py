"""
Vector Store Module - Handle embeddings and similarity search
"""
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from src import config
import json

console = Console()


class VectorStore:
    """Manages document embeddings and similarity search using ChromaDB"""
    
    def __init__(self, persist_directory: Optional[Path] = None):
        """
        Initialize the vector store.
        
        Args:
            persist_directory: Directory to persist the vector database
        """
        self.persist_directory = persist_directory or config.VECTOR_STORE_DIR
        self.embedding_model_name = config.EMBEDDING_MODEL
        
        # Load embedding model silently
        self.embedding_model = SentenceTransformer(self.embedding_model_name)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Collection name
        self.collection_name = "fda_documents"
        self.collection = None
    
    def create_embeddings(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings to embed
            batch_size: Batch size for encoding
            
        Returns:
            List of embedding vectors
        """
        console.print(f"\n[cyan]Generating embeddings for {len(texts)} chunks...[/cyan]")
        
        embeddings = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            task = progress.add_task("Creating embeddings...", total=len(texts))
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                batch_embeddings = self.embedding_model.encode(
                    batch,
                    show_progress_bar=False,
                    convert_to_numpy=True
                )
                embeddings.extend(batch_embeddings.tolist())
                progress.advance(task, len(batch))
        
        console.print(f"[green]✅ Generated {len(embeddings)} embeddings[/green]")
        return embeddings
    
    def create_collection(self, reset: bool = False):
        """
        Create or get the ChromaDB collection.
        
        Args:
            reset: If True, delete existing collection and create new one
        """
        try:
            if reset:
                try:
                    self.client.delete_collection(self.collection_name)
                    console.print(f"[yellow]🗑️  Deleted existing collection[/yellow]")
                except Exception:
                    pass  # Collection doesn't exist, that's fine
            
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "FDA document embeddings"}
            )
            console.print(f"[green]✅ Collection ready: {self.collection_name}[/green]")
            
        except Exception as e:
            console.print(f"[red]❌ Error creating collection: {e}[/red]")
            raise
    
    def add_documents(self, chunks: List[Dict[str, any]], reset: bool = False):
        """
        Add document chunks to the vector store.
        
        Args:
            chunks: List of document chunks with text and metadata
            reset: If True, clear existing documents first
        """
        if not chunks:
            console.print("[yellow]⚠️  No chunks to add[/yellow]")
            return
        
        console.print(f"\n[bold cyan]📚 Adding {len(chunks)} chunks to vector store...[/bold cyan]")
        
        # Create collection
        self.create_collection(reset=reset)
        
        # Extract texts and metadata
        texts = [chunk["text"] for chunk in chunks]
        
        # Generate embeddings
        embeddings = self.create_embeddings(texts)
        
        # Prepare data for ChromaDB
        ids = [f"chunk_{i}" for i in range(len(chunks))]
        metadatas = []
        for chunk in chunks:
            metadata = {
                "source": chunk["source"],
                "filepath": chunk["filepath"],
                "chunk_index": chunk["chunk_index"],
                "total_chunks": chunk["total_chunks"]
            }
            # Add optional metadata if present
            if "page" in chunk:
                metadata["page"] = chunk["page"]
            if "section" in chunk:
                metadata["section"] = chunk["section"]
            metadatas.append(metadata)
        
        # Add to collection in batches
        console.print("[cyan]Storing in vector database...[/cyan]")
        batch_size = 100
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            task = progress.add_task("Storing chunks...", total=len(chunks))
            
            for i in range(0, len(chunks), batch_size):
                end_idx = min(i + batch_size, len(chunks))
                
                self.collection.add(
                    embeddings=embeddings[i:end_idx],
                    documents=texts[i:end_idx],
                    metadatas=metadatas[i:end_idx],
                    ids=ids[i:end_idx]
                )
                progress.advance(task, end_idx - i)
        
        # Save collection info
        self._save_collection_info(chunks)
        
        console.print(f"\n[bold green]✅ Successfully stored {len(chunks)} chunks in vector store![/bold green]")
    
    def _save_collection_info(self, chunks: List[Dict[str, any]]):
        """Save metadata about the collection"""
        info = {
            "num_chunks": len(chunks),
            "sources": list(set(chunk["source"] for chunk in chunks)),
            "embedding_model": self.embedding_model_name,
        }
        
        info_path = self.persist_directory / "collection_info.json"
        with open(info_path, "w") as f:
            json.dump(info, f, indent=2)
    
    def load_collection_info(self) -> Optional[Dict]:
        """Load metadata about the collection"""
        info_path = self.persist_directory / "collection_info.json"
        if info_path.exists():
            with open(info_path, "r") as f:
                return json.load(f)
        return None
    
    def search(self, query: str, top_k: int = None) -> List[Dict[str, any]]:
        """
        Search for similar documents using a query.
        
        Args:
            query: Search query text
            top_k: Number of results to return
            
        Returns:
            List of dictionaries containing results with text, metadata, and scores
        """
        if top_k is None:
            top_k = config.TOP_K_DOCUMENTS
        
        if not self.collection:
            try:
                self.collection = self.client.get_collection(self.collection_name)
            except Exception:
                console.print("[red]❌ No collection found. Please train first.[/red]")
                return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query], convert_to_numpy=True)[0].tolist()
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        formatted_results = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                # Convert distance to similarity score (lower distance = higher similarity)
                # ChromaDB uses L2 distance, so we convert it to a 0-1 similarity score
                distance = results["distances"][0][i]
                similarity = 1 / (1 + distance)  # Simple conversion
                
                formatted_results.append({
                    "text": doc,
                    "metadata": results["metadatas"][0][i],
                    "similarity": similarity,
                    "distance": distance
                })
        
        return formatted_results
    
    def get_stats(self) -> Dict[str, any]:
        """Get statistics about the vector store"""
        try:
            if not self.collection:
                self.collection = self.client.get_collection(self.collection_name)
            
            count = self.collection.count()
            info = self.load_collection_info()
            
            return {
                "exists": True,
                "num_chunks": count,
                "collection_info": info
            }
        except Exception:
            return {
                "exists": False,
                "num_chunks": 0,
                "collection_info": None
            }
    
    def clear(self):
        """Clear all documents from the vector store"""
        try:
            self.client.delete_collection(self.collection_name)
            
            # Remove info file
            info_path = self.persist_directory / "collection_info.json"
            if info_path.exists():
                info_path.unlink()
            
            console.print("[green]✅ Vector store cleared[/green]")
            return True
        except Exception as e:
            console.print(f"[red]❌ Error clearing vector store: {e}[/red]")
            return False
def test_vector_store():
    """Test the vector store functionality"""
    console.print("[bold blue]Testing Vector Store...[/bold blue]\n")
    
    # Create sample chunks
    sample_chunks = [
        {
            "text": "Computer software assurance is a critical aspect of medical device quality.",
            "source": "test.pdf",
            "filepath": "/test/test.pdf",
            "chunk_index": 0,
            "total_chunks": 3
        },
        {
            "text": "The FDA provides guidance on software validation for medical devices.",
            "source": "test.pdf",
            "filepath": "/test/test.pdf",
            "chunk_index": 1,
            "total_chunks": 3
        },
        {
            "text": "Quality system regulations ensure safety and effectiveness of medical devices.",
            "source": "test.pdf",
            "filepath": "/test/test.pdf",
            "chunk_index": 2,
            "total_chunks": 3
        }
    ]
    
    # Initialize vector store
    test_dir = Path(".vectorstore_test")
    vs = VectorStore(persist_directory=test_dir)
    
    # Add documents
    vs.add_documents(sample_chunks, reset=True)
    
    # Test search
    console.print("\n[bold blue]Testing search...[/bold blue]")
    query = "What is software validation?"
    console.print(f"Query: [cyan]{query}[/cyan]\n")
    
    results = vs.search(query, top_k=2)
    
    for i, result in enumerate(results, 1):
        console.print(f"[bold]Result {i}:[/bold] (similarity: {result['similarity']:.3f})")
        console.print(f"[dim]{result['text'][:100]}...[/dim]\n")
    
    # Get stats
    stats = vs.get_stats()
    console.print(f"\n[bold green]✅ Vector Store Test Passed![/bold green]")
    console.print(f"Total chunks stored: {stats['num_chunks']}")
    
    # Cleanup
    import shutil
    if test_dir.exists():
        shutil.rmtree(test_dir)
        console.print("[dim]Test directory cleaned up[/dim]")


if __name__ == "__main__":
    test_vector_store()
