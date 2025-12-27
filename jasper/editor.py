"""
Safe file editing engine for Jasper CLI Coder.

Provides diff-based file editing with safety guarantees:
- Atomic writes (no partial writes)
- Automatic backups before changes
- Diff generation and validation
- No direct overwrites

Phase 3.1: Core functions (complete)
Phase 3.2: Display and approval UI (in progress)
"""

import difflib
import hashlib
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional, Tuple

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.syntax import Syntax
from rich.table import Table

from jasper import memory
from jasper import permissions


class ApprovalResult(Enum):
    """Result of user approval prompt."""
    APPROVE = "approve"
    REJECT = "reject"
    DRY_RUN = "dry_run"
    QUIT = "quit"


def generate_diff(original_path: Path, new_content: str) -> str:
    """
    Generate unified diff between existing file and new content.
    
    Args:
        original_path: Path to existing file
        new_content: Proposed new content as string
        
    Returns:
        Unified diff string (empty if no changes)
        
    Raises:
        FileNotFoundError: If file doesn't exist (use empty string as original)
        PermissionError: If file not readable or outside project root
        
    Notes:
        - If file doesn't exist, treats as new file (all additions)
        - Returns empty string if no changes detected
        - Uses unified diff format (standard patch format)
    """
    # Validate path permissions
    permissions.validate_read(original_path)
    
    # Handle non-existent file (creation case)
    if not original_path.exists():
        # Treat as new file - all lines are additions
        original_lines = []
        file_label = str(original_path) + " (new file)"
    else:
        # Read existing file
        try:
            original_content = original_path.read_text(encoding="utf-8")
            original_lines = original_content.splitlines(keepends=True)
            file_label = str(original_path)
        except UnicodeDecodeError:
            raise ValueError(f"Cannot diff binary or non-UTF-8 file: {original_path}")
        except PermissionError:
            raise PermissionError(f"Cannot read file (permission denied): {original_path}")
    
    # Split new content into lines
    new_lines = new_content.splitlines(keepends=True)
    
    # Generate unified diff
    diff_lines = difflib.unified_diff(
        original_lines,
        new_lines,
        fromfile=file_label,
        tofile=str(original_path),
        lineterm=""
    )
    
    diff_text = "\n".join(diff_lines)
    return diff_text


def create_backup(file_path: Path) -> Path:
    """
    Create timestamped backup of file before editing.
    
    Args:
        file_path: Path to file to backup
        
    Returns:
        Path to created backup file
        
    Raises:
        FileNotFoundError: If file doesn't exist
        PermissionError: If cannot write backup or path outside project
        OSError: If disk full or other I/O error
        
    Backup format: {filename}.backup.{ISO8601_timestamp}
    Example: config.py.backup.2025-12-27T09-30-00Z
    
    Notes:
        - Timestamp uses UTC
        - Colons replaced with hyphens (filesystem safe)
        - Backup stored in same directory as original
    """
    # Validate path permissions (read original, write backup)
    permissions.validate_read(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"Cannot backup non-existent file: {file_path}")
    
    if not file_path.is_file():
        raise ValueError(f"Can only backup regular files, not directories: {file_path}")
    
    # Generate timestamp for backup filename
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
    backup_path = file_path.parent / f"{file_path.name}.backup.{timestamp}"
    
    # Validate backup path can be written
    permissions.validate_write(backup_path)
    
    # Copy file to backup location
    try:
        content = file_path.read_bytes()
        backup_path.write_bytes(content)
    except PermissionError:
        raise PermissionError(f"Cannot create backup (permission denied): {backup_path}")
    except OSError as e:
        raise OSError(f"Failed to create backup: {e}")
    
    return backup_path


