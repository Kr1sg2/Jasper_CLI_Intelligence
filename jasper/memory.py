"""
Memory management for .ai/ folder.

Handles reading and writing all .ai/ files:
- STATUS.md
- MEMORY.json
- INDEX.json
- LOGS/activity.log

This is a critical component - all state management goes through here.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


# Constants
AI_DIR = ".ai"
STATUS_FILE = "STATUS.md"
MEMORY_FILE = "MEMORY.json"
INDEX_FILE = "INDEX.json"
LOG_FILE = "LOGS/activity.log"


def _get_ai_dir() -> Path:
    """
    Get the .ai directory path relative to current working directory.
    
    Returns:
        Path object pointing to .ai/ directory
        
    Raises:
        FileNotFoundError: If .ai/ directory doesn't exist
    """
    ai_path = Path.cwd() / AI_DIR
    if not ai_path.exists():
        raise FileNotFoundError(
            f".ai/ directory not found at {ai_path}. "
            "Run 'jasper init' to create it."
        )
    return ai_path


def _get_timestamp() -> str:
    """Get current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_status() -> str:
    """
    Read the current status from .ai/STATUS.md.
    
    Returns:
        Content of STATUS.md as string
        
    Raises:
        FileNotFoundError: If .ai/ or STATUS.md doesn't exist
    """
    ai_dir = _get_ai_dir()
    status_path = ai_dir / STATUS_FILE
    
    if not status_path.exists():
        raise FileNotFoundError(f"STATUS.md not found at {status_path}")
    
    return status_path.read_text(encoding="utf-8")


def write_status(content: str) -> None:
    """
    Write content to .ai/STATUS.md atomically.
    
    Uses atomic write (write to temp file, then rename) to prevent corruption.
    
    Args:
        content: New content for STATUS.md
        
    Raises:
        FileNotFoundError: If .ai/ directory doesn't exist
    """
    ai_dir = _get_ai_dir()
    status_path = ai_dir / STATUS_FILE
    temp_path = status_path.with_suffix(".tmp")
    
    # Write to temp file first
    temp_path.write_text(content, encoding="utf-8")
    
    # Atomic rename
    temp_path.replace(status_path)
    
    # Update index
    update_index()


def read_memory() -> Dict[str, Any]:
    """
    Read and parse .ai/MEMORY.json.
    
    Returns:
        Dictionary containing memory state
        
    Raises:
        FileNotFoundError: If .ai/ or MEMORY.json doesn't exist
        json.JSONDecodeError: If MEMORY.json is malformed
    """
    ai_dir = _get_ai_dir()
    memory_path = ai_dir / MEMORY_FILE
    
    if not memory_path.exists():
        raise FileNotFoundError(f"MEMORY.json not found at {memory_path}")
    
    content = memory_path.read_text(encoding="utf-8")
    return json.loads(content)


