# Project Governance & Hygiene

**This file is part of the AI project memory system.**  
**Always review before making structural changes. Keep it updated.**

**Purpose**: Define best practices for keeping the project clean, maintainable, and well-documented. This is a permanent reminder of discipline and clarity over convenience.

---

## Core Principles

### 1. Every Change Must Justify Its Existence
- Do not add code "just in case"
- Do not create files for experiments without marking them
- Do not leave behind dead code or unused imports
- Every file, function, and line should have a clear purpose

### 2. Transparency Over Convenience
- Make changes visible, not hidden
- Document decisions, don't just implement them
- Update memory files immediately after structural changes
- Log all significant actions to `.ai/LOGS/activity.log`

### 3. Reversibility Over Permanence
- Prefer archiving to deletion
- Keep history, even when moving forward
- Never silently modify or remove legacy content
- Always provide a path back

---

## Directory Hygiene

### Keep Directories Clean
- ✅ Every file in a directory should be actively used
- ✅ Remove or archive unused experiments
- ✅ Mark deprecated content explicitly
- ✅ Use meaningful names that reflect current purpose

### Directory Structure Guidelines
```
/home/kris/Jasper_CLI_Coder/
├── .ai/                    # Memory system (never delete)
│   ├── *.md               # Always keep updated
│   ├── *.json             # Active memory files
│   ├── LOGS/              # Append-only logs
│   └── GOVERNANCE.md      # This file
├── jasper/                # Active production code only
│   ├── *.py               # Current, working modules
│   └── LEGACY_*.py        # Deprecated but preserved
├── tests/                 # Active tests
└── docs/                  # Active documentation
```

### What NOT to Keep in Active Directories
- ❌ Experimental files without clear naming
- ❌ Backup files (`.bak`, `~`, etc.)
- ❌ Editor artifacts (`.swp`, `.tmp`)
- ❌ Dead code that "might be useful later"
- ❌ Commented-out implementations (move to legacy or delete)

---

## Legacy Handling Rules

### When to Mark as Legacy
Mark content as legacy when:
- It's been superseded by a better implementation
- It's no longer used but has historical value
- It's kept for reference but not maintained
- It's deprecated but removal would break context

### How to Mark Legacy Content

#### Files
- **Prefix**: Use `LEGACY_` for legacy files
  ```
  jasper/LEGACY_old_parser.py
  .ai/LOGS/LEGACY_2024_archive.json
  ```
- **Header comment**: Add clear deprecation notice
  ```python
  """
  LEGACY: This module is deprecated as of 2025-12-27.
  Replaced by: jasper/new_parser.py
  Reason: Better performance and clearer API
  Do not modify - kept for historical reference only.
  """
  ```

#### Folders
- **Prefix**: Use `LEGACY_` for legacy directories
  ```
  jasper/LEGACY_v1_modules/
  ```
- **Add README**: Explain why it's legacy and what replaced it

### Legacy Transition Process
1. **Create the replacement** (new implementation)
2. **Test the replacement** (ensure equivalence)
3. **Mark the old as legacy** (rename, add notice)
4. **Update all references** (point to new implementation)
5. **Log the transition** (`.ai/LOGS/activity.log`)
6. **Update memory files** (STATUS.md, DECISIONS.md)

### Never Silently Modify Legacy
- ✅ Legacy files are frozen (read-only conceptually)
- ❌ Don't "fix" legacy code - it's for reference
- ❌ Don't update imports in legacy files
- ✅ If changes needed, un-legacy it first (justify and document)

---

## Archive vs Delete

### When to Archive
Archive when:
- Content has historical value
- Might be referenced later
- Represents a completed phase
- Documents past decisions

### When to Delete
Delete only when:
- File is truly temporary (test artifacts)
- Content has no value (duplicate, corrupted)
- Clearly marked as disposable
- Documented in activity log

### Archive Locations
```
.ai/LOGS/archived_tasks.json       # Completed tasks
.ai/LOGS/LEGACY_*.json             # Old memory snapshots
jasper/LEGACY_*.py                 # Old implementations
```

### Deletion Requirements
Before deleting any file:
1. ✅ Confirm it's not referenced anywhere
2. ✅ Check if it has historical value (if yes, archive instead)
3. ✅ Log the deletion to activity.log with reason
4. ✅ Update memory files if structural

---

## Code Hygiene

### Keep Code Clean
- ✅ Remove unused imports
- ✅ Remove commented-out code (commit history is the archive)
- ✅ Remove debug print statements
- ✅ Remove "TODO" comments older than 30 days (convert to tasks)

