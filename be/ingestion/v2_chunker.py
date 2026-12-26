"""Build v2 chunks of legal documents (spec 002 T012, T033; data-model §6).

    chunk_text(text, doc_id=...)        chunks of one text, without metadata
    chunk_document(text, meta=...)      chunks of one text with every field of chunk.schema.json
    python -m ingestion.v2_chunker [--out ingestion_v2_output.json]
                                        chunks of every document of the manifest (contracts/cli.md; see v2_build)

Exit code: 0 all built, 1 some document or manifest/relations line is blocked (the others are written),
2 wrong usage, missing data, a manifest without any line or bad CHUNK_* variable (the old output is left as it was).

Effective dates per chunk (FR-031, R12) and `cross_refs` are not here yet.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from collections import Counter
from collections.abc import Collection
from dataclasses import dataclass, field
from pathlib import Path

from intake.structure import PARSER_VERSION, Parsed, parse_document

from .v2_blocks import Piece
from .v2_split import Embed, Options, split_appendix, split_article, unit_spans

_MARK = re.compile(r"\[\^([^\]\s]+)\]")
_CONTEXT = ("part", "chapter", "chapter_title", "section", "section_title")
_META = ("valid_from", "valid_to", "groups", "domain", "text_source")


@dataclass
class ChunkResult:
    chunks: list[dict]
    warnings: list[dict] = field(default_factory=list)
    nodes: list[dict] = field(default_factory=list)  # of the parsed document, set by chunk_document


def chunk_text(text: str, *, doc_id: str, max_chars: int = 2000, min_chars: int | None = None, embed: Embed | None = None,
               strategy: str = "C", genre: str = "standard") -> list[dict]:
    opts = Options(strategy=strategy, max_chars=max_chars, min_chars=min_chars, embed=embed)
    return build_chunks(text, parse_document(text, genre), doc_id=doc_id, opts=opts).chunks


def chunk_document(text: str, *, meta: dict, opts: Options, genre: str = "standard",
                   footnotes: list[dict] | None = None, images: list[int] | None = None,
                   appendix_of: Collection[str] | None = None) -> ChunkResult:
    """`meta`: doc_id, valid_from, valid_to, groups, domain, text_source, effective_exceptions, accepted_issues.
    `footnotes`, `images`: as in `TextDoc`. `appendix_of`: see `parse_document`. A document with blocking parse errors
    that no person explained gives no chunk (FR-008)."""
    parsed = parse_document(text, genre, images=images or (), appendix_of=appendix_of, accepted=meta.get("accepted_issues") or ())
    if parsed.errors:
        return ChunkResult([], [{"code": "blocked", "detail": e["detail"], "cause": e["code"]} for e in parsed.errors])
    forced = frozenset(loc for e in meta.get("effective_exceptions") or [] for loc in e["locators"])
    result = build_chunks(text, parsed, doc_id=meta["doc_id"], opts=opts, boundaries=forced, footnotes=footnotes)
    for chunk in result.chunks:
        chunk.update({key: meta.get(key) for key in _META})
    result.warnings += parsed.issues
    result.nodes = parsed.nodes
    return result


def build_chunks(text: str, parsed: Parsed, *, doc_id: str, opts: Options,
                 boundaries: frozenset[str] = frozenset(), footnotes: list[dict] | None = None) -> ChunkResult:
    out = ChunkResult([])
    notes = {f["marker"]: f["text"] for f in footnotes or []}
    for node in parsed.nodes:
        if node["level"] == "dieu":
            pieces = [(p, *locate(node, p)) for p in split_article(text, node, opts, boundaries)]
        elif node["level"] == "phu-luc":
            found = split_appendix(text, node, opts)
            pieces = [(p, node["locator"], len(found) > 1, None) for p in found]
        else:
            continue  # the preamble is not a chunk
        count: dict[str, int] = {}
        for piece, loc, partial, parent in pieces:
            count[loc] = count.get(loc, 0) + 1
            chunk_id = f"{doc_id}#{loc}" + (f"~{count[loc]}" if partial else "")
            out.chunks.append(_chunk(text, node, piece, doc_id, chunk_id, parent and f"{doc_id}#{parent}", opts))
            _add_footnotes(out, text[piece.start:piece.end], notes)
            _warn(out, chunk_id, piece, len(pieces), opts)
    return out


def locate(article: dict, piece: Piece) -> tuple[str, bool, str | None]:
    """(locator, is only a part of that unit, locator of the parent unit) for a piece of `article`."""
    if piece.start <= article["char_start"] and piece.end >= article["char_end"]:
        return article["locator"], False, None
    unit, parent = article, None
    while True:
        spans = unit_spans(unit)
        touched = [(k, a, b) for k, a, b in spans if a < piece.end and b > piece.start]
        whole = [k for k, _, _ in touched if piece.start <= k["char_start"] and piece.end >= k["char_end"]]
        if whole and len(whole) == len(touched) and len({k["level"] for k in whole}) == 1:
            first, last = whole[0], whole[-1]
            letter = "k" if first["level"] == "khoan" else "p"
            suffix = "" if first is last else f"-{letter}{_last(last, unit)}"
            return first["locator"] + suffix, False, unit["locator"]
        if len(touched) != 1 or piece.end <= touched[0][0]["char_start"]:
            return unit["locator"], True, parent
        unit, parent = touched[0][0], unit["locator"]


def _last(node: dict, parent: dict) -> str:
    return node["locator"].removeprefix(parent["locator"])[1:]


def _chunk(text: str, node: dict, piece: Piece, doc_id: str, chunk_id: str, parent: str | None, opts: Options) -> dict:
    raw = text[piece.start:piece.end]
    content = _MARK.sub("", f"{piece.header}\n{raw}" if piece.header else raw).strip()
    chunk = {"chunk_id": chunk_id, "doc_id": doc_id, "content": content, "char_start": piece.start, "char_end": piece.end,
             "parent_chunk_id": parent, "has_table": bool(re.search(r"^\s*\|.*\|\s*$", content, re.M)),
             "content_hash": hashlib.sha256(" ".join(content.split()).encode("utf-8")).hexdigest(),
             "parser_version": PARSER_VERSION, "chunk_method": piece.method,
             "segmenter": opts.segmenter if piece.method == "semantic" else None,
             **{key: node[key] for key in _CONTEXT if key in node}}
    if node["level"] == "phu-luc":
        chunk["appendix_title"] = node.get("title") or node["label"]
    else:
        loc = re.fullmatch(r"[^#]+#d(\d+[a-z]*)(?:k(\d+(?:dd|[a-oq-z])?))?(?:p([a-z]{1,2}))?(-.+)?(?:~\d+)?", chunk_id)
        if loc and re.fullmatch(r"\d+(?:dd|[a-z])?", loc[1]):
            chunk["article"] = loc[1]
        if loc and not loc[4]:
            chunk.update({key: value for key, value in (("clause", loc[2]), ("point", loc[3])) if value})
        if node.get("title"):
            chunk["article_title"] = node["title"]
        if node.get("provision_roles"):
            chunk["provision_roles"] = node["provision_roles"]
    return chunk


def _add_footnotes(out: ChunkResult, raw: str, notes: dict[str, str]) -> None:
    chunk = out.chunks[-1]
    marks = list(dict.fromkeys(m[0] for m in _MARK.finditer(raw)))
    found = [{"marker": m, "text": notes[m]} for m in marks if notes.get(m)]
    if found:
        chunk["footnotes"] = found
    out.warnings += [{"code": "footnote_missing", "chunk_id": chunk["chunk_id"], "marker": m} for m in marks if not notes.get(m)]


def _warn(out: ChunkResult, chunk_id: str, piece: Piece, siblings: int, opts: Options) -> None:
    size = piece.end - piece.start
    if piece.warning:
        out.warnings.append({"code": piece.warning, "chunk_id": chunk_id, "size": size})
    if siblings > 1 and size < opts.floor:
        out.warnings.append({"code": "chunk_below_min", "chunk_id": chunk_id, "size": size})


def main(argv: list[str] | None = None) -> int:
    from .v2_build import build  # here: v2_build imports chunk_document from this module

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")  # a broken id must not stop the report
    parser = argparse.ArgumentParser(prog="python -m ingestion.v2_chunker", description="Chia chunk các văn bản đã duyệt.")
    parser.add_argument("--out", type=Path, default=Path("ingestion_v2_output.json"), help="file JSON kết quả")
    args = parser.parse_args(argv)
    try:
        result = build(Options.from_env())
        if not result.documents and not result.blocked_lines:
            raise ValueError("manifest không có văn bản nào")
        _write(args.out, result.chunks)
    except (OSError, ValueError) as error:  # no manifest, bad CHUNK_* value, output not writable
        print(f"Không chạy được: {error}", file=sys.stderr)
        return 2
    _report(result)
    return 1 if result.blocked or result.blocked_lines else 0


def _write(path: Path, chunks: list[dict]) -> None:
    """Same input, same bytes (R9); the old file stays until the new one is complete."""
    data = (json.dumps(chunks, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")
    handle, temp = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def _report(result) -> None:
    def say(line: str) -> None:
        print(line, file=sys.stderr)

    for line in result.blocked_lines:
        record = line.doc_id or line.relation_id or "không rõ mã"
        if len(record) > 60:  # not an identifier: possibly a quote pasted in the wrong place
            record = "mã quá dài"
        say(f"CHẶN {line.file} dòng {line.line} ({record}): {line.reason}")
    for document in result.blocked:
        say(f"CHẶN {document.doc_id}: {document.reason}")
    for document in result.skipped:
        say(f"BỎ QUA {document['doc_id']}: loại {document['doc_type']} chưa chia ở bước này")
    for warning in result.warnings:
        if warning["code"] == "manifest":
            say(f"CẢNH BÁO {warning['detail']}")
    for code, count in sorted(Counter(warning["code"] for warning in result.warnings).items()):
        say(f"CẢNH BÁO {code}: {count}")
    say(f"Tổng: {result.documents} văn bản, {len(result.chunks)} chunk, {len(result.blocked)} văn bản bị chặn, "
        f"{len(result.blocked_lines)} dòng bị chặn, {len(result.skipped)} bỏ qua")


if __name__ == "__main__":
    raise SystemExit(main())