def apply_edit(
    file_path: Path,
    new_content: str,
    create_backup_before: bool = True,
    verify_after: bool = True
) -> Tuple[bool, Optional[Path], Optional[str]]:
    """
    Apply changes to file with atomic write and safety measures.
    
    Args:
        file_path: Path to file to edit
        new_content: New content to write
        create_backup_before: Create backup before editing (default: True)
        verify_after: Verify write succeeded (default: True)
        
    Returns:
        Tuple of (success: bool, backup_path: Optional[Path], error_msg: Optional[str])
        - (True, backup_path, None) on success
        - (False, None, error_message) on failure
        
    Safety measures:
        1. Validate path permissions
        2. Create backup first (if requested)
        3. Write to temporary file
        4. Verify temp file contents
        5. Atomic rename (replace original)
        6. Verify final file (if requested)
        7. Log to activity.log
        8. Update memory index
        
    Notes:
        - Uses atomic rename to prevent partial writes
        - Temp file created in same directory (for atomic rename)
        - Original file only replaced after temp verified
        - On any error, original file remains unchanged
    """
    # Validate path permissions
    try:
        permissions.validate_write(file_path)
    except permissions.PermissionError as e:
        return (False, None, str(e))
    
    backup_path = None
    temp_path = None
    
    try:
        # Step 1: Create backup if requested and file exists
        if create_backup_before and file_path.exists():
            try:
                backup_path = create_backup(file_path)
            except Exception as e:
                return (False, None, f"Backup failed: {e}")
        
        # Step 2: Write to temporary file first (atomic write safety)
        temp_path = file_path.parent / f".{file_path.name}.tmp"
        
        try:
            temp_path.write_text(new_content, encoding="utf-8")
        except OSError as e:
            return (False, backup_path, f"Write to temp file failed: {e}")
        
        # Step 3: Verify temp file contents
        if verify_after:
            try:
                temp_content = temp_path.read_text(encoding="utf-8")
                if temp_content != new_content:
                    temp_path.unlink()  # Clean up bad temp file
                    return (False, backup_path, "Temp file verification failed (content mismatch)")
            except Exception as e:
                temp_path.unlink(missing_ok=True)
                return (False, backup_path, f"Temp file verification failed: {e}")
        
        # Step 4: Atomic rename (this is the critical operation)
        try:
            temp_path.replace(file_path)
        except OSError as e:
            temp_path.unlink(missing_ok=True)
            return (False, backup_path, f"Atomic rename failed: {e}")
        
        # Step 5: Verify final file (if requested)
        if verify_after:
            try:
                final_content = file_path.read_text(encoding="utf-8")
                if final_content != new_content:
                    # This should never happen after successful atomic rename
                    return (False, backup_path, "Final file verification failed (content mismatch)")
            except Exception as e:
                return (False, backup_path, f"Final file verification failed: {e}")
        
        # Step 6: Log to activity.log
        try:
            action = "FILE_CREATE" if not backup_path else "FILE_EDIT"
            memory.append_log("ACTION", action, f"Modified {file_path}")
        except Exception:
            # Don't fail the edit if logging fails
            pass
        
        # Step 7: Update memory index
        try:
            memory.update_index()
        except Exception:
            # Don't fail the edit if index update fails
            pass
        
        return (True, backup_path, None)
        
    except Exception as e:
        # Cleanup temp file if it exists
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)
        
        return (False, backup_path, f"Unexpected error: {e}")


def compute_file_hash(file_path: Path) -> str:
    """
    Compute MD5 hash of file contents.
    
    Args:
        file_path: Path to file
        
    Returns:
        Hex string of MD5 hash
        
    Raises:
        FileNotFoundError: If file doesn't exist
        
    Notes:
        - Used for detecting concurrent modifications
        - MD5 is fast and sufficient for this use case
        - Not for cryptographic purposes
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Cannot hash non-existent file: {file_path}")
    
    content = file_path.read_bytes()
    return hashlib.md5(content).hexdigest()


def detect_concurrent_modification(
    file_path: Path,
    original_hash: str
) -> bool:
    """
    Detect if file was modified since original hash computed.
    
    Args:
        file_path: Path to file to check
        original_hash: Hash computed earlier
        
    Returns:
        True if file was modified, False if unchanged
        
    Raises:
        FileNotFoundError: If file doesn't exist
        
    Usage:
        # Before generating diff
        original_hash = compute_file_hash(path)
        
        # ... user reviews diff ...
        
        # Before applying
        if detect_concurrent_modification(path, original_hash):
            warn("File was modified, regenerate diff")
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File disappeared: {file_path}")
    
    current_hash = compute_file_hash(file_path)
    return current_hash != original_hash


def list_backups(file_path: Path) -> list[Path]:
    """
    List all backup files for a given file.
    
    Args:
        file_path: Path to original file
        
    Returns:
        List of backup paths, sorted newest first
        
    Notes:
        - Searches for {filename}.backup.* pattern
        - Sorted by modification time (newest first)
        - Returns empty list if no backups found
    """
    if not file_path.parent.exists():
        return []
    
    # Find all backup files matching pattern
    pattern = f"{file_path.name}.backup.*"
    backup_files = list(file_path.parent.glob(pattern))
    
    # Sort by modification time (newest first)
    backup_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    
    return backup_files