def update_memory(updates: Dict[str, Any]) -> None:
    """
    Update .ai/MEMORY.json with new values.
    
    Performs a shallow merge of updates into existing memory.
    Special handling for lists (appends rather than replaces).
    Always updates 'last_updated' timestamp.
    
    Args:
        updates: Dictionary of values to update
        
    Raises:
        FileNotFoundError: If .ai/ or MEMORY.json doesn't exist
        json.JSONDecodeError: If MEMORY.json is malformed
    """
    ai_dir = _get_ai_dir()
    memory_path = ai_dir / MEMORY_FILE
    temp_path = memory_path.with_suffix(".tmp")
    
    # Read current memory
    current = read_memory()
    
    # Merge updates
    for key, value in updates.items():
        if key in current and isinstance(current[key], list) and isinstance(value, list):
            # For lists, extend rather than replace
            current[key].extend(value)
        else:
            # For other types, replace
            current[key] = value
    
    # Always update timestamp
    current["last_updated"] = _get_timestamp()
    
    # Write atomically
    temp_path.write_text(
        json.dumps(current, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    temp_path.replace(memory_path)
    
    # Update index
    update_index()


def append_log(level: str, action: str, details: str) -> None:
    """
    Append a log entry to .ai/LOGS/activity.log.
    
    Format: TIMESTAMP | LEVEL | ACTION | DETAILS
    
    Args:
        level: Log level (INFO, ACTION, ERROR, WARNING)
        action: Action type (e.g., FILE_CREATE, PHASE_START)
        details: Human-readable description
        
    Raises:
        FileNotFoundError: If .ai/ directory doesn't exist
    """
    ai_dir = _get_ai_dir()
    log_path = ai_dir / LOG_FILE
    
    # Ensure LOGS directory exists
    log_path.parent.mkdir(exist_ok=True)
    
    timestamp = _get_timestamp()
    log_entry = f"{timestamp} | {level} | {action} | {details}\n"
    
    # Append to log (create if doesn't exist)
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(log_entry)
    
    # Update index
    update_index()


def update_index() -> None:
    """
    Update .ai/INDEX.json with current file timestamps.
    
    Scans all files in .ai/ directory and updates their timestamps
    in INDEX.json. Calculates a simple checksum based on file count.
    
    Raises:
        FileNotFoundError: If .ai/ directory doesn't exist
    """
    ai_dir = _get_ai_dir()
    index_path = ai_dir / INDEX_FILE
    
    # Build file list with timestamps
    files = {}
    for file_path in ai_dir.rglob("*"):
        if file_path.is_file() and file_path.name != INDEX_FILE:
            # Get relative path from .ai/ directory
            rel_path = file_path.relative_to(ai_dir)
            # Get modification time
            mtime = datetime.fromtimestamp(
                file_path.stat().st_mtime,
                tz=timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%SZ")
            files[str(rel_path)] = mtime
    
    # Create index data
    index_data = {
        "last_sync": _get_timestamp(),
        "files": files,
        "checksum": f"files:{len(files)}"
    }
    
    # Write atomically
    temp_path = index_path.with_suffix(".tmp")
    temp_path.write_text(
        json.dumps(index_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    temp_path.replace(index_path)


def read_index() -> Dict[str, Any]:
    """
    Read .ai/INDEX.json.
    
    Returns:
        Dictionary containing index data
        
    Raises:
        FileNotFoundError: If .ai/ or INDEX.json doesn't exist
        json.JSONDecodeError: If INDEX.json is malformed
    """
    ai_dir = _get_ai_dir()
    index_path = ai_dir / INDEX_FILE
    
    if not index_path.exists():
        raise FileNotFoundError(f"INDEX.json not found at {index_path}")
    
    content = index_path.read_text(encoding="utf-8")
    return json.loads(content)


def validate_ai_structure() -> Dict[str, bool]:
    """
    Validate that all required .ai/ files exist.
    
    Returns:
        Dictionary mapping file names to existence status
    """
    required_files = [
        "README.md",
        "STATUS.md",
        "GOALS.md",
        "ARCHITECTURE.md",
        "DECISIONS.md",
        "CONTEXT.md",
        "TASKS.md",
        "GOVERNANCE.md",
        "EVOLUTION.md",
        "UPGRADE_LOG.md",
        "SELF_CHECK.md",
        "MEMORY.json",
        "INDEX.json",
        "LOGS/activity.log"
    ]
    
    try:
        ai_dir = _get_ai_dir()
    except FileNotFoundError:
        return {f: False for f in required_files}
    
    return {f: (ai_dir / f).exists() for f in required_files}


# ============================================================================
# Phase 4.1: Memory Monitoring & Health
# ============================================================================

from enum import Enum


class MemoryHealth(Enum):
    """Memory system health status."""
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"


def get_memory_stats() -> Dict[str, Any]:
    """
    Get current memory system statistics.
    
    Returns:
        Dictionary containing:
        - memory_size_bytes: Size of MEMORY.json in bytes
        - memory_size_kb: Size in KB (formatted)
        - key_facts_count: Number of facts in memory
        - completed_tasks_count: Number of completed tasks
        - next_actions_count: Number of next actions
        - open_questions_count: Number of open questions
        - last_updated: Timestamp of last memory update
        - activity_log_size_bytes: Size of activity.log
        - activity_log_size_kb: Activity log size in KB
        - health_status: Current health status (enum)
        - recommendations: List of suggested actions
        
    Raises:
        FileNotFoundError: If .ai/ or MEMORY.json doesn't exist
    """
    ai_dir = _get_ai_dir()
    memory_path = ai_dir / MEMORY_FILE
    log_path = ai_dir / LOG_FILE
    
    # Get memory file size
    if not memory_path.exists():
        raise FileNotFoundError(f"MEMORY.json not found at {memory_path}")
    
    memory_size = memory_path.stat().st_size
    memory_size_kb = memory_size / 1024
    
    # Read memory content
    memory = read_memory()
    
    # Count items
    key_facts_count = len(memory.get("key_facts", []))
    completed_tasks_count = len(memory.get("completed_tasks", []))
    next_actions_count = len(memory.get("next_actions", []))
    open_questions_count = len(memory.get("open_questions", []))
    last_updated = memory.get("last_updated", "unknown")
    
    # Get activity log size
    log_size = 0
    log_size_kb = 0
    if log_path.exists():
        log_size = log_path.stat().st_size
        log_size_kb = log_size / 1024
    
    # Determine health and recommendations
    health_result = check_memory_health()
    health_status = health_result["status"]
    recommendations = health_result["recommendations"]
    
    return {
        "memory_size_bytes": memory_size,
        "memory_size_kb": round(memory_size_kb, 2),
        "key_facts_count": key_facts_count,
        "completed_tasks_count": completed_tasks_count,
        "next_actions_count": next_actions_count,
        "open_questions_count": open_questions_count,
        "last_updated": last_updated,
        "activity_log_size_bytes": log_size,
        "activity_log_size_kb": round(log_size_kb, 2),
        "health_status": health_status.value,
        "recommendations": recommendations
    }


def check_memory_health() -> Dict[str, Any]:
    """
    Check memory system health status.
    
    Thresholds:
        Memory size:
            - Healthy: < 50 KB
            - Warning: 50-75 KB
            - Critical: > 75 KB
            
        Key facts:
            - Healthy: < 50 facts
            - Warning: 50-100 facts
            - Critical: > 100 facts
            
        Completed tasks:
            - Healthy: < 30 tasks
            - Warning: 30-50 tasks
            - Critical: > 50 tasks
            
        Activity log:
            - Healthy: < 100 KB
            - Warning: 100-500 KB
            - Critical: > 500 KB
    
    Returns:
        Dictionary containing:
        - status: MemoryHealth enum
        - issues: List of detected issues
        - recommendations: List of suggested actions
        - thresholds: Current values vs thresholds
        
    Raises:
        FileNotFoundError: If .ai/ or required files don't exist
    """
    ai_dir = _get_ai_dir()
    memory_path = ai_dir / MEMORY_FILE
    log_path = ai_dir / LOG_FILE
    
    issues = []
    recommendations = []
    
    # Check memory size
    memory_size_kb = memory_path.stat().st_size / 1024 if memory_path.exists() else 0
    
    if memory_size_kb > 75:
        issues.append(f"Memory size critical: {memory_size_kb:.1f}KB (threshold: 75KB)")
        recommendations.append("Consider compressing facts or archiving old tasks")
    elif memory_size_kb > 50:
        issues.append(f"Memory size warning: {memory_size_kb:.1f}KB (threshold: 50KB)")
        recommendations.append("Monitor memory size, consider cleanup soon")
    
    # Read memory for counts
    try:
        memory = read_memory()
    except Exception as e:
        return {
            "status": MemoryHealth.CRITICAL,
            "issues": [f"Cannot read MEMORY.json: {e}"],
            "recommendations": ["Fix MEMORY.json corruption"],
            "thresholds": {}
        }
    
    # Check key facts count
    facts_count = len(memory.get("key_facts", []))
    if facts_count > 100:
        issues.append(f"Key facts critical: {facts_count} facts (threshold: 100)")
        recommendations.append("Compress or summarize facts")
    elif facts_count > 50:
        issues.append(f"Key facts warning: {facts_count} facts (threshold: 50)")
        recommendations.append("Consider fact compression when convenient")
    
    # Check completed tasks count
    tasks_count = len(memory.get("completed_tasks", []))
    if tasks_count > 50:
        issues.append(f"Completed tasks critical: {tasks_count} tasks (threshold: 50)")
        recommendations.append("Archive old completed tasks")
    elif tasks_count > 30:
        issues.append(f"Completed tasks warning: {tasks_count} tasks (threshold: 30)")
        recommendations.append("Consider archiving old tasks when convenient")
    
    # Check activity log size
    log_size_kb = log_path.stat().st_size / 1024 if log_path.exists() else 0
    if log_size_kb > 500:
        issues.append(f"Activity log critical: {log_size_kb:.1f}KB (threshold: 500KB)")
        recommendations.append("Compress activity log")
    elif log_size_kb > 100:
        issues.append(f"Activity log warning: {log_size_kb:.1f}KB (threshold: 100KB)")
        recommendations.append("Monitor log size, consider compression soon")
    
    # Determine overall health status
    critical_issues = [i for i in issues if "critical" in i.lower()]
    warning_issues = [i for i in issues if "warning" in i.lower()]
    
    if critical_issues:
        status = MemoryHealth.CRITICAL
    elif warning_issues:
        status = MemoryHealth.WARNING
    else:
        status = MemoryHealth.HEALTHY
        recommendations.append("Memory system is healthy")
    
    # Build threshold summary
    thresholds = {
        "memory_size": {
            "current_kb": round(memory_size_kb, 2),
            "healthy": "< 50 KB",
            "warning": "50-75 KB",
            "critical": "> 75 KB"
        },
        "key_facts": {
            "current": facts_count,
            "healthy": "< 50",
            "warning": "50-100",
            "critical": "> 100"
        },
        "completed_tasks": {
            "current": tasks_count,
            "healthy": "< 30",
            "warning": "30-50",
            "critical": "> 50"
        },
        "activity_log": {
            "current_kb": round(log_size_kb, 2),
            "healthy": "< 100 KB",
            "warning": "100-500 KB",
            "critical": "> 500 KB"
        }
    }
    
    return {
        "status": status,
        "issues": issues,
        "recommendations": recommendations,
        "thresholds": thresholds
    }


# ============================================================================
# Phase 4.2: Task Archival
# ============================================================================

def archive_completed_tasks(
    keep_recent: int = 20,
    create_backup: bool = True
) -> Dict[str, Any]:
    """
    Archive old completed tasks to separate file.
    
    Moves older completed tasks from MEMORY.json to archived_tasks.json,
    keeping only the most recent N tasks in active memory.
    
    Args:
        keep_recent: Number of recent completed tasks to keep in MEMORY.json (default: 20)
        create_backup: Create backup of MEMORY.json before archiving (default: True)
        
    Returns:
        Dictionary containing:
        - archived_count: Number of tasks archived
        - kept_count: Number of tasks kept in memory
        - archive_file: Path to archive file
        - backup_file: Path to backup (if created)
        
    Safety:
        - Backs up MEMORY.json before modification
        - Creates archive file if it doesn't exist
        - Preserves all task history (no deletion)
        - Uses atomic writes
        - Logs all actions
        
    Notes:
        - Archives are stored in .ai/LOGS/archived_tasks.json
        - Archives are append-only (preserves all history)
        - Keeps most recent tasks based on order in list
    """
    ai_dir = _get_ai_dir()
    memory_path = ai_dir / MEMORY_FILE
    archive_path = ai_dir / "LOGS" / "archived_tasks.json"
    
    # Read current memory
    memory = read_memory()
    completed_tasks = memory.get("completed_tasks", [])
    
    # Check if archival is needed
    if len(completed_tasks) <= keep_recent:
        return {
            "archived_count": 0,
            "kept_count": len(completed_tasks),
            "archive_file": None,
            "backup_file": None,
            "message": f"No archival needed ({len(completed_tasks)} <= {keep_recent})"
        }
    
    # Create backup if requested
    backup_file = None
    if create_backup:
        import shutil
        timestamp = _get_timestamp()
        backup_file = ai_dir / f"MEMORY.json.backup.{timestamp}"
        shutil.copy2(memory_path, backup_file)
    
    # Split tasks: keep recent, archive old
    tasks_to_keep = completed_tasks[-keep_recent:]  # Most recent N
    tasks_to_archive = completed_tasks[:-keep_recent]  # Older tasks
    
    # Load existing archive (if any)
    if archive_path.exists():
        with open(archive_path, 'r', encoding='utf-8') as f:
            archive_data = json.load(f)
    else:
        archive_data = {
            "schema_version": "1.0",
            "project_name": memory.get("project_name", "Unknown"),
            "archived_tasks": [],
            "archive_history": []
        }
    
    # Add tasks to archive with timestamp
    timestamp = _get_timestamp()
    for task in tasks_to_archive:
        archive_data["archived_tasks"].append({
            "task": task,
            "archived_at": timestamp
        })
    
    # Record archival event
    archive_data["archive_history"].append({
        "timestamp": timestamp,
        "tasks_archived": len(tasks_to_archive),
        "kept_recent": keep_recent
    })
    
    # Write archive file atomically
    archive_temp = archive_path.parent / f".{archive_path.name}.tmp"
    with open(archive_temp, 'w', encoding='utf-8') as f:
        json.dump(archive_data, f, indent=2, ensure_ascii=False)
    archive_temp.replace(archive_path)
    
    # Update memory with reduced task list
    memory["completed_tasks"] = tasks_to_keep
    memory["archived_task_count"] = len(archive_data["archived_tasks"])
    memory["last_updated"] = _get_timestamp()
    
    # Write updated memory directly (don't use update_memory which extends lists)
    memory_temp = memory_path.parent / f".{memory_path.name}.tmp"
    with open(memory_temp, 'w', encoding='utf-8') as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)
    memory_temp.replace(memory_path)
    
    # Update index
    update_index()
    
    # Log the archival
    append_log(
        "ACTION",
        "TASK_ARCHIVE",
        f"Archived {len(tasks_to_archive)} completed tasks (kept {len(tasks_to_keep)} recent)"
    )
    
    return {
        "archived_count": len(tasks_to_archive),
        "kept_count": len(tasks_to_keep),
        "archive_file": str(archive_path),
        "backup_file": str(backup_file) if backup_file else None,
        "message": f"Archived {len(tasks_to_archive)} tasks, kept {len(tasks_to_keep)} recent"
    }


def get_archived_tasks() -> Dict[str, Any]:
    """
    Retrieve all archived tasks.
    
    Returns:
        Dictionary containing:
        - total_archived: Total number of archived tasks
        - archived_tasks: List of archived tasks with timestamps
        - archive_history: History of archival operations
        - archive_exists: Whether archive file exists
        
    Raises:
        FileNotFoundError: If archive file doesn't exist
    """
    ai_dir = _get_ai_dir()
    archive_path = ai_dir / "LOGS" / "archived_tasks.json"
    
    if not archive_path.exists():
        return {
            "total_archived": 0,
            "archived_tasks": [],
            "archive_history": [],
            "archive_exists": False,
            "message": "No archive file found"
        }
    
    with open(archive_path, 'r', encoding='utf-8') as f:
        archive_data = json.load(f)
    
    return {
        "total_archived": len(archive_data.get("archived_tasks", [])),
        "archived_tasks": archive_data.get("archived_tasks", []),
        "archive_history": archive_data.get("archive_history", []),
        "archive_exists": True
    }


def restore_archived_tasks(
    task_count: int = 10,
    create_backup: bool = True
) -> Dict[str, Any]:
    """
    Restore recently archived tasks back to active memory.
    
    Moves the N most recently archived tasks from archive back to
    completed_tasks in MEMORY.json.
    
    Args:
        task_count: Number of tasks to restore (default: 10)
        create_backup: Create backup before restoration (default: True)
        
    Returns:
        Dictionary containing:
        - restored_count: Number of tasks restored
        - remaining_archived: Tasks still in archive
        - backup_file: Path to backup (if created)
        
    Safety:
        - Backs up MEMORY.json before modification
        - Preserves archive file (doesn't delete)
        - Uses atomic writes
        - Logs restoration
        
    Notes:
        - Restores most recently archived tasks first
        - Does not remove from archive (preserves history)
        - Useful for undoing accidental archival
    """
    ai_dir = _get_ai_dir()
    memory_path = ai_dir / MEMORY_FILE
    archive_path = ai_dir / "LOGS" / "archived_tasks.json"
    
    if not archive_path.exists():
        return {
            "restored_count": 0,
            "remaining_archived": 0,
            "backup_file": None,
            "message": "No archive file found"
        }
    
    # Read archive
    with open(archive_path, 'r', encoding='utf-8') as f:
        archive_data = json.load(f)
    
    archived_tasks = archive_data.get("archived_tasks", [])
    
    if not archived_tasks:
        return {
            "restored_count": 0,
            "remaining_archived": 0,
            "backup_file": None,
            "message": "Archive is empty"
        }
    
    # Create backup if requested
    backup_file = None
    if create_backup:
        import shutil
        timestamp = _get_timestamp()
        backup_file = ai_dir / f"MEMORY.json.backup.{timestamp}"
        shutil.copy2(memory_path, backup_file)
    
    # Get tasks to restore (most recent N from archive)
    tasks_to_restore = archived_tasks[-task_count:] if len(archived_tasks) >= task_count else archived_tasks
    
    # Read current memory
    memory = read_memory()
    current_tasks = memory.get("completed_tasks", [])
    
    # Add restored tasks back to completed_tasks
    restored_task_strings = [t["task"] if isinstance(t, dict) else t for t in tasks_to_restore]
    memory["completed_tasks"] = current_tasks + restored_task_strings
    memory["archived_task_count"] = len(archived_tasks)
    memory["last_updated"] = _get_timestamp()
    
    # Write updated memory directly (don't use update_memory which extends lists)
    memory_temp = memory_path.parent / f".{memory_path.name}.tmp"
    with open(memory_temp, 'w', encoding='utf-8') as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)
    memory_temp.replace(memory_path)
    
    # Update index
    update_index()
    
    # Log the restoration
    append_log(
        "ACTION",
        "TASK_RESTORE",
        f"Restored {len(restored_task_strings)} tasks from archive"
    )
    
    return {
        "restored_count": len(restored_task_strings),
        "remaining_archived": len(archived_tasks),
        "backup_file": str(backup_file) if backup_file else None,
        "message": f"Restored {len(restored_task_strings)} tasks from archive"
    }

