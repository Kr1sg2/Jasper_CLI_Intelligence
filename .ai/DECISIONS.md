# Architecture Decision Records (ADRs)

**This file is part of the AI project memory system.**
**Always review before making changes. Keep it updated.**

---

## Format

Each decision follows this structure:
- **Date**: When decision was made
- **Decision**: What was decided
- **Rationale**: Why this choice
- **Alternatives Considered**: What else was evaluated
- **Status**: Active / Deprecated / Superseded

---

## ADR-001: Memory-First Architecture

**Date**: 2025-12-27
**Status**: Active

**Decision**: All project state lives in `.ai/` folder as plain text files (JSON + Markdown)

**Rationale**:
- Human-readable and inspectable
- Git-friendly for version control
- No database dependency
- Easy to backup and restore
- Can be edited manually if needed
- Works across machines without migration

**Alternatives Considered**:
- SQLite database (rejected: harder to inspect, not as portable)
- YAML instead of JSON (rejected: more error-prone parsing)
- No persistent memory (rejected: defeats core requirement)

---

## ADR-002: Typer for CLI Framework

**Date**: 2025-12-27
**Status**: Active

**Decision**: Use Typer for building the CLI

**Rationale**:
- Modern, type-safe Python CLI framework
- Automatic help generation
- Built on Click (battle-tested)
- Great developer experience
- Good documentation

**Alternatives Considered**:
- Click (rejected: more boilerplate, less type-safe)
- argparse (rejected: too verbose, dated API)
- Custom CLI (rejected: reinventing the wheel)

---

## ADR-003: OpenAI SDK First, Abstracted Interface

**Date**: 2025-12-27
**Status**: Active

**Decision**: Start with OpenAI API, but design abstract provider interface from day 1

**Rationale**:
- OpenAI is widely used and well-documented
- Simple to get started quickly
- Abstract interface enables future model swapping
- Can add local models (Ollama) later without refactoring
- Environment variable or config file for model selection

**Alternatives Considered**:
- LiteLLM (rejected: extra dependency, can add later if needed)
- Direct API calls (rejected: reinventing SDK features)
- Local models first (rejected: harder to develop/debug initially)

---

## ADR-004: Diff-Based Editing Only

**Date**: 2025-12-27
**Status**: Active

**Decision**: Never overwrite files directly; always generate diffs and require approval

**Rationale**:
- Safety: prevents accidental data loss
- Transparency: user sees exactly what will change
- Reversibility: can decline or modify before applying
- Auditability: diffs logged to activity.log

**Alternatives Considered**:
- Direct file writes (rejected: too dangerous)
- Backup-then-overwrite (rejected: still risky, recovery is manual)
- Line-by-line editing (rejected: too granular, tedious UX)

---

## ADR-005: Poetry for Dependency Management

**Date**: 2025-12-27
**Status**: Active

**Decision**: Use Poetry instead of pip + requirements.txt

**Rationale**:
- Better dependency resolution
- Lock file for reproducibility
- Simpler virtual environment management
- Modern standard in Python ecosystem
- Good Docker integration

**Alternatives Considered**:
- pip + requirements.txt (rejected: manual dependency management)
- pipenv (rejected: slower, less popular now)
- conda (rejected: overkill for this project)

---

## ADR-006: Docker for Portability, Not State

**Date**: 2025-12-27
**Status**: Active

**Decision**: Docker is for environment isolation; all state lives in mounted project directory

**Rationale**:
- State (`.ai/` folder) must survive container restarts
- Volume mount entire project directory
- Docker provides consistent Python environment
- Easy to run on different machines
- No state inside container = easy to rebuild

**Alternatives Considered**:
- State inside container (rejected: loses memory on restart)
- Docker volumes for .ai/ (rejected: harder to backup/inspect)
- No Docker (rejected: less portable, environment inconsistencies)

---

## ADR-007: Git Strategy for .ai/ Folder

**Date**: 2025-12-27
**Status**: Active

**Decision**: Track static docs, gitignore dynamic state

**Tracked** (shared knowledge):
- README.md, GOALS.md, ARCHITECTURE.md, DECISIONS.md, CONTEXT.md, TASKS.md

**Gitignored** (session-specific):
- STATUS.md, MEMORY.json, INDEX.json, LOGS/

**Rationale**:
- Static docs = useful for all developers
- Dynamic state = specific to current session/machine
- Avoids merge conflicts on MEMORY.json
- Each developer maintains their own session state

**Alternatives Considered**:
- Track everything (rejected: merge conflicts on state files)
- Track nothing (rejected: loses documentation benefits)

---

**Last updated**: 2025-12-27T09:09:25Z