def cleanup_old_backups(file_path: Path, keep_count: int = 10) -> int:
    """
    Remove old backup files, keeping most recent N.
    
    Args:
        file_path: Path to original file
        keep_count: Number of recent backups to keep (default: 10)
        
    Returns:
        Number of backups deleted
        
    Notes:
        - Keeps newest backups based on modification time
        - Safe to call even if no backups exist
        - Does not remove original file
    """
    backups = list_backups(file_path)
    
    if len(backups) <= keep_count:
        return 0  # Nothing to clean up
    
    # Delete old backups beyond keep_count
    to_delete = backups[keep_count:]
    deleted = 0
    
    for backup_path in to_delete:
        try:
            backup_path.unlink()
            deleted += 1
        except Exception:
            # Skip files we can't delete
            pass
    
    return deleted


def display_diff(
    diff_text: str,
    file_path: Path,
    show_stats: bool = True
) -> None:
    """
    Display diff with syntax highlighting using Rich.
    
    Args:
        diff_text: Unified diff string to display
        file_path: Path to file being modified (for context)
        show_stats: Show statistics summary (default: True)
        
    Notes:
        - Uses Rich Syntax for highlighting
        - Color codes: green (additions), red (deletions)
        - Shows line numbers when available
        - Displays in a panel with file path as title
    """
    console = Console()
    
    # Check if diff is empty
    if not diff_text or diff_text.strip() == "":
        console.print("\n[yellow]No changes detected[/yellow]\n")
        return
    
    # Parse diff to count changes
    lines_added = 0
    lines_removed = 0
    lines_modified = 0
    
    for line in diff_text.split('\n'):
        if line.startswith('+') and not line.startswith('+++'):
            lines_added += 1
        elif line.startswith('-') and not line.startswith('---'):
            lines_removed += 1
    
    # Heuristic: if both added and removed in similar amounts, count as modified
    if lines_added > 0 and lines_removed > 0:
        lines_modified = min(lines_added, lines_removed)
        lines_added -= lines_modified
        lines_removed -= lines_modified
    
    # Display header
    console.print(f"\n[bold cyan]Proposed changes to:[/bold cyan] [yellow]{file_path}[/yellow]\n")
    
    # Display diff with syntax highlighting
    syntax = Syntax(
        diff_text,
        "diff",
        theme="monokai",
        line_numbers=False,
        word_wrap=False
    )
    
    console.print(Panel(
        syntax,
        title="[bold]Unified Diff[/bold]",
        border_style="cyan",
        padding=(1, 2)
    ))
    
    # Display statistics
    if show_stats:
        stats_table = Table(show_header=False, box=None, padding=(0, 2))
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Count", style="green")
        
        if lines_added > 0:
            stats_table.add_row("Lines added", f"+{lines_added}")
        if lines_removed > 0:
            stats_table.add_row("Lines removed", f"-{lines_removed}")
        if lines_modified > 0:
            stats_table.add_row("Lines modified", f"~{lines_modified}")
        
        if lines_added > 0 or lines_removed > 0 or lines_modified > 0:
            console.print(stats_table)
            console.print()


