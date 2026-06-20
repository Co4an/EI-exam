import os
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

def init_wiki():
    """Initializes the required folder structure and base files."""
    folders = ['raw', 'wiki']
    for folder in folders:
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"Created directory: {folder}/")

    # Create base files
    schema_content = "## LLM Wiki Schema\n\nSee the main documentation for rules on maintaining this wiki.\n"
    base_files = {
        'wiki/index.md': "# Wiki Index\n\nCatalog of all pages in the knowledge base.\n\n## Entities\n\n## Concepts\n\n## Sources\n",
        'wiki/log.md': "# Wiki Log\n\nAppend-only record of wiki operations.\n\n",
        'wiki/SCHEMA.md': schema_content
    }

    for filepath, content in base_files.items():
        if not os.path.exists(filepath):
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Created base file: {filepath}")

    print("Wiki initialization complete.")

def append_log(message, wiki_dir='wiki'):
    """Appends a timestamped message to the wiki log."""
    log_path = Path(wiki_dir) / 'log.md'
    if not log_path.exists():
        log_path = Path('wiki/log.md')
    
    if not log_path.exists():
        # Create it automatically if missing
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with open(log_path, 'w', encoding='utf-8') as f:
                f.write("# Wiki Log\n\nAppend-only record of wiki operations.\n\n")
        except Exception as e:
            print(f"Warning: Could not create log file: {e}")
            return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"## [{timestamp}] {message}\n\n"

    try:
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(entry)
        print("Log updated.")
    except Exception as e:
        print(f"Warning: Could not write to log file: {e}")

def list_raw():
    """Lists all files in the raw/ directory."""
    raw_path = 'raw'
    if not os.path.exists(raw_path):
        print(f"Error: {raw_path}/ not found. Run 'init' first.")
        return

    files = [f for f in os.listdir(raw_path) if os.path.isfile(os.path.join(raw_path, f))]
    for file in files:
        print(file)

def resolve_domain(node_id, node_attrs, G, wiki_dir):
    """
    Heuristically resolves which functional domain a node belongs to.
    First checks the source file. If not available, checks neighbor nodes.
    """
    # 1. Check node's own source file path
    source_file = node_attrs.get('source_file') or ''
    if source_file:
        parts = Path(source_file.replace('\\', '/')).parts
        for part in parts:
            if part.startswith('wiki-') and part != 'wiki-other':
                return part.replace('wiki-', '')

    # 2. Check neighbors
    neighbor_domains = []
    for neighbor in G.neighbors(node_id):
        n_attrs = G.nodes[neighbor]
        n_src = n_attrs.get('source_file') or ''
        if n_src:
            parts = Path(n_src.replace('\\', '/')).parts
            for part in parts:
                if part.startswith('wiki-') and part != 'wiki-other':
                    neighbor_domains.append(part.replace('wiki-', ''))

    if neighbor_domains:
        # Return the most frequent domain among neighbors
        from collections import Counter
        return Counter(neighbor_domains).most_common(1)[0][0]

    return 'other'

def get_node_subfolder(file_type):
    """Maps graphify file_type to target wiki folder."""
    if file_type in ['concept', 'rationale']:
        return 'concepts'
    elif file_type in ['document', 'paper', 'image', 'video']:
        return 'sources'
    else:
        return 'entities'

def load_source_context(file_path, base_dir):
    """Reads excerpt from source file if it exists."""
    if not file_path:
        return ""
    
    paths_to_try = [
        Path(file_path),
        Path(base_dir) / file_path,
        Path(base_dir).parent / file_path,
    ]
    for p in paths_to_try:
        if p.exists() and p.is_file():
            try:
                # Load first 10,000 characters to keep context compact
                return p.read_text(encoding='utf-8')[:10000]
            except Exception as e:
                print(f"Warning: failed to read context file {p}: {e}")
    return ""

def generate_obsidian_link(target_id, target_attrs, target_domain, source_domain):
    """Generates a proper Obsidian wikilink matching target type and domain placement."""
    label = target_attrs.get('label', target_id)
    file_type = target_attrs.get('file_type', 'concept')
    subfolder = get_node_subfolder(file_type)

    # Check if target is an agent profile (lives in subfolder entities/agent-name/agent-name.md)
    is_agent = target_id.startswith('agency-')
    
    if is_agent:
        path_suffix = f"entities/{target_id}/{target_id}"
    else:
        path_suffix = f"{subfolder}/{target_id}"

    if target_domain == source_domain:
        # Local link within the same sub-wiki
        return f"[[{path_suffix}|{label}]]"
    else:
        # Cross-domain link from vault root
        return f"[[wiki-{target_domain}/{path_suffix}|{label}]]"

