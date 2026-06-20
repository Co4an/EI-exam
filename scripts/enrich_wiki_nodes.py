#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / "graphify-out" / "graph.json"
WIKI = ROOT / "graphify-out" / "wiki"
GRAPH_HTML = ROOT / "graphify-out" / "graph.html"


COMMUNITY_SUMMARIES = {
    0: (
        "Раздел связывает ЭИ с лидерством, командной культурой, психологической "
        "безопасностью, обратной связью, стрессом и производительностью. В лекции "
        "05 ЭИ трактуется как практический управленческий ресурс: руководитель "
        "работает с настроением, уязвимостью, обратной связью и командными ролями, "
        "а не только с индивидуальными эмоциями."
    ),
    1: (
        "Раздел раскрывает модель Гоулмана через пять компонентов: самосознание, "
        "саморегуляцию, мотивацию, эмпатию и социальные навыки. Лекция 2-3 дает "
        "практики развития этих компонентов, а статья Шевыревой и Федосовой "
        "показывает, как они соотносятся с моделью способностей и моделью Люсина."
    ),
    2: (
        "Раздел фиксирует эмпирическую связку ЭИ и конфликтного поведения. Статья "
        "Зиминой использует методику Н. Холла, опросник Томаса-Килманна и тест "
        "Бойко, показывая, что управление эмоциями, самомотивация и эмпатия "
        "статистически связаны с барьерами общения и выбором конфликтного стиля."
    ),
    3: (
        "Раздел показывает ЭИ как ресурс межличностных отношений: коммуникации, "
        "доверия, разрешения конфликтов и работы в многопоколенческих командах. "
        "Лекция 04 связывает это с поколенческими различиями, а статья Эделевой "
        "описывает EI как фактор качества социальных взаимодействий."
    ),
    4: (
        "Раздел собирает базовые модели ЭИ и нейробиологическую рамку эмоций. "
        "Опорная линия: эмоции дают информацию для мышления и поведения; модель "
        "Майера-Сэловея-Карузо описывает ЭИ как способность обрабатывать эту "
        "информацию, а смешанные модели добавляют личностные и социальные качества."
    ),
    5: (
        "Раздел переносит ЭИ в переговоры: распознавание эмоциональных триггеров, "
        "управление стрессом, активное слушание, учет культурных различий и работа "
        "с высокими ставками. В лекции 6 ЭИ нужен, чтобы снижать реактивность и "
        "поддерживать конструктивный диалог."
    ),
    6: (
        "Раздел связывает ЭИ с межкультурной коммуникацией. Модель Хофстеде дает "
        "измерения культурных различий, а Холл добавляет контекст, время и "
        "пространство как параметры, которые меняют интерпретацию эмоций и сигналов."
    ),
    7: (
        "Раздел описывает поколенческую рамку как контекст для ЭИ: разные когорты "
        "могут по-разному реагировать на обратную связь, авторитет, командность и "
        "конфликт. Важно использовать теорию поколений как эвристику, а не как "
        "жесткую диагностику личности."
    ),
    8: (
        "Раздел сфокусирован на MSCEIT v.2.0 как тесте модели способностей "
        "Майера-Сэловея-Карузо. Пособие Института психологии РАН описывает "
        "теоретические основания, структуру теста, перевод, психометрические "
        "проверки и применение русскоязычной версии."
    ),
    9: (
        "Раздел сопоставляет основные теоретические модели ЭИ: модель способностей, "
        "смешанные модели Гоулмана, Бар-Она, Вайсбаха и Дакса, российские подходы "
        "Люсина, Карпова и Петровской. Центральный вывод источника: единой природы "
        "ЭИ не зафиксировано, поэтому модель нужно выбирать под исследовательскую "
        "задачу."
    ),
    10: (
        "Тонкая нода о практиках развития ЭИ через телесную, спортивную и "
        "творческую активность. В лекционном контексте это прикладной способ "
        "расширять эмоциональную осознанность и регуляцию."
    ),
    11: (
        "Тонкая нода о быстрых техниках управления эмоциями: пауза, заземление и "
        "осознанное переключение внимания. Ее роль в графе - дать короткий "
        "поведенческий мост от теории ЭИ к саморегуляции."
    ),
    12: (
        "Тонкая нода о тесте ЭИ Н. Холла. В графе он связан с диагностикой "
        "эмоциональной осведомленности, управления эмоциями, самомотивации, "
        "эмпатии и распознавания эмоций других людей."
    ),
}


