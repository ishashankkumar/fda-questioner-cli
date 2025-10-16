"""
Question Answering Module - Generate answers from retrieved context
"""
from typing import List, Dict, Optional
from rich.console import Console
from src.vector_store import VectorStore
from src.llm_handler import LLMHandler
from src import config

console = Console()


class QuestionAnswerer:
    """Handles question answering using retrieved context"""
    
    def __init__(self, vector_store: VectorStore, use_llm: bool = False, llm_type: str = "ollama"):
        """
        Initialize the Question Answerer.
        
        Args:
            vector_store: VectorStore instance for retrieving relevant documents
            use_llm: Whether to use an LLM for answer generation
            llm_type: Type of LLM to use ("ollama", "openai", "none")
        """
        self.vector_store = vector_store
        self.similarity_threshold = config.SIMILARITY_THRESHOLD
        self.use_llm = use_llm
        self.llm_handler = None
        
        if use_llm:
            self.llm_handler = LLMHandler(llm_type)
            if not self.llm_handler.is_available():
                console.print("[yellow]⚠️  LLM not available, falling back to retrieval-only mode[/yellow]")
                self.use_llm = False
    
    def retrieve_context(self, question: str, top_k: int = None) -> List[Dict[str, any]]:
        """
        Retrieve relevant context for a question.
        
        Args:
            question: User's question
            top_k: Number of documents to retrieve
            
        Returns:
            List of relevant document chunks with metadata
        """
        if top_k is None:
            top_k = config.TOP_K_DOCUMENTS
        
        results = self.vector_store.search(question, top_k=top_k)
        return results
    
    def check_relevance(self, results: List[Dict[str, any]]) -> bool:
        """
        Check if retrieved results are relevant enough to answer.
        
        Args:
            results: List of search results with similarity scores
            
        Returns:
            True if results are relevant, False otherwise
        """
        if not results:
            return False
        
        # Check if the best result meets the threshold
        best_similarity = results[0]["similarity"]
        return best_similarity >= self.similarity_threshold
    
    def format_context(self, results: List[Dict[str, any]]) -> str:
        """
        Format retrieved results into a context string.
        
        Args:
            results: List of search results
            
        Returns:
            Formatted context string
        """
        context_parts = []
        for i, result in enumerate(results, 1):
            source = result["metadata"]["source"]
            text = result["text"]
            context_parts.append(f"[Document {i}: {source}]\n{text}\n")
        
        return "\n".join(context_parts)
    
    def create_prompt(self, question: str, context: str) -> str:
        """
        Create a prompt for the LLM with context and question.
        
        Args:
            question: User's question
            context: Retrieved context
            
        Returns:
            Formatted prompt
        """
        prompt = f"""You are a helpful AI assistant that answers questions based on provided documents.

IMPORTANT INSTRUCTIONS:
1. Answer the question using ONLY the information from the provided context
2. If the answer is not in the context, respond with: "I don't know the answer to that question based on the provided documents."
3. Be concise and accurate
4. Cite which document number you're referencing when possible
5. Do not make up information or use external knowledge

CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""
        
        return prompt
    
    def generate_answer_with_llm(self, question: str, context: str, results: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Generate answer using an LLM.
        
        Args:
            question: User's question
            context: Retrieved context
            results: Search results
            
        Returns:
            Dictionary with answer and metadata
        """
        if not self.llm_handler or not self.llm_handler.is_available():
            return self.generate_answer_simple(question, context, results)
        
        # Create prompt
        prompt = self.create_prompt(question, context)
        
        # Generate answer (removed verbose message)
        answer = self.llm_handler.generate_answer(prompt)
        
        if not answer:
            console.print("[yellow]⚠️  LLM failed, using retrieval-only[/yellow]")
            return self.generate_answer_simple(question, context, results)
        
        # Check if LLM said "I don't know"
        if "i don't know" in answer.lower() or "not in the" in answer.lower():
            return {
                "answer": "I don't know the answer to that question based on the provided documents.",
                "sources": [],
                "confidence": results[0]["similarity"] if results else 0.0,
                "method": "llm_unknown"
            }
        
        sources = []
        for result in results[:3]:
            source_info = {
                "file": result["metadata"]["source"],
                "similarity": result["similarity"],
            }
            
            # Add page number if available
            if "page" in result["metadata"]:
                source_info["page"] = result["metadata"]["page"]
            
            # Add section heading if available
            if "section" in result["metadata"]:
                source_info["section"] = result["metadata"]["section"]
            
            # Fallback to chunk info if no page/section
            if "page" not in source_info and "section" not in source_info:
                source_info["chunk"] = f"{result['metadata']['chunk_index'] + 1}/{result['metadata']['total_chunks']}"
            
            sources.append(source_info)
        
        return {
            "answer": answer,
            "sources": sources,
            "confidence": results[0]["similarity"] if results else 0.0,
            "method": "llm_generated"
        }
    
    def generate_answer_simple(self, question: str, context: str, results: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Generate a simple answer using retrieval only (no LLM).
        This is a fallback method that returns relevant excerpts.
        
        Args:
            question: User's question
            context: Retrieved context
            results: Search results
            
        Returns:
            Dictionary with answer and metadata
        """
        if not results:
            return {
                "answer": "I don't know the answer to that question based on the provided documents.",
                "sources": [],
                "confidence": 0.0,
                "method": "retrieval_only"
            }
        
        # Use the most relevant chunk as the primary answer
        best_result = results[0]
        text = best_result['text'].strip()
        similarity = best_result['similarity']
        
        # Build answer starting with the most relevant chunk
        answer_parts = []
        answer_parts.append("Based on the documents:\n")
        answer_parts.append(f"\n{text}")
        
        # Only add additional context if significantly relevant
        if len(results) > 1 and results[1]['similarity'] >= self.similarity_threshold * 0.9:
            # Add one more highly relevant chunk
            answer_parts.append(f"\n\n---\n\nAdditional relevant information:\n")
            answer_parts.append(results[1]['text'].strip())
        
        sources = []
        for result in results[:3]:
            source_info = {
                "file": result["metadata"]["source"],
                "similarity": result["similarity"],
            }
            
            # Add page number if available
            if "page" in result["metadata"]:
                source_info["page"] = result["metadata"]["page"]
            
            # Add section heading if available
            if "section" in result["metadata"]:
                source_info["section"] = result["metadata"]["section"]
            
            # Fallback to chunk info if no page/section
            if "page" not in source_info and "section" not in source_info:
                source_info["chunk"] = f"{result['metadata']['chunk_index'] + 1}/{result['metadata']['total_chunks']}"
            
            sources.append(source_info)
        
        return {
            "answer": "\n".join(answer_parts),
            "sources": sources,
            "confidence": similarity,
            "method": "retrieval_only"
        }
    
    def answer_question(self, question: str) -> Dict[str, any]:
        """
        Answer a question using the knowledge base.
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with answer, sources, and confidence
        """
        # Retrieve relevant context
        results = self.retrieve_context(question)
        
        # Check if results are relevant enough
        if not self.check_relevance(results):
            return {
                "answer": "I don't know the answer to that question based on the provided documents.",
                "sources": [],
                "confidence": results[0]["similarity"] if results else 0.0,
                "method": "low_confidence"
            }
        
        # Format context
        context = self.format_context(results)
        
        # Use LLM if available and enabled
        if self.use_llm and self.llm_handler and self.llm_handler.is_available():
            return self.generate_answer_with_llm(question, context, results)
        else:
            return self.generate_answer_simple(question, context, results)
    
    def interactive_session(self):
        """
        Start an interactive question-answering session.
        """
        console.print("\n[bold]Interactive Q&A[/bold] [dim](type 'quit' to exit)[/dim]\n")
        
        question_count = 0
        
        while True:
            try:
                # Get user input with cleaner prompt
                console.print("[bold cyan]Q:[/bold cyan] ", end="")
                question = input().strip()
                
                # Check for exit commands
                if question.lower() in ['quit', 'exit', 'q']:
                    if question_count > 0:
                        console.print(f"\n[dim]Asked {question_count} question(s). Goodbye![/dim]")
                    break
                
                if not question:
                    continue
                
                question_count += 1
                
                # Get answer (removed searching message)
                result = self.answer_question(question)
                
                # Display answer with clean formatting
                console.print(f"\n[bold]{result['answer']}[/bold]\n")
                
                # Display metadata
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
                        
                        # Shorten filename
                        filename = source['file']
                        if len(filename) > 50:
                            filename = "..." + filename[-47:]
                        
                        console.print(
                            f"  [dim]{i}.[/dim] {filename} [dim]({location}, {source['similarity']:.0%})[/dim]"
                        )
                    
                    # Only show confidence if low
                    if result['confidence'] < 0.5:
                        console.print(f"\n[dim italic]Note: Low confidence ({result['confidence']:.0%})[/dim italic]")
                else:
                    console.print(f"[dim]No relevant sources found[/dim]")
                
                console.print()
                
            except KeyboardInterrupt:
                console.print("\n\n[bold green]👋 Goodbye! Asked {} question(s).[/bold green]".format(question_count))
                break
            except Exception as e:
                console.print(f"\n[red]❌ Error: {e}[/red]\n")
