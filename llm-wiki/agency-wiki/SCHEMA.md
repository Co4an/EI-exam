---
type: meta-schema
description: Root schema rules for the Agency Meta-Wiki index, coordinating multiple functional wikis.
---

# Master Schema for Agency Meta-Wiki

## 1. Architecture Overview
This is the root indexing layer of the Agency Wiki. Instead of housing raw agent data directly, this level acts as an **indexer of indices** and a coordinator for cross-domain synthesis. 
The actual knowledge graphs are partitioned into functional sub-wikis (e.g., `wiki-engineering`, `wiki-marketing`).

## 2. Directory Structure Conventions
- **`wiki-[domain]/`**: Functional sub-wikis containing their own localized `SCHEMA.md`, `index.md`, `sources/`, `concepts/`, and `entities/` (holding raw agent profiles).

## 3. Master Index Page (`index.md`)
- The root `index.md` MUST serve as the entry point (Map of Content) to all functional wikis.
- Links to functional wikis should use standard markdown/obsidian paths to their specific index files (e.g., `[[wiki-engineering/index|Engineering Wiki]]`).

## 4. Cross-Domain Synthesis (Optional future capability)
If a concept spans multiple functional groups (e.g., a "Product Launch" requiring Engineering, Marketing, and Sales agents):
- A `wiki-synthesis/` directory can be created at this root level.
- Synthesis pages should link to the specific domain concepts: `[[wiki-engineering/concepts/Rapid Iteration]]` + `[[wiki-marketing/concepts/Go To Market]]`.
- Frontmatter for synthesis pages:
  ```yaml
  ---
  type: synthesis
  domains_involved: []
  tags: [cross-functional]
  ---
  ```

## 5. Global Linking Rules
- When linking across different functional wikis, always use relative paths from the root to ensure Obsidian/wiki software resolves them correctly: `[[wiki-[domain]/[type]/[name] ]]`.
- Avoid duplicating concepts that exist in specific domains; link to the authoritative domain's concept page instead.