PAGE_NOTES = {
    "Модель ЭИ Гоулмана (5 компонентов)": {
        "summary": "Смешанная модель ЭИ, где способности распознавать и регулировать эмоции объединены с мотивацией, эмпатией и социальными навыками.",
        "evidence": [
            "В лекции 2-3 модель раскрыта через пять компонентов: самосознание, саморегуляция, мотивация, эмпатия и социальные навыки.",
            "В статье Шевыревой и Федосовой модель Гоулмана описана как расширение работ Майера и Сэловея за счет личностных характеристик: настойчивости, энтузиазма, самоконтроля, оптимизма и социальных навыков.",
            "В лекции 04 та же пятерка используется для разговора о межличностных отношениях и многопоколенческих командах.",
        ],
        "sources": ["materials/Лекция02-03 - Пять компонентов ЭИ.md", "materials/osnovnye-teoreticheskie-modeli-emotsionalnogo-intellekta.pdf", "materials/Лекция04 - Поколения и ЭИ.md"],
    },
    "Теория Майера-Сэловея-Карузо (модель способностей)": {
        "summary": "Модель способностей понимает ЭИ как обработку эмоциональной информации: распознавание, использование, понимание и управление эмоциями.",
        "evidence": [
            "Статья Шевыревой и Федосовой фиксирует четыре иерархически связанные компонента, осваиваемые последовательно в онтогенезе.",
            "Пособие по MSCEIT v.2.0 показывает, что эта теория операционализирована в тесте способностей, а не в самоотчете о личностных качествах.",
            "Лекция 01 связывает модель с авторами Джоном Майером, Питером Сэловеем и Дэвидом Карузо, а также с тестами MEIS и MSCEIT.",
        ],
        "sources": ["materials/Лекция01 - Теории 060426.md", "materials/osnovnye-teoreticheskie-modeli-emotsionalnogo-intellekta.pdf", "materials/paper_20108889.pdf"],
    },
    "Модель ЭИ Д. Гоулмана (смешанная)": {
        "summary": "Смешанная модель: ЭИ включает не только эмоциональные способности, но и социальные компетенции, волевые качества и лидерские проявления.",
        "evidence": [
            "Шевырева и Федосова отмечают, что Гоулман рассматривает ЭИ как производную в структуре лидерского интеллекта.",
            "В источниках модель отличают от модели способностей: в нее входят характеристики самосознания, самоконтроля, мотивации и социальных умений.",
        ],
        "sources": ["materials/osnovnye-teoreticheskie-modeli-emotsionalnogo-intellekta.pdf", "materials/Лекция01 - Теории 060426.md"],
    },
    "Эмпатия (социальное сознание)": {
        "summary": "Эмпатия - способность понимать эмоциональное состояние другого человека и учитывать его в коммуникации, конфликте и переговорах.",
        "evidence": [
            "Лекция 2-3 определяет эмпатию как глубокое понимание внутренних переживаний другого и адекватную реакцию на ситуацию.",
            "В статье Зиминой различия по шкале эмпатии связаны с выбором между избеганием и соперничеством в конфликте.",
            "В переговорах эмпатия поддерживает активное слушание и снижает риск реактивных ответов на триггеры.",
        ],
        "sources": ["materials/Лекция02-03 - Пять компонентов ЭИ.md", "materials/vzaimosvyaz-emotsionalnogo-intellekta-i-stiley-povedeniya-v-konflikte.pdf", "materials/Лекция06 в переговороах .md"],
    },
    "6 культурных измерений Хофстеде": {
        "summary": "Шесть измерений Хофстеде задают карту культурных различий, влияющих на ожидания власти, индивидуальности, неопределенности, времени, гендера и самовыражения.",
        "evidence": [
            "Лекция 07 использует измерения PDI, IDV, MAS, UAI, LTO/PRA и IVR как практический язык сравнения культур.",
            "В связке с ЭИ модель помогает не принимать чужие нормы выражения эмоций за личную холодность, агрессию или неискренность.",
        ],
        "sources": ["materials/Лекция07_ЭИ в межкультурных коммуникациях.md"],
    },
    "Теория поколений": {
        "summary": "Теория поколений используется как контекст для различий в ценностях, коммуникации и ожиданиях от работы, лидерства и обратной связи.",
        "evidence": [
            "Лекция 04 связывает поколенческие когорты с управлением многопоколенческими командами и развитием ЭИ.",
            "Граф выделяет Бэби-бумеров, X, Y/миллениалов и Z как отдельные ноды, но применять их нужно осторожно: поколение не заменяет индивидуальную диагностику.",
        ],
        "sources": ["materials/Лекция04 - Поколения и ЭИ.md"],
    },
    "Лекция 05 — ЭИ в лидерстве и при построении рабочих команд": {
        "summary": "Лекция показывает, как ЭИ руководителя и команды влияет на культуру, стресс, психологическую безопасность, обратную связь и производительность.",
        "evidence": [
            "В центре лекции - настроение руководителя, выборочная уязвимость, командные роли, тимбилдинг, FADE и обратная связь SBI.",
            "Нода связывает индивидуальные компоненты ЭИ с организационными практиками: безопасностью, доверием и управлением выгоранием.",
        ],
        "sources": ["materials/Лекция05 - ЭИ в лидерстве и при построении рабочих команд.md"],
    },
    "Лекция 6. ЭИ в переговорах": {
        "summary": "Лекция переводит ЭИ в переговорные навыки: распознавание триггеров, управление тревогой, активное слушание и учет культурного выражения эмоций.",
        "evidence": [
            "ЭИ нужен в переговорах, чтобы удерживать фокус на интересах, а не только на эмоциональной реакции.",
            "Связанные ноды показывают риски высоких ставок, когнитивных искажений и культурных различий.",
        ],
        "sources": ["materials/Лекция06 в переговороах .md"],
    },
    "Статья: Взаимосвязь ЭИ и стилей поведения в конфликте": {
        "summary": "Эмпирическая статья о связи ЭИ, эмоциональных барьеров и стилей поведения в конфликте у студентов 19-21 года.",
        "evidence": [
            "Выборка: 80 студентов, 42 юноши и 38 девушек.",
            "Методы: методика Н. Холла, тест Бойко, опросник Томаса-Килманна, корреляция Спирмена и U-критерий Манна-Уитни.",
            "Ключевые результаты: юноши лучше управляли своими эмоциями; слабое управление своими и чужими эмоциями связано с эмоциональными барьерами; самомотивация связана с компромиссом.",
        ],
        "sources": ["materials/vzaimosvyaz-emotsionalnogo-intellekta-i-stiley-povedeniya-v-konflikte.pdf"],
    },
    "Статья: Основные теоретические модели ЭИ (Шевырёва, Федосова, 2016)": {
        "summary": "Обзорная статья, сопоставляющая модель способностей, смешанные модели и российские подходы к ЭИ.",
        "evidence": [
            "Авторы выделяют два основных вектора: модель способностей Майера-Сэловея-Карузо и смешанные модели Гоулмана, Бар-Она и Вайсбаха.",
            "В статье отдельно описаны Люсин, внутриличностный и межличностный ЭИ, а также метакогнитивная трактовка Карпова и Петровской.",
        ],
        "sources": ["materials/osnovnye-teoreticheskie-modeli-emotsionalnogo-intellekta.pdf"],
    },
}