def build_from_graph(graph_path, wiki_dir, domain_filter=None, force=False, backend='gemini', model_override=None):
    """Parses graph.json and builds/populates wiki pages with LLM descriptions."""
    print(f"Loading graph from {graph_path}...")
    if not os.path.exists(graph_path):
        print(f"Error: Graph file {graph_path} not found.")
        sys.exit(1)

    try:
        import networkx as nx
        from networkx.readwrite import json_graph
    except ImportError:
        print("Error: networkx is required. Please run via: uv run --with graphifyy")
        sys.exit(1)

    try:
        from graphify.llm import _call_llm
    except ImportError:
        print("Warning: Could not import graphify.llm. Will attempt custom fallback if API keys are set.")
        # Minimal fallback in case graphify is not fully imported
        def _call_llm(prompt, backend='gemini', max_tokens=1000, model=None):
            raise ImportError("graphify.llm is not available. Please run with 'uv run --with graphifyy'")

    with open(graph_path, 'r', encoding='utf-8') as f:
        graph_data = json.load(f)

    G = json_graph.node_link_graph(graph_data, edges='links')
    print(f"Graph loaded successfully: {len(G.nodes)} nodes, {len(G.edges)} edges.")

    wiki_root = Path(wiki_dir)
    
    # Track created files per domain for index updating
    domain_pages = defaultdict(lambda: defaultdict(list))

    # Resolve domains for all nodes
    node_domains = {}
    for node_id, attrs in G.nodes(data=True):
        node_domains[node_id] = resolve_domain(node_id, attrs, G, wiki_root)

    # Filter and process concept/entity nodes
    processed_count = 0
    skipped_count = 0

    for node_id, attrs in G.nodes(data=True):
        label = attrs.get('label', node_id)
        file_type = attrs.get('file_type', 'concept')
        domain = node_domains[node_id]

        # Apply domain filter if specified
        if domain_filter and domain != domain_filter:
            continue

        # Skip source nodes that already have existing raw source files on disk
        source_file = attrs.get('source_file') or ''
        subfolder = get_node_subfolder(file_type)

        if subfolder == 'sources' and source_file:
            full_source_path = wiki_root / source_file
            if full_source_path.exists():
                skipped_count += 1
                domain_pages[domain]['sources'].append((node_id, label))
                continue

        # Target file path inside functional wiki
        domain_folder = wiki_root / f"wiki-{domain}"
        
        # Ensure target folder and subdirectories exist
        domain_folder.mkdir(parents=True, exist_ok=True)
        (domain_folder / 'concepts').mkdir(exist_ok=True)
        (domain_folder / 'entities').mkdir(exist_ok=True)
        (domain_folder / 'sources').mkdir(exist_ok=True)

        target_file = domain_folder / subfolder / f"{node_id}.md"

        # Record page for indexing
        domain_pages[domain][subfolder].append((node_id, label))

        # Skip if page already exists and force is not set
        if target_file.exists() and not force:
            skipped_count += 1
            continue

        print(f"Generating explanation for [{label}] ({file_type}) in domain '{domain}'...")

        # 1. Gather neighborhood connections
        neighbors_list = []
        for neighbor in G.neighbors(node_id):
            n_attrs = G.nodes[neighbor]
            n_domain = node_domains[neighbor]
            relation = G[node_id][neighbor].get('relation', 'connected_to')
            link = generate_obsidian_link(neighbor, n_attrs, n_domain, domain)
            neighbors_list.append(f"- {link} (Связь: {relation})")
        
        neighbors_str = "\n".join(neighbors_list) if neighbors_list else "Нет прямых связей в графе."

        # 2. Gather source context
        context_excerpts = []
        # Own source file
        if source_file:
            excerpt = load_source_context(source_file, wiki_root)
            if excerpt:
                context_excerpts.append(f"--- Отрывок из {Path(source_file).name} ---\n{excerpt}")
        
        # Source files of neighbors (e.g. agent profiles defining this concept)
        for neighbor in G.neighbors(node_id):
            n_attrs = G.nodes[neighbor]
            n_src = n_attrs.get('source_file') or ''
            if n_src and n_src != source_file:
                excerpt = load_source_context(n_src, wiki_root)
                if excerpt:
                    context_excerpts.append(f"--- Контекст от смежного узла [{n_attrs.get('label', neighbor)}] ---\n{excerpt}")
                    if len(context_excerpts) >= 3:  # Limit context size to top 3 files
                        break

        combined_context = "\n\n".join(context_excerpts) if context_excerpts else "Контекст из первоисточников недоступен."

        # 3. Call LLM
        prompt = f"""You are an expert technical writer and knowledge architect for "The Agency".
Write a detailed, comprehensive 2-3 paragraph explanation of the {file_type}: "{label}".

Context from source documents:
{combined_context}

Related entities/concepts in the knowledge graph:
{neighbors_str}

Instructions:
1. Explain the role, significance, and applications of "{label}" within the context of "The Agency".
2. You MUST cross-reference the related concepts, entities, or agents listed above by weaving them naturally into the text using Obsidian wikilinks.
   Strictly use vault-relative or domain-relative paths for links as supplied in the "Related entities/concepts" list above.
3. Comply with this exact YAML frontmatter structure:
---
type: {file_type}
title: "{label}"
domain: "{domain}"
tags: [{file_type}, "graph_ingested"]
---

Output only the generated markdown page, including the YAML frontmatter. Do not wrap in markdown code blocks, do not add any preamble.
"""
        try:
            response = _call_llm(prompt, backend=backend, max_tokens=1200, model=model_override)
            
            # Clean response fences if present
            response = response.strip()
            if response.startswith("```markdown"):
                response = response[11:]
            elif response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()

            # Write file
            with open(target_file, 'w', encoding='utf-8') as wf:
                wf.write(response)
            processed_count += 1
        except Exception as e:
            print(f"Error generating description for {label}: {e}")

    print(f"Wiki generation complete. Created/updated {processed_count} files, skipped {skipped_count} existing files.")

    # 4. Update index.md for each domain
    for domain, sections in domain_pages.items():
        domain_folder = wiki_root / f"wiki-{domain}"
        index_file = domain_folder / "index.md"
        
        # Read existing index if present to preserve structure or create fresh one
        header = f"# {domain.capitalize()} Wiki Index\n\nWelcome to the **{domain.capitalize()} Knowledge Graph**.\n\n"
        
        concepts_section = "## 🧠 Core Concepts\n"
        for nid, lbl in sorted(sections['concepts']):
            concepts_section += f"- **[[concepts/{nid}|{lbl}]]**: Concept generated from knowledge graph.\n"
            
        entities_section = "## 🛠️ Key Entities & Tools\n"
        # Combine existing and new entities
        for nid, lbl in sorted(sections['entities']):
            is_agent = nid.startswith('agency-')
            if is_agent:
                entities_section += f"- **[[entities/{nid}/{nid}|{lbl}]]**: Agent profile.\n"
            else:
                entities_section += f"- **[[entities/{nid}|{lbl}]]**: Entity generated from knowledge graph.\n"

        sources_section = "## 📄 Source Documents\n"
        for nid, lbl in sorted(sections['sources']):
            sources_section += f"- **[[sources/{nid}|{lbl}]]**: Source reference.\n"

        new_index = f"{header}{concepts_section}\n{entities_section}\n{sources_section}"
        
        try:
            with open(index_file, 'w', encoding='utf-8') as wf:
                wf.write(new_index)
            print(f"Updated index at {index_file}")
        except Exception as e:
            print(f"Error updating index {index_file}: {e}")

    # Log operation
    append_log(
        f"Processed graph '{graph_path}' and synchronized functional wikis. Filter: {domain_filter}, Generated: {processed_count} pages.",
        wiki_dir=wiki_root
    )