def request_approval(
    diff_text: str,
    file_path: Path,
    show_diff: bool = True
) -> ApprovalResult:
    """
    Display diff and request user approval to apply changes.
    
    Args:
        diff_text: Unified diff to display
        file_path: Path to file being modified
        show_diff: Display diff before prompting (default: True)
        
    Returns:
        ApprovalResult enum indicating user's choice
        
    Behavior:
        - Displays diff if show_diff=True
        - Prompts for user decision
        - Validates input
        - Returns appropriate result
        
    User options:
        [Y] Yes - Approve and apply changes
        [N] No - Reject changes, do not apply
        [D] Dry-run - Show what would happen, but don't apply
        [Q] Quit - Exit without applying
    """
    console = Console()
    
    # Display diff if requested
    if show_diff:
        display_diff(diff_text, file_path, show_stats=True)
    
    # Check for no changes case
    if not diff_text or diff_text.strip() == "":
        console.print("[yellow]No changes to apply[/yellow]\n")
        return ApprovalResult.REJECT
    
    # Show prompt
    console.print("[bold]Apply these changes?[/bold]\n")
    
    # Create choices table
    choices_table = Table(show_header=False, box=None, padding=(0, 1))
    choices_table.add_column("Key", style="bold cyan")
    choices_table.add_column("Action", style="white")
    
    choices_table.add_row("[Y]", "Yes, apply changes")
    choices_table.add_row("[N]", "No, discard changes")
    choices_table.add_row("[D]", "Dry-run (preview only, no changes)")
    choices_table.add_row("[Q]", "Quit")
    
    console.print(choices_table)
    console.print()
    
    # Prompt for input
    while True:
        choice = Prompt.ask(
            "[bold cyan]Your choice[/bold cyan]",
            choices=["y", "n", "d", "q", "Y", "N", "D", "Q"],
            default="n",
            show_choices=False
        ).lower()
        
        if choice == "y":
            console.print("[green]✓ Changes approved[/green]\n")
            return ApprovalResult.APPROVE
        elif choice == "n":
            console.print("[yellow]✗ Changes rejected[/yellow]\n")
            return ApprovalResult.REJECT
        elif choice == "d":
            console.print("[blue]ℹ Dry-run mode (no changes will be applied)[/blue]\n")
            return ApprovalResult.DRY_RUN
        elif choice == "q":
            console.print("[yellow]Quit requested[/yellow]\n")
            return ApprovalResult.QUIT
        else:
            # This shouldn't happen due to Prompt.ask validation
            console.print("[red]Invalid choice. Please enter Y, N, D, or Q.[/red]")


def apply_edit_with_approval(
    file_path: Path,
    new_content: str,
    auto_approve: bool = False,
    dry_run: bool = False
) -> Tuple[bool, Optional[Path], Optional[str]]:
    """
    Apply edit with optional user approval prompt.
    
    Convenience function that combines diff generation, approval,
    and edit application into one workflow.
    
    Args:
        file_path: Path to file to edit
        new_content: New content to write
        auto_approve: Skip approval prompt (default: False)
        dry_run: Show what would happen without applying (default: False)
        
    Returns:
        Tuple of (success: bool, backup_path: Optional[Path], error_msg: Optional[str])
        
    Workflow:
        1. Generate diff
        2. Request approval (unless auto_approve=True)
        3. Apply edit if approved
        4. Return result
        
    Notes:
        - If dry_run=True, shows diff but doesn't apply
        - If auto_approve=True, skips approval prompt
        - Logs all actions to activity.log
    """
    console = Console()
    
    try:
        # Step 1: Generate diff
        diff_text = generate_diff(file_path, new_content)
        
        # Check for no changes
        if not diff_text or diff_text.strip() == "":
            console.print("[yellow]No changes detected - file already has desired content[/yellow]\n")
            return (True, None, None)
        
        # Step 2: Handle dry-run mode
        if dry_run:
            display_diff(diff_text, file_path, show_stats=True)
            console.print("[blue]Dry-run mode: No changes were applied[/blue]\n")
            memory.append_log("INFO", "DRY_RUN", f"Dry-run edit preview for {file_path}")
            return (True, None, "Dry-run mode (no changes applied)")
        
        # Step 3: Request approval (unless auto-approved)
        if not auto_approve:
            approval = request_approval(diff_text, file_path, show_diff=True)
            
            if approval == ApprovalResult.REJECT:
                memory.append_log("INFO", "EDIT_REJECTED", f"User rejected edit to {file_path}")
                return (False, None, "User rejected changes")
            elif approval == ApprovalResult.QUIT:
                memory.append_log("INFO", "EDIT_QUIT", f"User quit during edit to {file_path}")
                return (False, None, "User quit")
            elif approval == ApprovalResult.DRY_RUN:
                # User changed mind to dry-run
                console.print("[blue]Dry-run mode: No changes were applied[/blue]\n")
                memory.append_log("INFO", "DRY_RUN", f"User chose dry-run for {file_path}")
                return (True, None, "Dry-run mode (no changes applied)")
            # Otherwise approval == APPROVE, continue
        
        # Step 4: Apply edit
        console.print("[cyan]Applying changes...[/cyan]")
        success, backup_path, error = apply_edit(file_path, new_content)
        
        if success:
            console.print(f"[green]✓ Changes applied successfully[/green]")
            if backup_path:
                console.print(f"[dim]Backup created: {backup_path.name}[/dim]\n")
        else:
            console.print(f"[red]✗ Failed to apply changes: {error}[/red]\n")
        
        return (success, backup_path, error)
        
    except Exception as e:
        error_msg = f"Unexpected error: {e}"
        console.print(f"[red]{error_msg}[/red]\n")
        memory.append_log("ERROR", "EDIT_FAILED", f"Edit failed for {file_path}: {e}")
        return (False, None, error_msg)