def slug_to_title(path: Path) -> str:
    return path.stem.replace("_", " ")


def load_graph():
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in graph["nodes"]}
    degree = Counter()
    for link in graph["links"]:
        degree[link["source"]] += 1
        degree[link["target"]] += 1
    by_comm = defaultdict(list)
    for n in graph["nodes"]:
        by_comm[n.get("community")].append(n)
    for items in by_comm.values():
        items.sort(key=lambda n: (-degree[n["id"]], n["label"]))
    return graph, nodes, degree, by_comm


def node_note(label: str, file_type: str) -> str:
    low = label.lower()
    if file_type == "document":
        return "Опорный источник раздела; из него извлечены понятия, кейсы и практики, связанные с этой частью графа."
    if file_type == "paper":
        return "Научный источник; использовать для методологии, выборки, авторской модели и проверяемых выводов."
    if "самосозн" in low:
        return "Фиксирует осознание собственных эмоций, мотивов, целей и влияния на окружающих."
    if "саморег" in low or "самоконт" in low or "управление своими эмоциями" in low:
        return "Фиксирует контроль интенсивности эмоций, внешнего выражения и поведения в трудных ситуациях."
    if "мотивац" in low or "самомотивац" in low:
        return "Фиксирует внутреннюю направленность на цели и способность настраивать себя на решение задач."
    if "эмпат" in low:
        return "Фиксирует понимание эмоционального состояния другого человека и адекватную реакцию в общении."
    if "социальн" in low or "коммуникац" in low or "слушан" in low:
        return "Фиксирует навыки взаимодействия: слушание, отношения, обратную связь и координацию с другими."
    if "конфликт" in low or label in {"Соперничество", "Сотрудничество", "Компромисс", "Избегание", "Приспособление"}:
        return "Фиксирует стиль поведения в конфликте и его связь с эмоциональной регуляцией."
    if "холла" in low or "н. холл" in low:
        return "Фиксирует диагностические шкалы ЭИ: эмоциональную осведомленность, управление эмоциями, самомотивацию, эмпатию и распознавание эмоций других."
    if "барьер" in low or "бойко" in low:
        return "Фиксирует затруднения межличностного общения, возникающие при слабом управлении своими и чужими эмоциями."
    if "хофстеде" in low or any(x in low for x in ["pdi", "idv", "mas", "uai", "lto", "ivr"]):
        return "Фиксирует культурное измерение, влияющее на ожидания, интерпретацию эмоций и норму коммуникации."
    if "холл" in low and "тест" not in low and "методика" not in low:
        return "Фиксирует культурную грамматику: контекст сообщения, время и пространство в коммуникации."
    if "msceit" in low or "meis" in low:
        return "Фиксирует инструмент измерения ЭИ в логике модели способностей."
    if "майер" in low or "сэлов" in low or "каруз" in low:
        return "Фиксирует авторскую линию модели способностей эмоционального интеллекта."
    if "гоулман" in low:
        return "Фиксирует смешанную модель ЭИ и ее связь с лидерством, саморегуляцией и социальными компетенциями."
    if "бар-он" in low or "eq" in low:
        return "Фиксирует смешанную модель ЭИ как набор некогнитивных компетенций успешной адаптации."
    if "люсин" in low:
        return "Фиксирует российскую модель ЭИ как понимание и управление своими и чужими эмоциями."
    if "покол" in low or "бумер" in low or "миллен" in low:
        return "Фиксирует поколенческий контекст различий в ценностях, коммуникации и рабочих ожиданиях."
    if "стресс" in low or "тревог" in low or "выгоран" in low:
        return "Фиксирует эмоциональную нагрузку и способы регуляции в напряженных ситуациях."
    if "довер" in low or "безопас" in low:
        return "Фиксирует условие качественного взаимодействия: возможность говорить открыто без страха наказания."
    if "переговор" in low or "триггер" in low or "предубежд" in low:
        return "Фиксирует переговорный риск или навык, где ЭИ помогает удерживать конструктивность."
    return "Фиксирует локальное понятие графа; раскрывать через источник и соседние связи."


