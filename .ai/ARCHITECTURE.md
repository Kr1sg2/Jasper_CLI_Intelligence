# System Architecture

**This file is part of the AI project memory system.**
**Always review before making changes. Keep it updated.**

---

## High-Level Design

```
┌──────────────┐
│   User CLI   │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│  jasper/cli.py       │  ← Typer-based CLI commands
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  jasper/memory.py    │  ← Read/Write .ai/ files (MANDATORY)
└──────┬───────────────┘
       │
       ├─→ Read: STATUS.md, MEMORY.json
       ├─→ Write: STATUS.md, MEMORY.json, INDEX.json
       └─→ Append: LOGS/activity.log
       │
       ▼
┌──────────────────────┐
│  jasper/models.py    │  ← LLM provider abstraction
└──────┬───────────────┘
       │
       ├─→ OpenAI API (v1)
       └─→ Local models (future)
       │
       ▼
┌──────────────────────┐
│  jasper/editor.py    │  ← Safe file editing with diffs
└──────────────────────┘
```

---

## Component Breakdown

### 1. CLI Layer (`jasper/cli.py`)
- Entry point for all user interactions
- Built with Typer framework
- Every command must:
  1. Read `.ai/STATUS.md` first
  2. Perform action
  3. Update `.ai/` memory files
  4. Append to `activity.log`

### 2. Memory Layer (`jasper/memory.py`)
- **Critical component**: All state management
- Responsible for:
  - Reading/writing `.ai/STATUS.md`
  - Reading/writing `.ai/MEMORY.json`
  - Updating `.ai/INDEX.json`
  - Appending to `.ai/LOGS/activity.log`
- Thread-safe (file locking if needed)
- Validates file integrity on read

### 3. Model Layer (`jasper/models.py`)
- Abstract base class for LLM providers
- Initial implementation: OpenAI API
- Interface methods:
  - `plan(request: str) -> Plan`
  - `generate_diff(file: str, instruction: str) -> Diff`
  - `summarize(text: str) -> str`
- Future: Add Ollama, Anthropic, etc.

### 4. Editor Layer (`jasper/editor.py`)
- Safe file manipulation
- Always generates diffs first
- Requires approval before applying
- Creates `.backup` files automatically
- Rollback capability

### 5. Utils Layer (`jasper/utils.py`)
- Shared helpers
- Timestamp formatting
- File checksum generation
- Logging utilities

---

## Data Flow

### Typical Command Execution:

```
1. User runs: jasper plan "Add logging"
2. CLI calls: memory.read_status()
3. CLI calls: memory.read_memory()
4. CLI calls: model.plan(request)
5. CLI displays plan to user
6. User approves
7. CLI calls: memory.update_status()
8. CLI calls: memory.append_log()
9. CLI shows success message
```

### Memory Update Flow:

```
1. Read current MEMORY.json
2. Add new fact or update state
3. Write atomically (temp file + rename)
4. Update INDEX.json with new timestamp
5. Append to activity.log
```

---

## File System Layout

```
jasper_cli_coder/
├── .ai/                    # Project memory (MANDATORY)
│   ├── README.md
│   ├── STATUS.md
│   ├── GOALS.md
│   ├── ARCHITECTURE.md
│   ├── DECISIONS.md
│   ├── CONTEXT.md
│   ├── TASKS.md
│   ├── MEMORY.json
│   ├── INDEX.json
│   └── LOGS/
│       └── activity.log
├── jasper/                 # Main package
│   ├── __init__.py
│   ├── cli.py
│   ├── memory.py
│   ├── editor.py
│   ├── models.py
│   └── utils.py
├── tests/                  # pytest tests
│   ├── __init__.py
│   ├── test_memory.py
│   ├── test_cli.py
│   └── test_editor.py
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── README.md
└── .gitignore
```

---

## Design Principles

1. **Memory First**: Always read `.ai/` before acting, update after
2. **Explicit Over Implicit**: Ask before destructive actions
3. **Small Steps**: One logical change at a time
4. **Reversible**: Every change can be undone
5. **Portable**: No external dependencies for core functionality
6. **Simple**: Favor clarity over cleverness

---

## Technology Stack

- **Language**: Python 3.11+
- **Package Manager**: Poetry
- **CLI Framework**: Typer
- **Testing**: pytest + pytest-cov
- **Linting**: ruff
- **LLM Client**: OpenAI SDK (initial)
- **Diff Library**: difflib (stdlib)
- **State Format**: JSON + Markdown

---

**Last updated**: 2025-12-27T09:09:25Z