def rollback_file(
    file_path: Path,
    backup_path: Optional[Path] = None,
    confirm: bool = True
) -> Tuple[bool, Optional[str]]:
    """
    Restore file from backup.
    
    Args:
        file_path: Path to file to restore
        backup_path: Specific backup to use, or None for most recent
        confirm: Request user confirmation before restoring (default: True)
        
    Returns:
        Tuple of (success: bool, error_msg: Optional[str])
        - (True, None) on success
        - (False, error_message) on failure
        
    Behavior:
        1. Validate path permissions
        2. Find backup (specific or most recent)
        3. Request confirmation if confirm=True
        4. Create backup of current file (before rollback)
        5. Restore from backup atomically
        6. Log action
        
    Safety measures:
        - Validates path permissions before rollback
        - Backs up current file before rollback (preserves current state)
        - Uses atomic write for rollback
        - Confirms with user by default
        - Logs all actions
        
    Notes:
        - If backup_path=None, uses most recent backup
        - If confirm=True, shows diff and asks user
        - Current file backed up as {file}.backup.{timestamp}
        - Original backup preserved after rollback
    """
    # Validate path permissions
    try:
        permissions.validate_write(file_path)
        if backup_path:
            permissions.validate_read(backup_path)
    except permissions.PermissionError as e:
        return (False, str(e))
    
    console = Console()
    
    try:
        # Step 1: Find backup to restore from
        if backup_path is None:
            # Use most recent backup
            backups = list_backups(file_path)
            if not backups:
                error_msg = f"No backups found for {file_path}"
                console.print(f"[red]✗ {error_msg}[/red]\n")
                return (False, error_msg)
            backup_path = backups[0]  # Most recent
            console.print(f"[cyan]Found {len(backups)} backup(s), using most recent:[/cyan]")
            console.print(f"  {backup_path.name}\n")
        else:
            # Verify specified backup exists
            if not backup_path.exists():
                error_msg = f"Specified backup does not exist: {backup_path}"
                console.print(f"[red]✗ {error_msg}[/red]\n")
                return (False, error_msg)
            console.print(f"[cyan]Using specified backup:[/cyan] {backup_path.name}\n")
        
        # Step 2: Read backup content
        try:
            backup_content = backup_path.read_text(encoding="utf-8")
        except Exception as e:
            error_msg = f"Cannot read backup file: {e}"
            console.print(f"[red]✗ {error_msg}[/red]\n")
            return (False, error_msg)
        
        # Step 3: Show diff if confirmation requested
        if confirm:
            # Generate diff showing what will change
            if file_path.exists():
                diff = generate_diff(file_path, backup_content)
                
                if not diff or diff.strip() == "":
                    console.print("[yellow]File already matches backup content[/yellow]\n")
                    return (True, None)
                
                # Display diff
                console.print("[bold yellow]⚠ Rollback Preview[/bold yellow]")
                console.print(f"[dim]Restoring from: {backup_path.name}[/dim]\n")
                display_diff(diff, file_path, show_stats=True)
                
                # Request confirmation
                console.print("[bold red]⚠ WARNING: This will overwrite the current file![/bold red]")
                console.print("[dim]Current file will be backed up before rollback.[/dim]\n")
                
                choice = Prompt.ask(
                    "[bold cyan]Proceed with rollback?[/bold cyan]",
                    choices=["y", "n", "Y", "N"],
                    default="n",
                    show_choices=True
                ).lower()
                
                if choice != "y":
                    console.print("[yellow]Rollback cancelled by user[/yellow]\n")
                    memory.append_log("INFO", "ROLLBACK_CANCELLED", f"User cancelled rollback for {file_path}")
                    return (False, "Rollback cancelled by user")
            else:
                # File doesn't exist, will be created
                console.print(f"[yellow]File does not exist, will be created from backup[/yellow]\n")
                
                if confirm:
                    choice = Prompt.ask(
                        "[bold cyan]Create file from backup?[/bold cyan]",
                        choices=["y", "n", "Y", "N"],
                        default="n",
                        show_choices=True
                    ).lower()
                    
                    if choice != "y":
                        console.print("[yellow]Restore cancelled by user[/yellow]\n")
                        return (False, "Restore cancelled by user")
        
        # Step 4: Backup current file (if exists) before rollback
        current_backup_path = None
        if file_path.exists():
            try:
                console.print("[cyan]Creating backup of current file...[/cyan]")
                current_backup_path = create_backup(file_path)
                console.print(f"[dim]Current file backed up to: {current_backup_path.name}[/dim]\n")
            except Exception as e:
                error_msg = f"Failed to backup current file: {e}"
                console.print(f"[red]✗ {error_msg}[/red]\n")
                return (False, error_msg)
        
        # Step 5: Restore from backup (atomic write)
        console.print("[cyan]Restoring from backup...[/cyan]")
        success, _, error = apply_edit(
            file_path,
            backup_content,
            create_backup_before=False,  # We already backed up above
            verify_after=True
        )
        
        if not success:
            console.print(f"[red]✗ Restore failed: {error}[/red]\n")
            return (False, error)
        
        # Step 6: Success
        console.print(f"[green]✓ File restored from backup successfully[/green]")
        if current_backup_path:
            console.print(f"[dim]Previous version backed up to: {current_backup_path.name}[/dim]\n")
        
        # Log the rollback
        memory.append_log(
            "ACTION",
            "ROLLBACK",
            f"Restored {file_path} from backup {backup_path.name}"
        )
        
        return (True, None)
        
    except Exception as e:
        error_msg = f"Unexpected error during rollback: {e}"
        console.print(f"[red]✗ {error_msg}[/red]\n")
        memory.append_log("ERROR", "ROLLBACK_FAILED", f"Rollback failed for {file_path}: {e}")
        return (False, error_msg)