def main():
    parser = argparse.ArgumentParser(description="LLM Wiki Helper Script")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Init command
    subparsers.add_parser('init', help='Initialize wiki structure')

    # Log command
    log_parser = subparsers.add_parser('log', help='Append to wiki log')
    log_parser.add_argument('message', type=str, help='Message to log')

    # List raw command
    subparsers.add_parser('list-raw', help='List raw sources')

    # Build-from-graph command
    bfg_parser = subparsers.add_parser('build-from-graph', help='Build and enrich wiki from graphify output')
    bfg_parser.add_argument('--graph', type=str, default='graphify-out/graph.json', help='Path to graphify graph.json')
    bfg_parser.add_argument('--wiki-dir', type=str, default='agency-wiki', help='Root directory of the wiki')
    bfg_parser.add_argument('--domain', type=str, default=None, help='Restrict to a specific functional sub-wiki')
    bfg_parser.add_argument('--force', action='store_true', help='Force regenerate existing pages')
    bfg_parser.add_argument('--backend', type=str, default='gemini', help='LLM backend (gemini, openai, deepseek, etc.)')
    bfg_parser.add_argument('--model', type=str, default=None, help='LLM model override')

    args = parser.parse_args()

    if args.command == 'init':
        init_wiki()
    elif args.command == 'log':
        append_log(args.message)
    elif args.command == 'list-raw':
        list_raw()
    elif args.command == 'build-from-graph':
        build_from_graph(
            graph_path=args.graph,
            wiki_dir=args.wiki_dir,
            domain_filter=args.domain,
            force=args.force,
            backend=args.backend,
            model_override=args.model
        )

if __name__ == "__main__":
    main()
