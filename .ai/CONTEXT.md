# Project Context

**This file is part of the AI project memory system.**
**Always review before making changes. Keep it updated.**

---

## Environment

- **Developer**: Solo developer (no team collaboration needed)
- **Primary OS**: Linux (development and deployment)
- **Python Version**: 3.11+
- **Container Runtime**: Docker + docker-compose

---

## Constraints

1. **Solo Use Only**
   - No multi-user features needed
   - No access control or permissions
   - Single developer workflow

2. **Portability Required**
   - Must work on any machine with Docker
   - All state in project directory (no external DBs)
   - Easy to copy to new machine and resume

3. **Memory is Mandatory**
   - `.ai/` folder must always exist
   - Must be read before every action
   - Must be updated after every meaningful change

4. **Safety First**
   - No destructive actions without approval
   - Always show diffs before applying
   - Automatic backups before edits

5. **Work in Small Steps**
   - One logical change at a time
   - Ask for confirmation before proceeding
   - Never run ahead without user approval

---

## Assumptions

- User has basic command line proficiency
- User has Docker installed (or can install it)
- User has OpenAI API key (or will use local model)
- Project lives in a git repository (optional but recommended)
- User wants to understand what the AI is doing (not a black box)

---

## Boundaries

### In Scope:
- ✅ Terminal-based CLI interface
- ✅ File reading and editing within project directory
- ✅ Persistent memory across sessions
- ✅ Safe, diff-based editing
- ✅ Docker support
- ✅ Multi-model provider abstraction

### Out of Scope (for v1):
- ❌ Web UI or graphical interface
- ❌ Team collaboration features
- ❌ Cloud-hosted service
- ❌ Code execution sandboxing
- ❌ Automatic multi-file refactoring
- ❌ IDE plugins or extensions

---

## Dependencies

### Required:
- Python 3.11+
- Poetry (package manager)
- Docker (for containerization)

### Optional:
- Git (for version control)
- OpenAI API key (or local LLM alternative)

---

## File System Access

- **Working Directory**: `/home/kris/Jasper_CLI_Coder`
- **Memory Directory**: `.ai/` (must always exist)
- **Scope**: Only files within project directory
- **Restrictions**: Never touch files outside project root

---

## Development Workflow

1. AI reads `.ai/STATUS.md` and `.ai/MEMORY.json`
2. AI proposes action
3. User approves
4. AI performs action
5. AI updates `.ai/` memory files
6. Repeat

---

## Key Principles

1. **Explicit over implicit**: Always explain before acting
2. **Reversible over irreversible**: Prefer changes that can be undone
3. **Simple over complex**: Favor clarity and maintainability
4. **Portable over optimized**: Must work everywhere, speed is secondary
5. **Memory over intelligence**: Persistent context beats clever algorithms

---

## Stability Notice

**🔒 STABLE BASELINE ESTABLISHED: 2025-12-27 🔒**

This project has reached a **stable baseline state** as of Phase 5 completion.

**What This Means:**
- Core architecture is solidified
- All foundational systems are operational
- Memory, governance, and safety systems are active
- Provider abstraction layer is complete
- Docker containerization is functional

**Future Development:**
- Must proceed via new phases only
- Requires approval before structural changes
- Must respect EVOLUTION.md constitutional rules
- Must update UPGRADE_LOG.md for all changes
- Must pass SELF_CHECK.md before modifications

**This is not a freeze — this is a foundation.**

Future expansions should build on this stable base, not refactor it.

---

**Last updated**: 2025-12-27T18:04:55Z