def source_ref(src: str | None) -> str:
    return f"`{src}`" if src else "`source_file` не указан"


def insert_after_intro(text: str, block: str) -> str:
    if "<!-- enriched-node-info:start -->" in text:
        text = re.sub(
            r"\n<!-- enriched-node-info:start -->.*?<!-- enriched-node-info:end -->\n",
            "\n",
            text,
            flags=re.S,
        )
    lines = text.splitlines()
    insert_at = 1
    while insert_at < len(lines) and (
        lines[insert_at].startswith(">") or lines[insert_at].startswith("**Community:**") or lines[insert_at].strip() == ""
    ):
        insert_at += 1
    lines[insert_at:insert_at] = ["", block.rstrip(), ""]
    return "\n".join(lines).rstrip() + "\n"


def enrich_community_page(path: Path, comm_id: int, nodes, degree):
    title = slug_to_title(path)
    summary = COMMUNITY_SUMMARIES.get(comm_id, "Раздел объединяет связанные ноды графа и источники, из которых они извлечены.")
    block = ["<!-- enriched-node-info:start -->", "## Кратко", "", summary, "", "## Информация в нодах", ""]
    for n in nodes:
        block.append(f"### {n['label']}")
        block.append(f"- Тип: `{n.get('file_type', 'concept')}`; связей: {degree[n['id']]}; источник: {source_ref(n.get('source_file'))}.")
        block.append(f"- Содержание ноды: {node_note(n['label'], n.get('file_type', 'concept'))}")
        if n.get("author"):
            block.append(f"- Автор/источник в графе: {n['author']}.")
        block.append("")
    block.append("## Проверка по первоисточникам")
    srcs = sorted({n.get("source_file") for n in nodes if n.get("source_file")})
    for src in srcs:
        block.append(f"- {source_ref(src)}")
    block.append("<!-- enriched-node-info:end -->")
    path.write_text(insert_after_intro(path.read_text(encoding="utf-8"), "\n".join(block)), encoding="utf-8")


