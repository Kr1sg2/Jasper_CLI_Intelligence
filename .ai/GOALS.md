# Project Goals

**This file is part of the AI project memory system.**
**Always review before making changes. Keep it updated.**

---

## Vision

Build a terminal-based AI coding assistant similar to Copilot CLI or Claude Code.

---

## Core Requirements

### 1. Persistent Memory
- Long-term project understanding via `.ai/` folder
- Context persists across sessions, days, weeks
- Can resume seamlessly on any machine

### 2. Safe File Operations
- Diff-based editing (never blind overwrites)
- Approval gates before destructive actions
- Dry-run mode for all operations
- Automatic backups before changes

### 3. Multi-Model Support
- Start with OpenAI API
- Abstract provider interface for future models
- Support local LLMs (Ollama, etc.) later
- Model selection via environment variable or config

### 4. Portability
- Runs locally (not cloud-dependent)
- Docker support for isolation and reproducibility
- Can be copied to another machine with full context intact
- All state lives in project directory

### 5. Developer Experience
- Simple, clear CLI commands
- Helpful error messages
- Always explain what will happen before doing it
- Small, reversible steps

---

## Non-Goals (Out of Scope for v1)

- ❌ Web UI or GUI
- ❌ Multi-user collaboration
- ❌ Code execution sandboxing
- ❌ Automatic refactoring across multiple files
- ❌ Team features (shared memory, permissions)

---

## Success Criteria

A successful v1 means:
- ✅ Can initialize a project with `jasper init`
- ✅ Can show current status with `jasper status`
- ✅ Can plan changes with `jasper plan <request>`
- ✅ Can edit files safely with `jasper edit <file>`
- ✅ Memory persists across CLI sessions
- ✅ Works inside Docker with volume mounts
- ✅ Can be copied to new machine and resume work

---

**Last updated**: 2025-12-27T09:09:25Z
