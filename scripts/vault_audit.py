#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, DefaultDict, Iterable


DEFAULT_EXCLUDES = {
    ".git",
    ".obsidian",
    "Attachments",
    "node_modules",
    ".trash",
    ".DS_Store",
}


WIKILINK_RE = re.compile(r"(!?)\[\[([^\]]+)\]\]")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def _is_excluded_path(path: Path, vault_root: Path, exclude_names: set[str]) -> bool:
    try:
        relative = path.relative_to(vault_root)
    except ValueError:
        return True
    return any(part in exclude_names for part in relative.parts)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        return {}, text

    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text

    raw_yaml = text[4:end]
    body = text[end + 5 :]
    return _parse_minimal_frontmatter(raw_yaml), body


def _parse_minimal_frontmatter(raw_yaml: str) -> dict[str, Any]:
    """
    Minimal YAML parser for common Obsidian frontmatter fields.
    Supports:
      - key: value (single-line scalar)
      - key:
          - item
          - item
    Only used for `aliases` (and a few scalars) to improve link resolution.
    """
    data: dict[str, Any] = {}
    lines = raw_yaml.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line or line.lstrip().startswith("#"):
            i += 1
            continue

        if ":" not in line:
            i += 1
            continue

        key, rest = line.split(":", 1)
        key = key.strip()
        rest = rest.strip()

        if rest:
            if rest.startswith("[") and rest.endswith("]"):
                inner = rest[1:-1].strip()
                if not inner:
                    data[key] = []
                else:
                    parts = [p.strip().strip('"').strip("'") for p in inner.split(",")]
                    data[key] = [p for p in parts if p]
                i += 1
                continue

            value = rest.strip().strip('"').strip("'")
            data[key] = value
            i += 1
            continue

        items: list[str] = []
        i += 1
        while i < len(lines):
            item_line = lines[i].rstrip()
            if not item_line.startswith(("  -", "\t-")):
                break
            item = item_line.split("-", 1)[1].strip().strip('"').strip("'")
            if item:
                items.append(item)
            i += 1
        data[key] = items
    return data


def _normalize_link_target(raw: str) -> tuple[str, str | None]:
    """
    Return (target_key, subpath) where:
      - target_key: without alias and without heading/block subpath, without .md
      - subpath: '#Heading' or '^block' (optional)
    """
    raw = raw.strip()
    raw = raw.split("|", 1)[0].strip()

    subpath = None
    if "#" in raw:
        raw, frag = raw.split("#", 1)
        subpath = f"#{frag}" if frag else None

    lowered = raw.lower()
    if lowered.endswith(".md"):
        raw = raw[:-3]
    elif "." in raw:
        # Treat other extensions as non-note targets (attachments, PDFs, etc.).
        # This audit focuses on Markdown note graph health.
        return "", subpath

    raw = raw.strip()
    return raw, subpath


def _strip_md_extension(path: str) -> str:
    return path[:-3] if path.lower().endswith(".md") else path


@dataclass(frozen=True)
class LinkRef:
    kind: str  # wikilink | embed | md
    raw: str
    target: str
    subpath: str | None


@dataclass
class NoteInfo:
    path: str
    basename: str
    aliases: list[str]
    out_links: list[LinkRef]


def _extract_links(text: str) -> list[LinkRef]:
    links: list[LinkRef] = []

    for bang, inner in WIKILINK_RE.findall(text):
        target, subpath = _normalize_link_target(inner)
        if not target:
            continue
        links.append(
            LinkRef(
                kind="embed" if bang else "wikilink",
                raw=f"{bang}[[{inner}]]",
                target=target,
                subpath=subpath,
            )
        )

    for href in MD_LINK_RE.findall(text):
        href = href.strip()
        if not href or "://" in href:
            continue
        href = href.replace("%20", " ")
        href = href.split("#", 1)[0].strip()
        if not href:
            continue
        if href.lower().endswith(".md"):
            links.append(LinkRef(kind="md", raw=href, target=_strip_md_extension(href), subpath=None))

    return links