### Experiment Naming
If creating experimental code:
- Use clear prefixes: `EXPERIMENT_`, `WIP_`, `TEST_`
- Include date: `EXPERIMENT_2025_12_27_feature.py`
- Document purpose in header
- Archive or promote within 7 days

### Dead Code Detection
Regularly check for:
- Functions never called
- Modules never imported
- Files not referenced in memory
- Commented-out blocks over 20 lines

---

## Structural Changes

### What Counts as Structural
- Adding/removing directories
- Moving files between directories
- Renaming core modules
- Adding new top-level files
- Changing `.ai/` structure

### Structural Change Process
1. **Plan the change** (document rationale)
2. **Check dependencies** (what breaks?)
3. **Update code** (make the change)
4. **Update memory files immediately**:
   - `.ai/STATUS.md` (note the change)
   - `.ai/MEMORY.json` (add to key_facts)
   - `.ai/ARCHITECTURE.md` (update structure)
   - `.ai/DECISIONS.md` (record decision)
5. **Log to activity.log** (with details)
6. **Update INDEX.json** (via update_index())

### Never Do Silently
- ❌ Moving files without updating imports
- ❌ Renaming without updating documentation
- ❌ Restructuring without memory updates
- ❌ Deleting without logging

---

## Memory File Integration

### GOVERNANCE.md is First-Class
This file should be:
- ✅ Reviewed before structural changes
- ✅ Referenced in planning discussions
- ✅ Updated when policies evolve
- ✅ Treated as authoritative for hygiene decisions

### When to Review This File
- Before adding new directories
- Before marking anything as legacy
- Before archiving or deleting
- Before major refactors
- When in doubt about cleanliness

### Keep This File Updated
- Add new rules as patterns emerge
- Document exceptions when they occur
- Refine guidelines based on experience
- Remove rules that prove unhelpful

---

## Enforcement (Future)

Currently this file serves as **guidance only** - no automated enforcement.

### Future Possibilities (Not Implemented Yet)
- Automated detection of unmarked legacy files
- Lint rules for file naming
- Pre-commit hooks for memory file updates
- Health checks for directory cleanliness

### Current Approach
- **Manual review** before changes
- **Conscious decision-making**
- **Discipline over automation**
- **Trust over enforcement**

---

## Examples

### Good: Clear Experiment
```
jasper/EXPERIMENT_2025_12_27_new_parser.py
"""
Experiment: Testing new parsing approach using AST
Created: 2025-12-27
Author: AI Agent
Status: Active experiment, evaluate by 2026-01-03
If successful: Promote to jasper/parser.py
If not: Archive to LEGACY_experiments/
"""
```

### Bad: Unnamed Experiment
```
jasper/parser2.py  # What is this? Why does it exist?
```

### Good: Legacy Marking
```
jasper/LEGACY_v1_parser.py
"""
LEGACY: Deprecated 2025-12-27
Replaced by: jasper/parser.py
Reason: New parser handles edge cases better
Do not modify - kept for reference only
"""
```

### Bad: Unmarked Legacy
```
jasper/old_parser.py  # Still looks active
```

---

## Quick Reference Checklist

### Before Adding a File:
- [ ] Does this file have a clear, documented purpose?
- [ ] Is the name descriptive and unambiguous?
- [ ] If experimental, is it clearly marked?
- [ ] Will I remember why this exists in 3 months?

### Before Marking as Legacy:
- [ ] Is there a working replacement?
- [ ] Have I added the LEGACY_ prefix?
- [ ] Have I added a deprecation notice?
- [ ] Have I logged the transition?
- [ ] Have I updated memory files?

### Before Deleting:
- [ ] Does this have historical value? (If yes, archive instead)
- [ ] Am I sure nothing references this?
- [ ] Have I logged the deletion with reason?
- [ ] Is this truly temporary/disposable?

### Before Structural Changes:
- [ ] Have I reviewed GOVERNANCE.md?
- [ ] Have I documented the rationale?
- [ ] Have I planned the memory updates?
- [ ] Do I understand the dependencies?

---

## Revision History

- **2025-12-27**: Initial version - Established core governance principles
  - Defined legacy handling rules
  - Established archive vs delete guidelines
  - Set structural change requirements

---

**Remember: Discipline and clarity create maintainable systems. Every file, every change, every decision should justify its existence.**

**Last updated**: 2025-12-27T09:59:28Z
