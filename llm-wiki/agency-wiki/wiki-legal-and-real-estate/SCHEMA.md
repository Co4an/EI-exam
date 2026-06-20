# Schema for Legal-And-Real-Estate Wiki

## 1. Page Types & Frontmatter

### Source Pages (in `sources/`)
```yaml
---
type: source
source_id: [agent-name]
category: legal-and-real-estate
tags: []
date_added: [YYYY-MM-DD]
---
```

### Concept Pages (in `concepts/`)
```yaml
---
type: concept
aliases: []
tags: []
related_agents: []
---
```

### Entity Pages (in `entities/`)
```yaml
---
type: entity
entity_type: [tool/framework/platform]
tags: []
---
```

## 2. Linking Conventions
- Always link to agent sources using `[[sources/agent-name]]`
- Link concepts using `[[concepts/concept-name]]`
- Link entities using `[[entities/entity-name]]`

## 3. Structural Rules
- Extract key methodologies into concepts.
- Extract tools/platforms into entities.
- Ensure every agent source page links to at least one concept or entity.
