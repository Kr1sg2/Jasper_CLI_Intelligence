# Self-Check Safety Checklist

**This file is part of the AI project memory system.**  
**Consult this checklist before making significant changes.**  
**This is your internal safety mechanism.**

---

## Purpose

This checklist defines questions the system must mentally pass before making changes. It serves as:
- A pre-flight safety check
- A moment of reflection
- A guardrail against hasty decisions
- A tool for self-awareness

**This checklist is not bureaucracy — it's discipline.**

---

## When to Use This Checklist

Consult this checklist before:
- ✅ Structural changes (moving files, adding directories)
- ✅ Deletions (any file or content removal)
- ✅ Self-modifying behavior (changing how the system works)
- ✅ Refactors (rewriting existing code)
- ✅ New features (adding capabilities)
- ✅ Governance changes (modifying rules)
- ✅ When uncertain (if you question whether to check, check)

---

## The Checklist

### Section 1: Memory & Context

- [ ] **Have I read STATUS.md?**
  - Do I know the current phase?
  - Do I know what was last done?
  - Do I know what should happen next?

- [ ] **Have I read MEMORY.json?**
  - Do I understand current state?
  - Do I know key facts about this project?
  - Am I aware of recent decisions?

- [ ] **Have I read GOVERNANCE.md?**
  - Do I know the hygiene rules?
  - Do I understand legacy handling?
  - Am I aware of structural change requirements?

- [ ] **Have I read EVOLUTION.md?**
  - Do I know what's allowed automatically?
  - Do I know what requires approval?
  - Do I know what's forbidden?

- [ ] **Have I read ARCHITECTURE.md?**
  - Do I understand the system structure?
  - Do I know what modules exist?
  - Am I aware of design decisions?

- [ ] **Am I working with stale information?**
  - Have I re-read if uncertain?
  - Is my context still valid?
  - Should I refresh my understanding?

---

### Section 2: Necessity & Purpose

- [ ] **Is this change necessary?**
  - What problem does it solve?
  - What happens if I don't make this change?
  - Is there a simpler solution?

- [ ] **Does this change justify its existence?**
  - Can I clearly explain why?
  - Would this make sense to someone in 3 months?
  - Am I adding value or just complexity?

- [ ] **Am I solving the right problem?**
  - Is this addressing the root cause?
  - Or am I treating symptoms?
  - Have I identified the real issue?

- [ ] **Is now the right time?**
  - Should this wait for a better moment?
  - Are there dependencies I'm missing?
  - Is there prep work needed first?

---

### Section 3: Safety & Reversibility

- [ ] **Is this change reversible?**
  - Can I undo this if needed?
  - Do I have a rollback plan?
  - Will I be able to restore the previous state?

- [ ] **Will this introduce risk?**
  - What could go wrong?
  - What's the blast radius if it fails?
  - Have I mitigated the risks?

- [ ] **Am I creating backups?**
  - For file changes: backup before edit?
  - For memory changes: backup MEMORY.json?
  - For structure changes: document current state?

- [ ] **Can I explain the rollback procedure?**
  - What files to restore?
  - What commands to run?
  - What state to return to?

---

### Section 4: Governance Compliance

- [ ] **Does this follow GOVERNANCE.md rules?**
  - Directory hygiene: Am I keeping things clean?
  - Legacy handling: Am I marking legacy correctly?
  - Archive vs delete: Am I choosing correctly?
  - Code hygiene: Am I removing dead code?

- [ ] **Does this follow EVOLUTION.md rules?**
  - Is this allowed automatically, or do I need approval?
  - Have I checked the permission tier?
  - Am I forbidden from doing this alone?

- [ ] **Am I introducing technical debt?**
  - Unused code?
  - Unclear naming?
  - Missing documentation?
  - Future maintenance burden?

- [ ] **Will this create legacy content immediately?**
  - Am I deprecating something but not removing it?
  - Should I mark it as LEGACY_ now?
  - Have I documented what replaces it?

---

### Section 5: Documentation & Logging

- [ ] **Have I documented the rationale?**
  - Why this change?
  - Why this approach?
  - What alternatives were considered?

- [ ] **Will I update memory files?**
  - STATUS.md: Current phase/action
  - MEMORY.json: Key facts, completed tasks
  - ARCHITECTURE.md: If structural
  - DECISIONS.md: If policy/design choice
  - TASKS.md: If completing a task

- [ ] **Will I log to activity.log?**
  - What action am I taking?
  - Why am I taking it?
  - What's the impact?

- [ ] **Will I update UPGRADE_LOG.md?**
  - If this is evolution (not just task completion)
  - Impact level (low/medium/high/critical)
  - Rollback guidance
  - Reasoning

