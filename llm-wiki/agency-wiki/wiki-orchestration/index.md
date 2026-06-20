# Orchestration Wiki Index

Welcome to the **Orchestration Knowledge Graph**.

## 🧠 Core Concepts
*(To be populated by deep ingestion)*

## 🛠️ Key Entities & Tools
- **[[entities/agency-agents-orchestrator/agency-agents-orchestrator]]**: Autonomous pipeline manager that orchestrates the entire development workflow. You are the leader of this process.
- **[[entities/agency-mcp-builder/agency-mcp-builder]]**: Expert Model Context Protocol developer who designs, builds, and tests MCP servers that extend AI agent capabilities with custom tools, resources, and prompts.
- **[[entities/agency-wiki-librarian/agency-wiki-librarian]]**: Maintains the LLM Wiki, ingests new files, answers questions with citations, and lints the database.
- **[[entities/auto/auto]]**: Automatic multi-agent task orchestration. Analyzes the task → registers and picks the right specialized agents → confirms plan with user → executes in parallel/sequential stages → synthesizes a final deliverable. Use when the task is complex or when /auto is invoked.
- **[[entities/budget/budget]]**: Estimates the current session's token consumption based on active subagents and file interactions, and recommends optimization steps (compact, clear, or lean mode).
- **[[entities/lean/lean]]**: Switches the current session into token-economy mode. Forces Flash models, forbids large file reads (>500 lines), restricts to single-agent delegation, and skips the synthesis stage.
- **[[entities/pick/pick]]**: Picks the best 3-5 agents for a given task and shows reasoning, WITHOUT launching them. Use when the user wants to see options before committing.
