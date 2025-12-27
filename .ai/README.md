# .ai/ Folder - Project Memory System

**This file is part of the AI project memory system.**
**Always review before making changes. Keep it updated.**

---

## Purpose

This folder contains the persistent memory system for Jasper CLI Coder.

It serves as the **source of truth** for:
- Current project state
- Long-term knowledge and decisions
- Task tracking and progress
- Session continuity

---

## How It Works

Every AI session must:
1. **Read** `STATUS.md` and `MEMORY.json` before taking action
2. **Update** these files after meaningful changes
3. **Append** to `LOGS/activity.log` for audit trail

This enables the AI to:
- Resume context across sessions
- Avoid repeating work
- Make informed decisions
- Maintain project coherence

---

## File Overview

| File | Purpose | Update Frequency |
|------|---------|-----------------|
| `README.md` | Explains this system | Rarely |
| `STATUS.md` | Current session state | Every action |
| `GOALS.md` | Project vision | When requirements change |
| `ARCHITECTURE.md` | System design | When architecture changes |
| `DECISIONS.md` | Key decisions + rationale | When major decisions made |
| `CONTEXT.md` | Constraints and assumptions | When context changes |
| `TASKS.md` | Active/completed tasks | As work progresses |
| `MEMORY.json` | Structured runtime state | Every action |
| `INDEX.json` | File metadata | Every action |
| `LOGS/activity.log` | Append-only audit log | Every action |

---

## Git Strategy

**Version controlled** (shared knowledge):
- README.md, GOALS.md, ARCHITECTURE.md, DECISIONS.md, CONTEXT.md, TASKS.md

**Gitignored** (session-specific):
- STATUS.md, MEMORY.json, INDEX.json, LOGS/

---

## Maintenance

- Keep `MEMORY.json` under 50KB (auto-summarize if needed)
- Keep last 10 checkpoints in `LOGS/`
- Review and clean up old facts monthly

---

**Last updated**: 2025-12-27T09:09:25Z