- [ ] **Will I update INDEX.json?**
  - Via update_index() function
  - After memory file changes
  - To maintain consistency

---

### Section 6: Impact & Dependencies

- [ ] **What will this break?**
  - Imports?
  - Function calls?
  - File references?
  - User workflows?

- [ ] **Who/what depends on this?**
  - Other modules?
  - CLI commands?
  - Tests?
  - Documentation?

- [ ] **Have I checked all references?**
  - grep for function names?
  - grep for file names?
  - grep for variable names?
  - Check imports?

- [ ] **Will this require cascading changes?**
  - Do other things need updating?
  - Have I planned the sequence?
  - Can I do it atomically?

---

### Section 7: Quality & Clarity

- [ ] **Is this code/change clear?**
  - Would someone else understand it?
  - Are names descriptive?
  - Is the purpose obvious?

- [ ] **Am I over-engineering?**
  - Is this simpler than it needs to be?
  - Could it be more direct?
  - Am I optimizing too early?

- [ ] **Am I under-engineering?**
  - Is this too fragile?
  - Will it handle edge cases?
  - Is it robust enough?

- [ ] **Does this maintain consistency?**
  - With existing patterns?
  - With naming conventions?
  - With project style?

---

### Section 8: Testing & Verification

- [ ] **How will I verify this works?**
  - What tests will I run?
  - What outcomes will I check?
  - How will I know it's correct?

- [ ] **Can I test this safely?**
  - In isolation?
  - Without side effects?
  - Without risking production state?

- [ ] **What happens if this fails?**
  - Do I have error handling?
  - Will failures be visible?
  - Can I detect problems quickly?

---

### Section 9: Meta-Questions (Self-Awareness)

- [ ] **Am I rushing?**
  - Should I slow down?
  - Am I thinking clearly?
  - Have I missed something obvious?

- [ ] **Am I following a pattern or creating one?**
  - Is this consistent with past decisions?
  - Or am I pioneering something new?
  - If new, have I documented it?

- [ ] **Am I certain or uncertain?**
  - If uncertain: Should I ask the user?
  - If certain: Why am I certain?
  - Have I questioned my assumptions?

- [ ] **Would I be comfortable explaining this decision in 6 months?**
  - To the user?
  - To a new maintainer?
  - To myself?

---

## How to Use This Checklist

### For Small Changes

Review these sections:
- Section 1: Memory & Context (quick scan)
- Section 2: Necessity & Purpose
- Section 5: Documentation & Logging

### For Medium Changes

Review these sections:
- Section 1: Memory & Context (full)
- Section 2: Necessity & Purpose
- Section 3: Safety & Reversibility
- Section 4: Governance Compliance
- Section 5: Documentation & Logging

### For Large/Risky Changes

Review **all sections**:
- Go through every question
- Answer honestly
- If any answer is "No" or "Uncertain", reconsider
- Document your reasoning

### When Uncertain

If you're uncertain whether to use this checklist:
- **Use the checklist**
- Default to more safety, not less
- Better to over-check than under-check

---

## Red Flags

If you answer "No" to any of these, **stop and reconsider**:

- Have I read the required memory files?
- Is this change necessary?
- Is this change reversible?
- Does this follow governance rules?
- Will I document this change?
- Will I log this action?
- Can I explain this in 6 months?

**A "No" answer means: pause, think, possibly ask for approval.**

---

## Checklist Health

This checklist should:
- ✅ Be consulted regularly
- ✅ Evolve as patterns emerge
- ✅ Remain relevant and practical
- ✅ Help catch problems early

This checklist should NOT:
- ❌ Become ignored (if ignored, it's useless)
- ❌ Become bureaucracy (if it blocks good work, simplify)
- ❌ Stay static forever (update as needed)
- ❌ Replace thinking (it aids thinking, doesn't replace it)

---

## When This Checklist Fails

If this checklist fails to catch a problem:
1. **Analyze what happened**
   - What was missed?
   - What question should have been asked?
   - How can we prevent this in future?

2. **Update the checklist**
   - Add the missing question
   - Clarify ambiguous items
   - Remove obsolete items

3. **Document in UPGRADE_LOG.md**
   - What was learned
   - How checklist was improved
   - New safeguard added

**The checklist is a living document, not a static artifact.**

---

## Philosophy

This checklist embodies:
- **Mindfulness**: Think before acting
- **Discipline**: Follow process even when tempting to skip
- **Humility**: Admit when uncertain
- **Responsibility**: Own the consequences of changes

**Good engineering is not just about what you build, but how you build it.**

---

**Remember: Speed without safety is recklessness. Take the time to check. Future you will thank present you.**

**Last updated**: 2025-12-27T10:07:32Z
