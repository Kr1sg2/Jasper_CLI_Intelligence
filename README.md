# Jasper CLI Coder

A terminal-based AI coding assistant with persistent memory, safe file editing, and multi-model support.

## Features

- **Persistent Memory**: Maintains long-term project understanding via `.ai/` folder
- **Safe Editing**: Diff-based file changes with approval gates
- **Multi-Model Support**: Designed to work with OpenAI, local LLMs, and more
- **Portable**: Runs in Docker, easy to move between machines
- **Session Continuity**: Resume context across sessions seamlessly

## Status

**Current Phase**: Phase 6 - Dockerization (In Progress)

This project is under active development.

## Quick Start (Docker - Recommended)

The easiest way to run Jasper is using Docker. This ensures all dependencies are installed and your `.ai/` memory folder persists on your host machine.

### Prerequisites

- Docker Engine (20.10+)
- Docker Compose V2 (2.0+)

### Build the Image

```bash
docker compose build
```

### Run Jasper Commands

Run any Jasper command using the following pattern:

```bash
docker compose run --rm jasper jasper <command>
```

**Common commands**:

```bash
# Check project status
docker compose run --rm jasper jasper status

# Show help
docker compose run --rm jasper jasper --help

# Initialize project memory (if starting fresh)
docker compose run --rm jasper jasper init

# Validate .ai/ structure
docker compose run --rm jasper jasper doctor
```

### Interactive Shell (Development)

For development or debugging, access an interactive shell:

```bash
docker compose --profile dev run --rm jasper-shell
```

Inside the shell, you can run commands directly:

```bash
jasper status
jasper --help
python -m jasper.memory  # Access modules directly
```

### Important Notes

- **Workspace is mounted**: The current directory is mounted to `/workspace` in the container
- **Memory persists**: Your `.ai/` folder remains on your host machine
- **Permissions preserved**: Files created in the container have your user's UID/GID (1000:1000 by default)
- **Non-root user**: The container runs as user `jasper` (UID 1000) for security

### Troubleshooting Docker

**If your user ID is not 1000**:

Check your user ID with:
```bash
id -u
```

If it's different from 1000, override in docker-compose.yml or pass it directly:
```bash
docker compose run --rm -u "$(id -u):$(id -g)" jasper jasper status
```

**If commands hang**:

Some interactive commands may need explicit terminal allocation:
```bash
docker compose run --rm -it jasper jasper <command>
```

## Installation (Local - Optional)

If you prefer to run Jasper directly on your host machine without Docker:

### Prerequisites

- Python 3.11+
- Poetry (1.7+)

### Setup

```bash
# Install dependencies
poetry install

# Run Jasper
poetry run jasper --help
```

### Usage (Local)

```bash
poetry run jasper status    # Show current status
poetry run jasper init       # Initialize project memory
poetry run jasper doctor     # Validate .ai/ structure
```

## Architecture

See `.ai/ARCHITECTURE.md` for system design details.

## Development

### With Docker (Recommended)

```bash
# Build the image
docker compose build

# Run tests
docker compose run --rm jasper pytest

# Access interactive shell
docker compose --profile dev run --rm jasper-shell

# Inside the shell, run commands:
jasper status
pytest
python -m jasper.memory
```

### Local Development

**Requirements**:
- Python 3.11+
- Poetry (1.7+)

**Setup**:
```bash
poetry install
poetry run jasper --help
```

**Testing**:
```bash
poetry run pytest
```

**Linting**:
```bash
poetry run ruff check jasper/
```

## Memory System

This project uses a persistent `.ai/` folder for maintaining state across sessions.

See `.ai/README.md` for details.

## License

(To be determined)

## Contributing

This is currently a solo project. Contribution guidelines will be added later.

## Project Structure

```
jasper-cli-coder/
├── .ai/                    # Persistent memory folder (never delete)
│   ├── *.md               # Documentation and governance
│   ├── *.json             # Structured memory data
│   └── LOGS/              # Activity logs and archives
├── jasper/                # Main package
│   ├── memory.py          # Memory management
│   ├── editor.py          # Safe file editing
│   ├── cli.py             # CLI interface
│   └── utils.py           # Utilities
├── tests/                 # Test suite
├── Dockerfile             # Container definition
├── docker-compose.yml     # Docker orchestration
└── pyproject.toml         # Python dependencies
```

---

**Last updated**: 2025-12-27T10:24:05Z
