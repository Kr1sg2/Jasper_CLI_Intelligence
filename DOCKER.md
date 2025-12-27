# Docker Quick Reference

Common commands for running Jasper CLI Coder in Docker.

## Build

```bash
# Build the image
docker compose build

# Rebuild without cache (if dependencies changed)
docker compose build --no-cache
```

## Run Commands

### Pattern
```bash
docker compose run --rm jasper jasper <command>
```

### Common Commands
```bash
# Status - Check current project state
docker compose run --rm jasper jasper status

# Help - Show available commands
docker compose run --rm jasper jasper --help

# Init - Initialize project memory (new projects)
docker compose run --rm jasper jasper init

# Doctor - Validate .ai/ structure
docker compose run --rm jasper jasper doctor
```

## Development

### Interactive Shell
```bash
# Start a bash shell in the container
docker compose --profile dev run --rm jasper-shell

# Inside the shell:
jasper status
jasper --help
python -m jasper.memory
pytest
```

### Run Tests
```bash
docker compose run --rm jasper pytest
docker compose run --rm jasper pytest -v  # Verbose
docker compose run --rm jasper pytest tests/test_memory.py  # Specific file
```

### Run Linting
```bash
docker compose run --rm jasper ruff check jasper/
```

## Troubleshooting

### Permission Issues

If files created by the container have wrong permissions:

```bash
# Check your user ID
id -u

# Override user in docker-compose.yml or use:
docker compose run --rm -u "$(id -u):$(id -g)" jasper jasper status
```

### Command Hangs

If a command appears to hang:

1. Try with explicit TTY allocation:
   ```bash
   docker compose run --rm -it jasper jasper <command>
   ```

2. Use `--help` to test basic connectivity:
   ```bash
   docker compose run --rm jasper jasper --help
   ```

3. Check if the service is waiting for input

### Image Issues

```bash
# Remove old image and rebuild
docker compose down
docker rmi jasper-cli:latest
docker compose build --no-cache
```

### View Logs

```bash
# If running as a daemon (not with 'run --rm')
docker compose logs jasper
docker compose logs -f jasper  # Follow logs
```

## Cleanup

```bash
# Remove containers (but keep the image)
docker compose down

# Remove everything (containers, networks, images)
docker compose down --rmi all --volumes

# Remove just the container (if stuck)
docker rm -f jasper-cli
docker rm -f jasper-shell
```

## Direct Docker Commands (Without Compose)

If you prefer to use Docker directly:

```bash
# Build
docker build -t jasper-cli:latest .

# Run with workspace mounted
docker run --rm -v "$(pwd):/workspace" -u "$(id -u):$(id -g)" jasper-cli:latest jasper status

# Interactive shell
docker run --rm -it -v "$(pwd):/workspace" -u "$(id -u):$(id -g)" jasper-cli:latest /bin/bash
```

## Notes

- **Always use `--rm`**: Automatically removes the container after it exits
- **Workspace is `/workspace`**: Your project directory is mounted there
- **`.ai/` folder persists**: Memory is stored on your host, not in the container
- **User is `jasper`**: Runs as non-root user (UID 1000) for security
- **Profiles**: Use `--profile dev` to access dev-only services like `jasper-shell`

---

**Last updated**: 2025-12-27T10:24:05Z
