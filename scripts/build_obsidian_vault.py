#!/usr/bin/env python3
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "graphify-out" / "graph.json"
VAULT = ROOT / "EI-Obsidian"

COMMUNITY_NAMES = {
    0: "ЭИ в лидерстве и командах",
    1: "Компоненты ЭИ и практики саморегуляции",
    2: "ЭИ и стили поведения в конфликте",
    3: "ЭИ в межличностных отношениях",
    4: "Модели ЭИ и нейробиология эмоций",
    5: "ЭИ в переговорах",
    6: "ЭИ в межкультурной коммуникации",
    7: "Теория поколений и ЭИ",
    8: "Модель способностей и тест MSCEIT",
    9: "Теоретические модели ЭИ (обзор)",
    10: "Спорт и творчество для развития ЭИ",
    11: "Упражнения управления эмоциями",
    12: "Тест ЭИ Н. Холла",
}


def safe_name(name: str, max_len: int = 110) -> str:
    name = re.sub(r"[\\/:*?\"<>|#^[\\]]+", "-", name).strip()
    name = re.sub(r"\s+", " ", name)
    return (name[:max_len].rstrip(" .-") or "Untitled")


def yaml_scalar(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def md_escape_pipe(value: str) -> str:
    return value.replace("|", "\\|")


def relation_ru(relation: str) -> str:
    return {
        "references": "ссылается на",
        "cites": "цитирует",
        "conceptually_related_to": "концептуально связано с",
        "semantically_similar_to": "семантически похоже на",
        "participate_in": "входит в группу",
    }.get(relation, relation)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def frontmatter(title: str, tags: list[str], aliases: list[str] | None = None, **extra) -> str:
    lines = ["---", f"title: {yaml_scalar(title)}"]
    if aliases:
        lines.append("aliases:")
        for alias in aliases:
            lines.append(f"  - {yaml_scalar(alias)}")
    lines.append("tags:")
    for tag in tags:
        lines.append(f"  - {yaml_scalar(tag)}")
    for key, value in extra.items():
        if value is None:
            continue
        if isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {yaml_scalar(str(item))}")
        else:
            lines.append(f"{key}: {yaml_scalar(str(value))}")
    lines.append("---")
    return "\n".join(lines)


def main() -> None:
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in graph["nodes"]}
    label_counts = Counter(n["label"] for n in graph["nodes"])

    note_path_by_id: dict[str, Path] = {}
    note_title_by_id: dict[str, str] = {}
    for node in graph["nodes"]:
        title = node["label"]
        filename = safe_name(title)
        if label_counts[title] > 1:
            filename = safe_name(f"{title} [{node['id']}]")
        rel = Path("Ноды") / f"{filename}.md"
        note_path_by_id[node["id"]] = rel
        note_title_by_id[node["id"]] = rel.with_suffix("").as_posix()

    outgoing = defaultdict(list)
    incoming = defaultdict(list)
    for link in graph["links"]:
        outgoing[link["source"]].append(link)
        incoming[link["target"]].append(link)

    by_community = defaultdict(list)
    for node in graph["nodes"]:
        by_community[node.get("community")].append(node)

    degree = Counter()
    for link in graph["links"]:
        degree[link["source"]] += 1
        degree[link["target"]] += 1

    write(
        VAULT / ".obsidian" / "app.json",
        json.dumps(
            {
                "legacyEditor": False,
                "livePreview": True,
                "alwaysUpdateLinks": True,
                "newFileLocation": "folder",
                "newFileFolderPath": "Ноды",
            },
            ensure_ascii=False,
            indent=2,
        ),
    )
    write(
        VAULT / ".obsidian" / "graph.json",
        json.dumps(
            {
                "collapse-filter": False,
                "search": "",
                "showTags": True,
                "showAttachments": False,
                "hideUnresolved": False,
                "showOrphans": True,
                "collapse-color-groups": False,
                "colorGroups": [
                    {"query": "tag:#community", "color": {"a": 1, "rgb": 5025616}},
                    {"query": "tag:#source", "color": {"a": 1, "rgb": 14935011}},
                    {"query": "tag:#node", "color": {"a": 1, "rgb": 6591981}},
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    )
    write(
        VAULT / ".obsidian" / "workspace.json",
        json.dumps({"main": {}, "left": {}, "right": {}, "active": ""}, ensure_ascii=False, indent=2),
    )

    sources = sorted({n.get("source_file") for n in graph["nodes"] if n.get("source_file")})
    source_note_by_file = {
        src: Path("Источники") / f"{safe_name(Path(src).name)}.md"
        for src in sources
    }

    for src, rel in source_note_by_file.items():
        related = [n for n in graph["nodes"] if n.get("source_file") == src]
        body = [
            frontmatter(Path(src).name, ["source", "primary-source"], source_path=src),
            "",
            f"# {Path(src).name}",
            "",
            f"Исходный файл: `{src}`",
            "",
            "## Ноды из источника",
            "",
        ]
        for node in sorted(related, key=lambda n: (-degree[n["id"]], n["label"])):
            body.append(f"- [[{note_title_by_id[node['id']]}|{node['label']}]]")
        write(VAULT / rel, "\n".join(body))

    for cid, items in sorted(by_community.items(), key=lambda kv: (-len(kv[1]), kv[0] if kv[0] is not None else 999)):
        cname = COMMUNITY_NAMES.get(cid, f"Сообщество {cid}")
        rel = Path("Карты") / f"{safe_name(cname)}.md"
        body = [
            frontmatter(cname, ["community", "moc"], community_id=cid),
            "",
            f"# {cname}",
            "",
            items[0].get("community_summary") or "Карта сообщества графа.",
            "",
            "## Ноды",
            "",
        ]
        for node in sorted(items, key=lambda n: (-degree[n["id"]], n["label"])):
            body.append(f"- [[{note_title_by_id[node['id']]}|{node['label']}]] — {degree[node['id']]} связ.")
        write(VAULT / rel, "\n".join(body))

    for node in graph["nodes"]:
        title = node["label"]
        cid = node.get("community")
        cname = COMMUNITY_NAMES.get(cid, f"Сообщество {cid}")
        tags = ["node", f"type/{node.get('file_type', 'concept')}", f"community/{cid}"]
        aliases = [title] if label_counts[title] > 1 else None
        src = node.get("source_file")
        body = [
            frontmatter(
                title,
                tags,
                aliases=aliases,
                node_id=node["id"],
                file_type=node.get("file_type"),
                source_file=src,
                community=cname,
            ),
            "",
            f"# {title}",
            "",
            "## Кратко",
            "",
            node.get("summary") or "Краткое описание не задано.",
            "",
            "## Сообщество",
            "",
            f"[[Карты/{safe_name(cname)}|{cname}]]",
            "",
            "## Первоисточники",
            "",
        ]
        if src:
            body.append(f"- [[{source_note_by_file[src].with_suffix('').as_posix()}|{Path(src).name}]]")
        else:
            body.append("- Источник не указан в графе.")

        if outgoing[node["id"]]:
            body.extend(["", "## Исходящие связи", ""])
            for link in sorted(outgoing[node["id"]], key=lambda l: (l["relation"], nodes[l["target"]]["label"])):
                target = nodes[link["target"]]
                body.append(
                    f"- {relation_ru(link['relation'])}: [[{note_title_by_id[target['id']]}|{target['label']}]] "
                    f"`{link.get('confidence', '')}`"
                )

        if incoming[node["id"]]:
            body.extend(["", "## Входящие связи", ""])
            for link in sorted(incoming[node["id"]], key=lambda l: (l["relation"], nodes[l["source"]]["label"])):
                source = nodes[link["source"]]
                body.append(
                    f"- [[{note_title_by_id[source['id']]}|{source['label']}]]: {relation_ru(link['relation'])} "
                    f"`{link.get('confidence', '')}`"
                )

        if node.get("community_summary"):
            body.extend(["", "## Контекст сообщества", "", node["community_summary"]])

        write(VAULT / note_path_by_id[node["id"]], "\n".join(body))

    index = [
        frontmatter("EI Knowledge Graph", ["index", "moc"]),
        "",
        "# EI Knowledge Graph",
        "",
        "Obsidian vault, собранный из `graphify-out/graph.json` и локальных первоисточников `materials/`.",
        "",
        "## Карты сообществ",
        "",
    ]
    for cid, items in sorted(by_community.items(), key=lambda kv: (-len(kv[1]), kv[0] if kv[0] is not None else 999)):
        cname = COMMUNITY_NAMES.get(cid, f"Сообщество {cid}")
        index.append(f"- [[Карты/{safe_name(cname)}|{cname}]] — {len(items)} нод")
    index.extend(["", "## Первоисточники", ""])
    for src in sources:
        index.append(f"- [[{source_note_by_file[src].with_suffix('').as_posix()}|{Path(src).name}]]")
    index.extend(["", "## Центральные ноды", ""])
    for node in sorted(graph["nodes"], key=lambda n: (-degree[n["id"]], n["label"]))[:20]:
        index.append(f"- [[{note_title_by_id[node['id']]}|{node['label']}]] — {degree[node['id']]} связ.")
    write(VAULT / "00 Index.md", "\n".join(index))

    readme = [
        "# EI-Obsidian",
        "",
        "Открой эту папку как vault в Obsidian.",
        "",
        "- `00 Index.md` — главная карта.",
        "- `EI Knowledge Graph.canvas` — визуальная Canvas-карта всего графа.",
        "- `Карты/` — MOC-страницы по сообществам графа.",
        "- `Ноды/` — 149 атомарных заметок графа; каждая раскрывается отдельным скриптом `scripts/deepen_obsidian_topics.py`.",
        "- `Источники/` — заметки-первоисточники с перечнем извлеченных нод.",
    ]
    write(VAULT / "README.md", "\n".join(readme))

    canvas_nodes = []
    canvas_edges = []
    community_order = sorted(by_community, key=lambda cid: (-len(by_community[cid]), cid if cid is not None else 999))
    community_centers = {}
    outer_radius = 3200
    for i, cid in enumerate(community_order):
        angle = 2 * math.pi * i / max(len(community_order), 1)
        community_centers[cid] = (math.cos(angle) * outer_radius, math.sin(angle) * outer_radius)

    for cid, items in by_community.items():
        cx, cy = community_centers[cid]
        sorted_items = sorted(items, key=lambda n: (-degree[n["id"]], n["label"]))
        inner_radius = max(360, 110 * math.sqrt(len(sorted_items)))
        for j, node in enumerate(sorted_items):
            angle = 2 * math.pi * j / max(len(sorted_items), 1)
            rank_offset = max(0, 90 - degree[node["id"]] * 4)
            x = cx + math.cos(angle) * (inner_radius + rank_offset)
            y = cy + math.sin(angle) * (inner_radius + rank_offset)
            canvas_nodes.append(
                {
                    "id": node["id"],
                    "type": "file",
                    "file": note_path_by_id[node["id"]].as_posix(),
                    "x": round(x),
                    "y": round(y),
                    "width": 360,
                    "height": 180,
                }
            )

    for i, link in enumerate(graph["links"]):
        canvas_edges.append(
            {
                "id": f"edge-{i}",
                "fromNode": link["source"],
                "fromSide": "right",
                "toNode": link["target"],
                "toSide": "left",
                "label": relation_ru(link["relation"]),
            }
        )

    write(
        VAULT / "EI Knowledge Graph.canvas",
        json.dumps({"nodes": canvas_nodes, "edges": canvas_edges}, ensure_ascii=False, indent=2),
    )


if __name__ == "__main__":
    main()
