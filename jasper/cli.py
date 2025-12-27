"""
CLI entry point for Jasper CLI Coder.

Implements terminal commands using Typer framework.
All commands integrate with the memory system in .ai/ folder.
"""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

from jasper import memory
from jasper.providers import get_manager, ProviderError, ModelNotFoundError, ProviderUnavailableError

# Initialize Typer app and Rich console
app = typer.Typer(
    name="jasper",
    help="Jasper CLI Coder - A terminal-based AI coding assistant with persistent memory",
    add_completion=False
)
console = Console()


@app.command()
def init(force: bool = typer.Option(False, "--force", "-f", help="Recreate .ai/ folder if it exists")):
    """
    Initialize or validate the .ai/ memory folder structure.
    
    Creates all required memory files if they don't exist.
    Use --force to recreate the structure.
    """
    ai_dir = Path.cwd() / ".ai"
    
    try:
        # Check if .ai/ already exists
        if ai_dir.exists() and not force:
            console.print("✓ [green].ai/ folder already exists[/green]")
            
            # Validate structure
            validation = memory.validate_ai_structure()
            all_exist = all(validation.values())
            
            if all_exist:
                console.print("✓ [green]All required files present[/green]")
                memory.append_log("INFO", "INIT_CHECK", "Validated existing .ai/ structure")
            else:
                console.print("⚠ [yellow]Some files are missing:[/yellow]")
                for file, exists in validation.items():
                    if not exists:
                        console.print(f"  ✗ [red]{file}[/red]")
                console.print("\n[yellow]Run 'jasper init --force' to recreate missing files[/yellow]")
                memory.append_log("WARNING", "INIT_CHECK", "Missing files in .ai/ structure")
                raise typer.Exit(1)
        
        elif force and ai_dir.exists():
            console.print("[yellow]⚠ --force specified: This would recreate .ai/ folder[/yellow]")
            console.print("[red]Not implemented yet - manual recreation required[/red]")
            raise typer.Exit(1)
        
        else:
            console.print("[red]✗ .ai/ folder not found[/red]")
            console.print("\n[yellow]The .ai/ folder must be created manually for now.[/yellow]")
            console.print("[yellow]This project was bootstrapped with the folder already in place.[/yellow]")
            raise typer.Exit(1)
        
        console.print("\n✅ [bold green]Initialization check complete[/bold green]")
        
    except Exception as e:
        console.print(f"[red]Error during initialization: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def status():
    """
    Display current project status from .ai/STATUS.md.
    
    Shows the current phase, last action, and next steps.
    """
    try:
        # Read status from memory
        status_content = memory.read_status()
        mem = memory.read_memory()
        
        # Display status with Rich formatting
        console.print("\n[bold cyan]📊 Jasper CLI Coder - Current Status[/bold cyan]\n")
        
        # Show current phase
        console.print(f"[bold]Phase:[/bold] {mem.get('phase_name', 'Unknown')}")
        console.print(f"[bold]Last Updated:[/bold] {mem.get('last_updated', 'Unknown')}\n")
        
        # Show STATUS.md content in a panel
        console.print(Panel(
            Markdown(status_content),
            title="[bold]Status Details[/bold]",
            border_style="cyan"
        ))
        
        # Show quick stats
        stats_table = Table(show_header=False, box=None)
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Value", style="green")
        
        stats_table.add_row("Key Facts", str(len(mem.get('key_facts', []))))
        stats_table.add_row("Completed Tasks", str(len(mem.get('completed_tasks', []))))
        stats_table.add_row("Next Actions", str(len(mem.get('next_actions', []))))
        
        console.print("\n[bold]Memory Stats:[/bold]")
        console.print(stats_table)
        
        # Log the status check
        memory.append_log("INFO", "STATUS_CHECK", "User viewed current status")
        
    except FileNotFoundError as e:
        console.print(f"[red]Error: {e}[/red]")
        console.print("\n[yellow]Run 'jasper init' to create the .ai/ folder[/yellow]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Unexpected error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def doctor():
    """
    Run health checks on the .ai/ memory system.
    
    Validates that all required files exist and are accessible.
    """
    try:
        console.print("\n[bold cyan]🔍 Running Jasper Health Check[/bold cyan]\n")
        
        # Check 1: .ai/ folder exists
        ai_dir = Path.cwd() / ".ai"
        if ai_dir.exists():
            console.print("✓ [green].ai/ folder exists[/green]")
        else:
            console.print("✗ [red].ai/ folder not found[/red]")
            console.print("\n[yellow]Run 'jasper init' to create it[/yellow]")
            raise typer.Exit(1)
        
        # Check 2: Validate all required files
        console.print("\n[bold]Checking required files:[/bold]")
        validation = memory.validate_ai_structure()
        
        file_table = Table(show_header=True)
        file_table.add_column("File", style="cyan")
        file_table.add_column("Status", style="white")
        
        all_exist = True
        for file, exists in sorted(validation.items()):
            status = "✓ [green]Present[/green]" if exists else "✗ [red]Missing[/red]"
            file_table.add_row(file, status)
            if not exists:
                all_exist = False
        
        console.print(file_table)
        
        # Check 3: Try reading key files
        if all_exist:
            console.print("\n[bold]Testing file access:[/bold]")
            
            try:
                status_content = memory.read_status()
                console.print("✓ [green]Can read STATUS.md[/green]")
            except Exception as e:
                console.print(f"✗ [red]Cannot read STATUS.md: {e}[/red]")
                all_exist = False
            
            try:
                mem = memory.read_memory()
                console.print("✓ [green]Can read and parse MEMORY.json[/green]")
            except Exception as e:
                console.print(f"✗ [red]Cannot read MEMORY.json: {e}[/red]")
                all_exist = False
            
            try:
                idx = memory.read_index()
                console.print("✓ [green]Can read and parse INDEX.json[/green]")
            except Exception as e:
                console.print(f"✗ [red]Cannot read INDEX.json: {e}[/red]")
                all_exist = False
        
        # Check 4: Summary
        console.print()
        if all_exist:
            console.print("✅ [bold green]All health checks passed![/bold green]")
            console.print("\n[green]The .ai/ memory system is functioning correctly.[/green]")
            memory.append_log("INFO", "DOCTOR_CHECK", "Health check passed - all systems OK")
        else:
            console.print("❌ [bold red]Health check failed[/bold red]")
            console.print("\n[yellow]Some issues were detected. Please fix them before continuing.[/yellow]")
            memory.append_log("WARNING", "DOCTOR_CHECK", "Health check failed - issues detected")
            raise typer.Exit(1)
        
    except typer.Exit:
        raise
    except Exception as e:
        console.print(f"\n[red]Unexpected error during health check: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def ask(
    prompt: str = typer.Argument(..., help="The prompt or question to send to the model"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="Model to use (default from memory)")
):
    """
    Ask the LLM a single question and get a response.
    
    This is a one-shot interaction - no conversation history is maintained.
    For multi-turn conversations, use 'jasper chat' instead.
    """
    try:
        console.print(f"\n[dim]Using model: {model or '(default)'}[/dim]")
        console.print("[dim]Sending request...[/dim]\n")
        
        # Get provider manager and route to appropriate provider
        manager = get_manager()
        provider = manager.get_provider(model)
        
        # Generate response
        response = provider.generate(prompt, model=model)
        
        # Display response in a panel
        console.print(Panel(
            Markdown(response),
            title=f"[bold cyan]Response from {provider.get_name()}[/bold cyan]",
            border_style="cyan"
        ))
        
        # Log interaction
        memory.append_log(
            "AI_INTERACTION",
            "ASK",
            f"Model: {model or 'default'} | Prompt length: {len(prompt)} chars"
        )
        
    except ModelNotFoundError as e:
        console.print(f"[red]Model Error: {e}[/red]")
        console.print("\n[yellow]Run 'jasper models' to see available models[/yellow]")
        raise typer.Exit(1)
    
    except ProviderUnavailableError as e:
        console.print(f"[red]Provider Error: {e}[/red]")
        console.print("\n[yellow]Make sure the provider (e.g., Ollama) is running[/yellow]")
        raise typer.Exit(1)
    
    except ProviderError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)
    
    except Exception as e:
        console.print(f"[red]Unexpected error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def chat(
    model: Optional[str] = typer.Option(None, "--model", "-m", help="Model to use (default from memory)")
):
    """
    Start an interactive chat session with the LLM.
    
    Type your messages and get responses. Type 'exit', 'quit', or press Ctrl+C to end.
    Conversation history is maintained during the session but not persisted.
    """
    try:
        # Get provider manager
        manager = get_manager()
        provider = manager.get_provider(model)
        
        actual_model = model or manager._get_default_model()
        
        console.print(f"\n[bold cyan]💬 Chat Session Started[/bold cyan]")
        console.print(f"[dim]Model: {actual_model}[/dim]")
        console.print(f"[dim]Provider: {provider.get_name()}[/dim]")
        console.print("[dim]Type 'exit' or 'quit' to end the session[/dim]\n")
        
        # Initialize conversation history
        messages = []
        turn_count = 0
        
        while True:
            # Get user input
            try:
                user_input = console.input("[bold green]You:[/bold green] ")
            except (KeyboardInterrupt, EOFError):
                console.print("\n\n[yellow]Chat session ended[/yellow]")
                break
            
            # Check for exit commands
            if user_input.strip().lower() in ['exit', 'quit', 'bye']:
                console.print("\n[yellow]Chat session ended[/yellow]")
                break
            
            # Skip empty input
            if not user_input.strip():
                continue
            
            # Add user message to history
            messages.append({
                "role": "user",
                "content": user_input.strip()
            })
            
            # Get response from provider
            try:
                console.print("[dim]Thinking...[/dim]")
                response = provider.chat(messages, model=actual_model)
                
                # Add assistant response to history
                messages.append({
                    "role": "assistant",
                    "content": response
                })
                
                # Display response
                console.print(f"\n[bold cyan]Assistant:[/bold cyan]\n")
                console.print(Panel(
                    Markdown(response),
                    border_style="cyan",
                    padding=(0, 1)
                ))
                console.print()
                
                turn_count += 1
                
            except Exception as e:
                console.print(f"[red]Error getting response: {e}[/red]\n")
                # Remove the last user message since we didn't get a response
                messages.pop()
        
        # Log session summary
        memory.append_log(
            "AI_INTERACTION",
            "CHAT_SESSION",
            f"Model: {actual_model} | Turns: {turn_count} | Messages: {len(messages)}"
        )
        
        console.print(f"\n[dim]Session summary: {turn_count} turns, {len(messages)} messages[/dim]\n")
        
    except ModelNotFoundError as e:
        console.print(f"[red]Model Error: {e}[/red]")
        console.print("\n[yellow]Run 'jasper models' to see available models[/yellow]")
        raise typer.Exit(1)
    
    except ProviderUnavailableError as e:
        console.print(f"[red]Provider Error: {e}[/red]")
        console.print("\n[yellow]Make sure the provider (e.g., Ollama) is running[/yellow]")
        raise typer.Exit(1)
    
    except ProviderError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)
    
    except Exception as e:
        console.print(f"[red]Unexpected error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def models():
    """
    List all available models from all providers.
    
    Shows which providers are accessible and what models they offer.
    Indicates the current default model.
    """
    try:
        console.print("\n[bold cyan]🤖 Available Models[/bold cyan]\n")
        
        # Get provider manager
        manager = get_manager()
        
        # Get default model
        default_model = manager._get_default_model()
        
        # Check available providers
        available_providers = manager.get_available_providers()
        
        if not available_providers:
            console.print("[red]No providers are currently available[/red]")
            console.print("\n[yellow]Possible causes:[/yellow]")
            console.print("  • Ollama is not running (run 'ollama serve')")
            console.print("  • No other providers configured")
            raise typer.Exit(1)
        
        # List models by provider
        for provider_name in manager._providers.keys():
            provider = manager._providers[provider_name]
            
            # Check if provider is available
            if not provider.is_available():
                console.print(f"[dim]• {provider.get_name()}:[/dim] [red]Not available[/red]")
                continue
            
            # Get models from this provider
            try:
                provider_models = provider.get_models()
                
                console.print(f"[bold cyan]• {provider.get_name()}:[/bold cyan] [green]Available[/green]")
                
                if provider_models:
                    models_table = Table(show_header=False, box=None, padding=(0, 2))
                    models_table.add_column("", style="white")
                    
                    for model_name in sorted(provider_models):
                        if model_name == default_model:
                            models_table.add_row(f"  → {model_name} [bold green](default)[/bold green]")
                        else:
                            models_table.add_row(f"    {model_name}")
                    
                    console.print(models_table)
                else:
                    console.print("[dim]  No models found[/dim]")
                
                console.print()
            
            except Exception as e:
                console.print(f"[red]  Error listing models: {e}[/red]\n")
        
        # Show usage hints
        console.print("[dim]Use --model <name> with 'ask' or 'chat' to select a specific model[/dim]")
        console.print(f"[dim]Current default: {default_model}[/dim]\n")
        
        # Log the action
        memory.append_log("INFO", "LIST_MODELS", f"User viewed available models")
        
    except typer.Exit:
        raise
    
    except Exception as e:
        console.print(f"[red]Error listing models: {e}[/red]")
        raise typer.Exit(1)


def main():
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
