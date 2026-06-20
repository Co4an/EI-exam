# LLM Wiki Agents

A set of agents and scripts to automatically initialize and maintain a personal knowledge base using the LLM Wiki methodology.

## 🌟 Overview

The LLM Wiki approach shifts knowledge management from manual curation and naive Retrieval-Augmented Generation (RAG) to an incrementally compounding, agent-maintained markdown database. 

This plugin provides two key agents designed according to the Agency Framework:
- **`agency-wiki-architect`**: The architect who scaffolds new projects, creates the baseline structure (`raw/`, `wiki/`, `index.md`, `log.md`), and performs the initial mass-ingestion of source documents.
- **`agency-wiki-librarian`**: The librarian who handles day-to-day operations: answering questions with citations, adding new individual sources, and linting the wiki for contradictions and orphans.

## 🚀 Usage

You can copy the `skills/` and `scripts/` directories into your own project or global config. Once available, you can invoke these agents using your AI IDE or CLI.

### 1. Initialize a new Wiki
Create a new folder for your project, then ask the architect to set it up:
> "@agency-wiki-architect, please initialize a new wiki in this directory."

### 2. Add Sources
Place raw documents, PDFs, or text files into the newly created `raw/` directory.

### 3. Maintain and Query
Use the librarian to query your knowledge base or ingest new files:
> "@agency-wiki-librarian, I added a new article to `raw/`. Please ingest it."
>
> "@agency-wiki-librarian, based on the wiki, what is our current strategy for X?"
>
> "@agency-wiki-librarian, please run a linting pass on the wiki to find orphan pages."

## 🛠️ Helper Scripts

The repository includes a python script `scripts/wiki_manager.py` that the agents use under the hood to perform safe filesystem operations (creating folders, base files, and logging).

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