def enrich_topic_page(path: Path, title: str, note, related_nodes):
    block = ["<!-- enriched-node-info:start -->", "## Кратко", "", note["summary"], "", "## Основано на первоисточниках", ""]
    for item in note["evidence"]:
        block.append(f"- {item}")
    block.append("")
    block.append("## Источники для проверки")
    for src in note["sources"]:
        block.append(f"- {source_ref(src)}")
    if related_nodes:
        block.append("")
        block.append("## Что держать в соседних нодах")
        seen = set()
        deduped = []
        for n in related_nodes:
            if n["label"] in seen:
                continue
            seen.add(n["label"])
            deduped.append(n)
        for n in deduped[:10]:
            block.append(f"- **{n['label']}**: {node_note(n['label'], n.get('file_type', 'concept'))}")
    block.append("<!-- enriched-node-info:end -->")
    path.write_text(insert_after_intro(path.read_text(encoding="utf-8"), "\n".join(block)), encoding="utf-8")


def enrich_index(graph, by_comm):
    path = WIKI / "index.md"
    text = path.read_text(encoding="utf-8")
    block = [
        "<!-- enriched-node-info:start -->",
        "## Заполненный слой",
        "",
        "Wiki-страницы дополнены содержательными карточками нод на основании локальных первоисточников из `materials/`: лекций, научных статей и методического пособия MSCEIT. Списки связей Graphify сохранены ниже как навигационный слой.",
        "",
        "### Основные источники",
        "- `materials/Лекция01 - Теории 060426.md` — базовые определения, модели ЭИ, эмоции и нейробиологический контекст.",
        "- `materials/Лекция02-03 - Пять компонентов ЭИ.md` — модель Гоулмана и практики развития компонентов.",
        "- `materials/Лекция04 - Поколения и ЭИ.md` — поколения, межличностные отношения и модель Гоулмана в HR-контексте.",
        "- `materials/Лекция05 - ЭИ в лидерстве и при построении рабочих команд.md` — лидерство, команды, культура, стресс и обратная связь.",
        "- `materials/Лекция06 в переговороах .md` — переговоры, триггеры, стресс, активное слушание.",
        "- `materials/Лекция07_ЭИ в межкультурных коммуникациях.md` — Хофстеде, Холл и межкультурная коммуникация.",
        "- `materials/osnovnye-teoreticheskie-modeli-emotsionalnogo-intellekta.pdf` — обзор теоретических моделей ЭИ.",
        "- `materials/vzaimosvyaz-emotsionalnogo-intellekta-i-stiley-povedeniya-v-konflikte.pdf` — эмпирика ЭИ и стилей конфликта.",
        "- `materials/emotsionalnyy-intellekt-i-ego-rol-v-mezhlichnostnyh-otnosheniyah.pdf` — EI в коммуникации, доверии и отношениях.",
        "- `materials/paper_20108889.pdf` — русскоязычная версия MSCEIT v.2.0.",
        "<!-- enriched-node-info:end -->",
    ]
    path.write_text(insert_after_intro(text, "\n".join(block)), encoding="utf-8")


