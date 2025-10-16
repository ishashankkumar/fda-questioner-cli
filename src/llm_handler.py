"""
LLM Integration Module - Generate answers using language models
"""
from typing import Optional, Dict
from rich.console import Console
from src import config

console = Console()


class LLMHandler:
    """Handles LLM-based answer generation"""
    
    def __init__(self, model_type: str = "none"):
        """
        Initialize LLM handler.
        
        Args:
            model_type: Type of LLM to use ("ollama", "openai", "none")
        """
        self.model_type = model_type
        self.llm = None
        
        if model_type == "ollama":
            self._init_ollama()
        elif model_type == "openai":
            self._init_openai()
    
    def _init_ollama(self):
        """Initialize Ollama LLM"""
        try:
            from langchain_community.llms import Ollama
            self.llm = Ollama(
                model=config.OLLAMA_MODEL,
                base_url=config.OLLAMA_BASE_URL,
                temperature=config.TEMPERATURE
            )
            # Silently initialized
        except Exception as e:
            console.print(f"[yellow]⚠️  Could not initialize Ollama: {e}[/yellow]")
            console.print("[dim]Install Ollama from https://ollama.ai and run: ollama pull llama3.2:3b[/dim]")
            self.llm = None
    
    def _init_openai(self):
        """Initialize OpenAI LLM"""
        try:
            from langchain_openai import ChatOpenAI
            
            if not config.OPENAI_API_KEY:
                console.print("[yellow]⚠️  OPENAI_API_KEY not found in environment[/yellow]")
                console.print("[dim]Set it with: export OPENAI_API_KEY='sk-your-key'[/dim]")
                console.print("[dim]Or see OPENAI_SETUP.md for more options[/dim]")
                self.llm = None
                return
            
            self.llm = ChatOpenAI(
                model=config.OPENAI_MODEL,
                temperature=config.TEMPERATURE,
                api_key=config.OPENAI_API_KEY
            )
            # Silently initialized
        except Exception as e:
            console.print(f"[yellow]⚠️  Could not initialize OpenAI: {e}[/yellow]")
            self.llm = None
    
    def is_available(self) -> bool:
        """Check if LLM is available"""
        return self.llm is not None
    
    def generate_answer(self, prompt: str) -> Optional[str]:
        """
        Generate answer using LLM.
        
        Args:
            prompt: The prompt containing context and question
            
        Returns:
            Generated answer or None if LLM not available
        """
        if not self.is_available():
            return None
        
        try:
            response = self.llm.invoke(prompt)
            
            # Handle different response types
            if hasattr(response, 'content'):
                return response.content
            return str(response)
            
        except Exception as e:
            console.print(f"[red]❌ LLM generation error: {e}[/red]")
            return None


def test_llm():
    """Test LLM availability"""
    console.print("[bold blue]Testing LLM Availability[/bold blue]\n")
    
    # Test Ollama
    console.print("[cyan]Testing Ollama...[/cyan]")
    ollama_handler = LLMHandler("ollama")
    
    if ollama_handler.is_available():
        console.print("[green]✅ Ollama is available![/green]")
        
        # Quick test
        test_prompt = "What is 2+2? Answer in one short sentence."
        answer = ollama_handler.generate_answer(test_prompt)
        console.print(f"Test answer: {answer}\n")
    else:
        console.print("[yellow]❌ Ollama not available[/yellow]\n")
    
    # Test OpenAI
    console.print("[cyan]Testing OpenAI...[/cyan]")
    openai_handler = LLMHandler("openai")
    
    if openai_handler.is_available():
        console.print("[green]✅ OpenAI is available![/green]")
    else:
        console.print("[yellow]❌ OpenAI not available (no API key)[/yellow]\n")
    
    console.print("\n[bold]Recommendation:[/bold]")
    console.print("For best answers, install Ollama:")
    console.print("  1. Visit https://ollama.ai")
    console.print("  2. Install Ollama")
    console.print("  3. Run: [cyan]ollama pull llama3.2:3b[/cyan]")
    console.print("  4. Use: [cyan]python cli.py ask --use-llm[/cyan]")


if __name__ == "__main__":
    test_llm()
