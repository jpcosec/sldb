from __future__ import annotations
import re
from pathlib import Path

from sldb.store.io import load_store_index
from sldb.store.models import DocSections, SectionContextRecord
from sldb.store.section_sync import process_model_sections
from sldb.store.semantic import RebuildReport, _about_terms
from sldb.store.section_paths import section_path, unique_slug
from sldb.store.source_read import read_source_text
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

def _slugify(text: str) -> str:
    slug = re.sub(r"[^\w]+", "-", text.lower()).strip("-")
    return slug or "section"

_PARSER = None


def _parser():
    """One markdown-it instance for the process: building one per document cost more than parsing it."""
    global _PARSER
    if _PARSER is None:
        from markdown_it import MarkdownIt
        from mdit_py_plugins.front_matter import front_matter_plugin
        _PARSER = MarkdownIt("gfm-like").use(front_matter_plugin)  # as sldb.core.ast: a frontmatter is not a setext heading
    return _PARSER

def _parse_md_nodes(markdown: str):
    from markdown_it.tree import SyntaxTreeNode
    return [{"type": c.type, "tag": c.tag, "content": (c.children[0].content if c.children else c.content) or "", "map": list(c.map) if c.map else None} for c in SyntaxTreeNode(_parser().parse(markdown)).children]

def _build_section(node, stack):
    title = (node.get("content") or "").strip()
    if not title: return None
    level = int(node["tag"][1])
    while stack and stack[-1]["level"] >= level: stack.pop()
    slug, parent = _slugify(title), "/".join(i["slug"] for i in stack)
    m_vals = node.get("map") or [None, None]
    return {"title": title, "slug": slug, "level": level, "path": f"{parent}/{slug}" if parent else slug, "line_start": m_vals[0] + 1 if m_vals[0] is not None else None, "line_end": m_vals[1] + 1 if m_vals[1] is not None else None}

def _extract_sections(markdown: str) -> list[dict]:
    sections, stack = [], []
    for node in _parse_md_nodes(markdown):
        if not re.fullmatch(r"h[1-6]", node.get("tag") or ""): continue
        sec = _build_section(node, stack)
        if sec:
            sec["slug"] = unique_slug(sec["slug"], sec["path"], sections)
            sec["path"] = section_path(stack, sec["slug"])
        if sec: sections.append(sec); stack.append(sec)
    _extend_section_spans(sections, len(markdown.splitlines()))
    return sections


def _extend_section_spans(sections: list[dict], last_line: int) -> None:
    for index, section in enumerate(sections):
        boundary = next((item.get("line_start") for item in sections[index + 1 :] if item["level"] <= section["level"] and item.get("line_start") is not None), None)
        section["line_end"] = boundary - 1 if boundary is not None else last_line

_DOC_SECTIONS = register_process_cache("store.section_rebuild._DOC_SECTIONS", BoundedCache(max_entries=8192), by_project_root=True)  # (path, mtime, size) -> headings


def _file_signature(path: Path) -> tuple:
    try:
        st = path.stat()
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return (0, 0)


def _sections_of(d_path: Path, hash_c: str = "") -> list[dict]:
    key = (str(d_path), hash_c) if hash_c else (str(d_path), *_file_signature(d_path))
    secs = _DOC_SECTIONS.get(key)
    if secs is None:
        secs = _DOC_SECTIONS[key] = _extract_sections(read_source_text(d_path))
    return secs


def _process_doc_sections(doc, d_path, report):
    report.docs_processed += 1
    if not (secs := _sections_of(d_path, doc.hash_c)): report.docs_empty_sections += 1
    tags, records, stack = list(doc.semantic_tags or []), [], []
    for s in secs:
        while stack and stack[-1][0] >= s["level"]: stack.pop()
        b_crumbs = list(stack[-1][1]) if stack else []
        b_crumbs.append(s["title"]); stack.append((s["level"], b_crumbs))
        if s.get("line_start") is None: report.headings_no_map += 1
        records.append(SectionContextRecord(path=s["path"], title=s["title"], breadcrumbs=b_crumbs, about=_about_terms(b_crumbs, tags), semantic_tags=tags, slug=s["slug"], level=s["level"], line_start=s.get("line_start"), line_end=s.get("line_end")))
    return DocSections(doc_name=doc.name, sections=records)


def rebuild_sections_indexes(store_path: Path, project_root: Path, resolve_model_ref, pythonpath: str | None = None, report: RebuildReport | None = None) -> RebuildReport:
    report = report or RebuildReport()
    for m in load_store_index(store_path).models:
        process_model_sections(m, project_root, report, store_path, _process_doc_sections)
    return report