def enrich_graph_json(graph):
    for n in graph["nodes"]:
        n["summary"] = node_note(n["label"], n.get("file_type", "concept"))
        n["primary_sources"] = [n["source_file"]] if n.get("source_file") else []
        n["source_basis"] = "local primary source from materials/"
        if n.get("community") in COMMUNITY_SUMMARIES:
            n["community_summary"] = COMMUNITY_SUMMARIES[n["community"]]
    GRAPH.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def enrich_graph_html(graph):
    if not GRAPH_HTML.exists():
        return
    by_id = {n["id"]: n for n in graph["nodes"]}
    html = GRAPH_HTML.read_text(encoding="utf-8")

    match = re.search(r"const RAW_NODES = (\[.*?\]);\nconst RAW_EDGES =", html, flags=re.S)
    if match:
        raw_nodes = json.loads(match.group(1))
        for n in raw_nodes:
            enriched = by_id.get(n["id"], {})
            n["summary"] = enriched.get("summary", node_note(n.get("label", ""), n.get("file_type", "concept")))
            n["primary_sources"] = enriched.get("primary_sources", [n["source_file"]] if n.get("source_file") else [])
        replacement = "const RAW_NODES = " + json.dumps(raw_nodes, ensure_ascii=False) + ";\nconst RAW_EDGES ="
        html = html[: match.start()] + replacement + html[match.end() :]

    if "_summary: n.summary" not in html:
        html = html.replace(
            "  _source_file: n.source_file, _file_type: n.file_type, _degree: n.degree,\n",
            "  _source_file: n.source_file, _file_type: n.file_type, _degree: n.degree,\n"
            "  _summary: n.summary, _primary_sources: n.primary_sources,\n",
        )
    if "Summary: ${esc(n._summary || '-')}" not in html:
        html = html.replace(
            "    <div class=\"field\">Source: ${esc(n._source_file || '-')}</div>\n"
            "    <div class=\"field\">Degree: ${n._degree}</div>\n",
            "    <div class=\"field\">Source: ${esc(n._source_file || '-')}</div>\n"
            "    <div class=\"field\">Summary: ${esc(n._summary || '-')}</div>\n"
            "    <div class=\"field\">Primary sources: ${esc((n._primary_sources || []).join(', ') || '-')}</div>\n"
            "    <div class=\"field\">Degree: ${n._degree}</div>\n",
        )
    GRAPH_HTML.write_text(html, encoding="utf-8")


def main():
    graph, nodes_by_id, degree, by_comm = load_graph()
    enrich_graph_json(graph)

    # Community pages are named by their visible labels in the generated wiki.
    community_title_to_id = {
        "ЭИ в лидерстве и командах": 0,
        "Компоненты ЭИ и практики саморегуляции": 1,
        "ЭИ и стили поведения в конфликте": 2,
        "ЭИ в межличностных отношениях": 3,
        "Модели ЭИ и нейробиология эмоций": 4,
        "ЭИ в переговорах": 5,
        "ЭИ в межкультурной коммуникации": 6,
        "Теория поколений и ЭИ": 7,
        "Модель способностей и тест MSCEIT": 8,
        "Теоретические модели ЭИ (обзор)": 9,
        "Спорт и творчество для развития ЭИ": 10,
        "Упражнения управления эмоциями": 11,
        "Тест ЭИ Н. Холла": 12,
    }

    label_to_nodes = defaultdict(list)
    for n in graph["nodes"]:
        label_to_nodes[n["label"]].append(n)

    filename_title_aliases = {
        "Статья- Основные теоретические модели ЭИ (Шевырёва, Федосова, 2016)": "Статья: Основные теоретические модели ЭИ (Шевырёва, Федосова, 2016)",
        "Статья- Взаимосвязь ЭИ и стилей поведения в конфликте": "Статья: Взаимосвязь ЭИ и стилей поведения в конфликте",
    }

    for path in WIKI.glob("*.md"):
        if path.name == "index.md":
            continue
        title = slug_to_title(path)
        title = filename_title_aliases.get(title, title)
        if title in community_title_to_id:
            cid = community_title_to_id[title]
            enrich_community_page(path, cid, by_comm[cid], degree)
        elif title in PAGE_NOTES:
            related = []
            for link in graph["links"]:
                for n in label_to_nodes.get(title, []):
                    if link["source"] == n["id"]:
                        related.append(nodes_by_id[link["target"]])
                    elif link["target"] == n["id"]:
                        related.append(nodes_by_id[link["source"]])
            enrich_topic_page(path, title, PAGE_NOTES[title], related)

    enrich_index(graph, by_comm)
    enrich_graph_html(graph)


if __name__ == "__main__":
    main()