def _iter_markdown_files(vault_root: Path, exclude_names: set[str]) -> Iterable[Path]:
    for path in vault_root.rglob("*.md"):
        if _is_excluded_path(path, vault_root, exclude_names):
            continue
        if path.is_file():
            yield path


def _key_variants(relative_path_no_ext: str) -> set[str]:
    rel = relative_path_no_ext.replace("\\", "/").strip("/")
    base = Path(rel).name
    return {rel, base}


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_md(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def audit_vault(vault_root: Path, exclude_names: set[str]) -> dict[str, Any]:
    notes: dict[str, NoteInfo] = {}

    key_to_paths: DefaultDict[str, list[str]] = defaultdict(list)
    alias_to_paths: DefaultDict[str, list[str]] = defaultdict(list)

    for md_path in _iter_markdown_files(vault_root, exclude_names):
        rel = md_path.relative_to(vault_root).as_posix()
        rel_no_ext = rel[:-3] if rel.lower().endswith(".md") else rel
        basename = md_path.stem

        text = _read_text(md_path)
        frontmatter, body = _split_frontmatter(text)
        aliases_raw = frontmatter.get("aliases", [])
        if isinstance(aliases_raw, str):
            aliases = [aliases_raw] if aliases_raw else []
        elif isinstance(aliases_raw, list):
            aliases = [a for a in aliases_raw if isinstance(a, str) and a.strip()]
        else:
            aliases = []

        out_links = _extract_links(body)

        notes[rel] = NoteInfo(path=rel, basename=basename, aliases=aliases, out_links=out_links)

        for key in _key_variants(rel_no_ext):
            key_to_paths[key].append(rel)
        for alias in aliases:
            alias_to_paths[alias].append(rel)

    inlinks: DefaultDict[str, set[str]] = defaultdict(set)
    outlinks: DefaultDict[str, set[str]] = defaultdict(set)

    broken_links: list[dict[str, Any]] = []
    ambiguous_links: list[dict[str, Any]] = []

    def resolve_target(target_key: str) -> tuple[str | None, list[str]]:
        candidates = key_to_paths.get(target_key, [])
        if not candidates and "/" not in target_key:
            candidates = key_to_paths.get(target_key, [])
        if not candidates:
            candidates = alias_to_paths.get(target_key, [])
        if not candidates:
            return None, []
        if len(candidates) == 1:
            return candidates[0], candidates
        return None, candidates

    for source_rel, note in notes.items():
        for link in note.out_links:
            resolved, candidates = resolve_target(link.target)
            if resolved is None and candidates:
                ambiguous_links.append(
                    {
                        "source": source_rel,
                        "raw": link.raw,
                        "target": link.target,
                        "candidates": sorted(candidates),
                    }
                )
                continue
            if resolved is None:
                broken_links.append(
                    {
                        "source": source_rel,
                        "raw": link.raw,
                        "target": link.target,
                    }
                )
                continue
            outlinks[source_rel].add(resolved)
            inlinks[resolved].add(source_rel)

    duplicates = {k: sorted(v) for k, v in key_to_paths.items() if "/" not in k and len(v) > 1}
    orphans = sorted([p for p in notes.keys() if len(inlinks.get(p, set())) == 0])

    folder_counts: Counter[str] = Counter()
    for rel in notes.keys():
        folder = str(Path(rel).parent).replace("\\", "/")
        folder_counts[folder] += 1

    top_in = sorted(((p, len(srcs)) for p, srcs in inlinks.items()), key=lambda x: x[1], reverse=True)
    top_out = sorted(((p, len(tgts)) for p, tgts in outlinks.items()), key=lambda x: x[1], reverse=True)

    return {
        "vault_root": str(vault_root),
        "note_count": len(notes),
        "link_edge_count": sum(len(v) for v in outlinks.values()),
        "broken_link_count": len(broken_links),
        "ambiguous_link_count": len(ambiguous_links),
        "orphan_count": len(orphans),
        "duplicates_count": len(duplicates),
        "folder_counts": dict(folder_counts.most_common()),
        "top_inlinks": top_in[:50],
        "top_outlinks": top_out[:50],
        "orphans": orphans[:500],
        "broken_links": broken_links[:1000],
        "ambiguous_links": ambiguous_links[:1000],
        "duplicates": dict(list(duplicates.items())[:500]),
        "notes": {
            p: {
                "basename": n.basename,
                "aliases": n.aliases,
                "out_link_targets": [lr.target for lr in n.out_links],
            }
            for p, n in notes.items()
        },
        "edges": [{"from": src, "to": dst} for src, tgts in outlinks.items() for dst in sorted(tgts)],
    }


def render_markdown_report(audit: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Obsidian Vault Audit")
    lines.append("")
    lines.append(f"- Vault: `{audit['vault_root']}`")
    lines.append(f"- Notes: **{audit['note_count']}**")
    lines.append(f"- Edges (resolved links): **{audit['link_edge_count']}**")
    lines.append(f"- Broken links: **{audit['broken_link_count']}**")
    lines.append(f"- Ambiguous links: **{audit['ambiguous_link_count']}**")
    lines.append(f"- Orphans (no inlinks): **{audit['orphan_count']}**")
    lines.append(f"- Duplicate basenames: **{audit['duplicates_count']}**")
    lines.append("")

    lines.append("## Top hubs (inlinks)")
    for path, count in audit.get("top_inlinks", [])[:20]:
        lines.append(f"- {count:>3} ← `{path}`")
    lines.append("")

    lines.append("## Top hubs (outlinks)")
    for path, count in audit.get("top_outlinks", [])[:20]:
        lines.append(f"- {count:>3} → `{path}`")
    lines.append("")

    lines.append("## Largest folders")
    for folder, count in list(audit.get("folder_counts", {}).items())[:20]:
        display = folder if folder != "." else "(root)"
        lines.append(f"- {count:>4}  `{display}/`")
    lines.append("")

    lines.append("## Orphans (sample)")
    for path in audit.get("orphans", [])[:50]:
        lines.append(f"- `{path}`")
    lines.append("")

    lines.append("## Broken links (sample)")
    for item in audit.get("broken_links", [])[:50]:
        lines.append(f"- `{item['source']}` → `{item['target']}` (raw: `{item['raw']}`)")
    lines.append("")

    lines.append("## Ambiguous links (sample)")
    for item in audit.get("ambiguous_links", [])[:30]:
        candidates = ", ".join(f"`{c}`" for c in item.get("candidates", [])[:5])
        suffix = " ..." if len(item.get("candidates", [])) > 5 else ""
        lines.append(f"- `{item['source']}` → `{item['target']}` candidates: {candidates}{suffix}")
    lines.append("")

    lines.append("## Duplicate basenames (sample)")
    shown = 0
    for base, candidates in audit.get("duplicates", {}).items():
        if shown >= 30:
            break
        candidates_str = ", ".join(f"`{c}`" for c in candidates[:5])
        suffix = " ..." if len(candidates) > 5 else ""
        lines.append(f"- `{base}`: {candidates_str}{suffix}")
        shown += 1

    lines.append("")
    lines.append("## Next actions (recommended order)")
    lines.append("- Resolve high-volume broken/ambiguous targets first (rename/merge/disambiguate).")
    lines.append("- Attach orphans to 1–2 relevant MOCs (create MOCs if missing).")
    lines.append("- Add a small, curated `## See also` section to hubs and foundational notes.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit an Obsidian vault for links, orphans, and naming conflicts.")
    parser.add_argument("--vault", required=True, help="Path to vault root")
    parser.add_argument("--out-md", default=None, help="Write Markdown report to this path")
    parser.add_argument("--out-json", default=None, help="Write JSON report to this path")
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Directory or file names to exclude (repeatable)",
    )
    args = parser.parse_args()

    vault_root = Path(os.path.expanduser(args.vault)).resolve()
    exclude_names = set(DEFAULT_EXCLUDES) | set(args.exclude)

    audit = audit_vault(vault_root, exclude_names)

    if args.out_json:
        _write_json(Path(args.out_json), audit)

    report = render_markdown_report(audit)
    if args.out_md:
        _write_md(Path(args.out_md), report)
    else:
        print(report)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