def show_backup_info(file_path: Path) -> None:
    """
    Display information about available backups for a file.
    
    Args:
        file_path: Path to file to check backups for
        
    Shows:
        - Number of backups available
        - List of backups with timestamps
        - Most recent backup highlighted
        - File sizes
        
    Notes:
        - Useful for user to see available backups before rollback
        - Non-interactive, just displays information
    """
    console = Console()
    
    backups = list_backups(file_path)
    
    if not backups:
        console.print(f"\n[yellow]No backups found for:[/yellow] {file_path}\n")
        return
    
    console.print(f"\n[bold cyan]Backups for:[/bold cyan] [yellow]{file_path}[/yellow]")
    console.print(f"[dim]Found {len(backups)} backup(s)[/dim]\n")
    
    # Create table
    table = Table(show_header=True, box=None)
    table.add_column("#", style="cyan", width=3)
    table.add_column("Backup File", style="white")
    table.add_column("Size", style="green", justify="right")
    table.add_column("Age", style="dim")
    
    from datetime import datetime
    now = datetime.now()
    
    for idx, backup in enumerate(backups, 1):
        size = backup.stat().st_size
        mtime = datetime.fromtimestamp(backup.stat().st_mtime)
        age_seconds = (now - mtime).total_seconds()
        
        # Format age
        if age_seconds < 60:
            age = f"{int(age_seconds)}s ago"
        elif age_seconds < 3600:
            age = f"{int(age_seconds / 60)}m ago"
        elif age_seconds < 86400:
            age = f"{int(age_seconds / 3600)}h ago"
        else:
            age = f"{int(age_seconds / 86400)}d ago"
        
        # Format size
        if size < 1024:
            size_str = f"{size}B"
        elif size < 1024 * 1024:
            size_str = f"{size / 1024:.1f}KB"
        else:
            size_str = f"{size / (1024 * 1024):.1f}MB"
        
        # Highlight most recent
        marker = "→" if idx == 1 else " "
        table.add_row(
            f"{marker}{idx}",
            backup.name,
            size_str,
            age
        )
    
    console.print(table)
    console.print()
    
    if len(backups) > 0:
        console.print(f"[dim]Most recent backup marked with →[/dim]")
        console.print(f"[dim]Use rollback_file() to restore from most recent backup[/dim]\n")
