#!/usr/bin/env python3
"""Deterministic evidence-support guardrail for SkillFoundry.

This module intentionally does not fetch URLs and does not call an LLM or an
external API. The active SkillFoundry agent retrieves source text with the
approved tool for its environment, makes a provisional semantic assessment,
and passes that assessment here. This script enforces the parts that should not
be left to model discretion: evidence-quote presence, quote grounding, numeric
specificity, access-state separation, stable result shape, and safe replacement
selection.

The implementation is dependency-free so it can run inside the governed
SkillFoundry Python surface without introducing a new package dependency.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

SCHEMA_VERSION = 1
POLICY_VERSION = "skillfoundry-evidence-support-v1"

VERDICTS = {"SUPPORTED", "PARTIAL", "UNSUPPORTED", "UNREACHABLE", "SYSTEM_ERROR"}
MISMATCH_TYPES = {"number", "date", "causality", "topic", "entity", "none"}
QUALITY_GATE = {
    "SUPPORTED": "PASS",
    "PARTIAL": "REVIEW",
    "UNSUPPORTED": "FAIL",
    "UNREACHABLE": "NOT_VERIFIABLE",
    "SYSTEM_ERROR": "SYSTEM_ERROR",
}
TIER_RANK = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4, "UNKNOWN": 9}

_MD_LINK = re.compile(r"\[([^\]\n]+)\]\(\s*(https?://[^\s)]+)\s*\)", re.IGNORECASE)
_URL = re.compile(r"https?://[^\s<>\])]+", re.IGNORECASE)
_SENTENCE_END = re.compile(r"[.!?。！？](?:\s+|$)|\n{2,}")
_NUMBER = re.compile(r"(?<![\w])[-+]?\d(?:[\d,]*\d)?(?:\.\d+)?%?(?![\w])")
_WORD = re.compile(r"[A-Za-z][A-Za-z0-9_-]{3,}")
_STOPWORDS = {
    "about", "after", "again", "against", "also", "among", "because", "before",
    "between", "could", "from", "have", "into", "more", "most", "only", "other",
    "over", "same", "source", "statement", "than", "that", "their", "there", "these",
    "they", "this", "through", "under", "when", "where", "which", "with", "would",
}


@dataclass(frozen=True)
class CitationClaim:
    id: str
    claim: str
    anchor: str
    source_url: str
    sentence_start: int
    sentence_end: int
    citation_start: int
    citation_end: int


@dataclass
class ValidatedResult:
    schema_version: int
    policy_version: str
    claim: str
    anchor: str
    source: dict[str, Any]
    verdict: str
    confidence: float
    evidence_quote: str | None
    reason: str
    mismatch_type: str
    missing_element: str | None
    access_status: str
    quote_match: str
    quote_verified: bool
    numeric_focus: list[str] = field(default_factory=list)
    numeric_quote: list[str] = field(default_factory=list)
    numeric_match: bool = True
    quality_gate: str = "REVIEW"
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(value: Any) -> str:
    return "" if value is None else str(value)


def _float(value: Any, default: float = 0.0) -> float:
    try:
        return max(0.0, min(1.0, float(value)))
    except (TypeError, ValueError):
        return default


def _normalize_space(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).replace("\u00a0", " ")
    return re.sub(r"\s+", " ", value).strip()


def _normalize_number(token: str) -> str:
    return token.replace(",", "").replace(" ", "")


def number_tokens(value: str) -> list[str]:
    return [_normalize_number(m.group(0)) for m in _NUMBER.finditer(value)]


def quote_match(source_text: str, quote: str | None) -> str:
    """Return exact, normalized-whitespace, or none.

    Normalized-whitespace matching tolerates browser/PDF extraction changing
    line breaks or non-breaking spaces, but deliberately preserves case and
    punctuation. It therefore remains a grounding check rather than fuzzy text
    similarity.
    """

    q = _text(quote).strip()
    if not q:
        return "none"
    if q in source_text:
        return "exact"
    if _normalize_space(q) in _normalize_space(source_text):
        return "normalized-whitespace"
    return "none"


def classify_access(source: Mapping[str, Any]) -> str:
    error = _text(source.get("access_error")).strip().lower()
    if error:
        if any(k in error for k in ("timeout", "timed out")):
            return "timeout"
        if any(k in error for k in ("dns", "name resolution", "getaddrinfo", "network")):
            return "network_error"
        if any(k in error for k in ("provider", "tool", "model", "api", "authentication")):
            return "tool_error"
        return "access_error"

    status_raw = source.get("http_status")
    try:
        status = int(status_raw) if status_raw is not None else None
    except (TypeError, ValueError):
        status = None

    if status in {404, 410}:
        return "not_found"
    if status in {401, 403}:
        return "blocked"
    if status == 429:
        return "rate_limited"
    if status is not None and 500 <= status <= 599:
        return "server_error"
    if status is not None and status >= 400:
        return "http_error"

    text = _text(source.get("text"))
    if not text.strip():
        return "empty"
    return "readable"


def public_web_allowed(classification: str | None) -> bool:
    """Return whether a source may be sent through a public-web retrieval path.

    SkillFoundry source classifications are intentionally conservative here:
    only Public is automatically eligible. Internal/customer material can still
    be verified when its text is supplied through an approved controlled tool;
    this helper merely prevents accidental public-web routing.
    """

    return _text(classification).strip().casefold() == "public"


def _sentence_spans(markdown: str) -> list[tuple[int, int]]:
    # Mask URLs/link syntax before finding sentence boundaries so punctuation
    # inside a URL does not split a claim in the middle.
    masked = list(markdown)
    for match in _MD_LINK.finditer(markdown):
        for i in range(match.start(), match.end()):
            masked[i] = " "
    masked_text = "".join(masked)

    spans: list[tuple[int, int]] = []
    cursor = 0
    for match in _SENTENCE_END.finditer(masked_text):
        end = match.end()
        if markdown[cursor:end].strip():
            spans.append((cursor, end))
        cursor = end
    if cursor < len(markdown) and markdown[cursor:].strip():
        spans.append((cursor, len(markdown)))
    return spans or ([(0, len(markdown))] if markdown.strip() else [])


def _display_sentence(raw: str) -> str:
    raw = _MD_LINK.sub(lambda m: m.group(1), raw)
    raw = re.sub(r"^[\s#>*-]+", "", raw)
    raw = raw.replace("`", "").replace("**", "").replace("__", "")
    return _normalize_space(raw)


def extract_citations(markdown: str) -> list[CitationClaim]:
    """Extract markdown web citations and associate each with its sentence."""

    spans = _sentence_spans(markdown)
    claims: list[CitationClaim] = []
    for match in _MD_LINK.finditer(markdown):
        start = match.start()
        sentence_start, sentence_end = 0, len(markdown)
        for s, e in spans:
            if s <= start < e:
                sentence_start, sentence_end = s, e
                break
        url = match.group(2).rstrip(".,;:!?}")
        anchor = _normalize_space(match.group(1))
        claim_text = _display_sentence(markdown[sentence_start:sentence_end])
        digest = hashlib.sha256(f"{start}|{url}".encode("utf-8")).hexdigest()[:12]
        claims.append(
            CitationClaim(
                id=digest,
                claim=claim_text,
                anchor=anchor,
                source_url=url,
                sentence_start=sentence_start,
                sentence_end=sentence_end,
                citation_start=match.start(),
                citation_end=match.end(),
            )
        )
    return claims


def _focus_text(claim: str, anchor: str, source_url: str = "") -> str:
    anchor = _text(anchor).strip()
    if anchor and anchor != source_url and not _URL.fullmatch(anchor):
        return anchor
    return claim


def validate(payload: Mapping[str, Any]) -> ValidatedResult:
    """Enforce SkillFoundry's evidence-support contract on a provisional verdict."""

    claim = _text(payload.get("claim")).strip()
    anchor = _text(payload.get("anchor")).strip()
    source = dict(payload.get("source") or {})
    assessment = dict(payload.get("assessment") or {})
    source_text = _text(source.get("text"))

    requested = _text(assessment.get("verdict") or "UNSUPPORTED").upper()
    warnings: list[str] = []
    if requested not in VERDICTS:
        warnings.append(f"Unknown provisional verdict {requested!r}; treated as SYSTEM_ERROR.")
        requested = "SYSTEM_ERROR"

    mismatch = _text(assessment.get("mismatch_type") or "none").lower()
    if mismatch not in MISMATCH_TYPES:
        warnings.append(f"Unknown mismatch_type {mismatch!r}; normalized to 'none'.")
        mismatch = "none"

    confidence = _float(assessment.get("confidence"), 0.0)
    evidence_quote = _text(assessment.get("evidence_quote")).strip() or None
    reason = _text(assessment.get("reason")).strip()
    missing = _text(assessment.get("missing_element")).strip() or None
    access = classify_access(source)

    if requested == "SYSTEM_ERROR":
        verdict = "SYSTEM_ERROR"
        quote_kind = "none"
        numeric_focus: list[str] = []
        numeric_quote: list[str] = []
        numeric_ok = True
        if not reason:
            reason = "The verification tool or model failed before a source-support judgement was possible."
    elif access != "readable":
        verdict = "UNREACHABLE"
        quote_kind = "none"
        numeric_focus = number_tokens(_focus_text(claim, anchor, _text(source.get("url"))))
        numeric_quote = number_tokens(evidence_quote or "")
        numeric_ok = True
        confidence = min(confidence or 0.5, 0.75)
        reason = reason or f"The source could not be verified because its access state is {access}."
        warnings.append("Source access failure is kept separate from semantic UNSUPPORTED.")
    else:
        verdict = requested
        quote_kind = quote_match(source_text, evidence_quote)
        numeric_focus = number_tokens(_focus_text(claim, anchor, _text(source.get("url"))))
        numeric_quote = number_tokens(evidence_quote or "")
        numeric_ok = all(token in numeric_quote for token in numeric_focus)

        if verdict == "SUPPORTED" and not evidence_quote:
            verdict = "PARTIAL"
            confidence = min(confidence, 0.5)
            reason = _append_reason(reason, "Downgraded: SUPPORTED requires a supporting quotation.")
            warnings.append("No evidence quote was supplied for SUPPORTED.")
        elif verdict == "SUPPORTED" and quote_kind == "none":
            verdict = "PARTIAL"
            confidence = min(confidence, 0.5)
            reason = _append_reason(reason, "Downgraded: the evidence quotation was not found in the supplied source text.")
            warnings.append("Evidence quote failed deterministic grounding.")
        elif verdict == "SUPPORTED" and numeric_focus and not numeric_ok:
            verdict = "PARTIAL"
            confidence = min(confidence, 0.5)
            mismatch = "number"
            missing_numbers = [n for n in numeric_focus if n not in numeric_quote]
            reason = _append_reason(
                reason,
                "Downgraded: the supporting quotation does not contain all material numbers from the cited span "
                f"({', '.join(missing_numbers)}).",
            )
            warnings.append("Numeric specificity gate failed.")

        if verdict == "SUPPORTED" and quote_kind == "normalized-whitespace":
            confidence = min(confidence, 0.95)
            warnings.append("Quote matched after whitespace normalization; retain source location for review.")

        if verdict in {"PARTIAL", "UNSUPPORTED"} and not missing:
            warnings.append("A concrete missing_element improves targeted source repair.")

    quote_verified = verdict == "SUPPORTED" and quote_kind in {"exact", "normalized-whitespace"}

    return ValidatedResult(
        schema_version=SCHEMA_VERSION,
        policy_version=POLICY_VERSION,
        claim=claim,
        anchor=anchor,
        source=_public_source_metadata(source),
        verdict=verdict,
        confidence=confidence,
        evidence_quote=evidence_quote,
        reason=reason,
        mismatch_type=mismatch,
        missing_element=missing,
        access_status=access,
        quote_match=quote_kind,
        quote_verified=quote_verified,
        numeric_focus=numeric_focus,
        numeric_quote=numeric_quote,
        numeric_match=numeric_ok,
        quality_gate=QUALITY_GATE[verdict],
        warnings=warnings,
    )


def _public_source_metadata(source: Mapping[str, Any]) -> dict[str, Any]:
    """Keep result metadata useful without echoing full source text."""

    allowed = (
        "id", "url", "title", "publisher", "publication_date", "access_date",
        "classification", "source_tier", "http_status", "access_error", "location",
    )
    return {key: source.get(key) for key in allowed if source.get(key) is not None}


def _append_reason(base: str, extra: str) -> str:
    return f"{base.rstrip()} {extra}".strip()


def _keywords(value: str) -> list[str]:
    out: list[str] = []
    for match in _WORD.finditer(value):
        word = match.group(0)
        key = word.casefold()
        if key not in _STOPWORDS and key not in {x.casefold() for x in out}:
            out.append(word)
    return out


def prepare_evidence_window(
    source_text: str,
    claim: str,
    anchor: str = "",
    *,
    max_chars: int = 12_000,
    max_segments: int = 6,
) -> dict[str, Any]:
    """Select high-signal source excerpts before semantic verification.

    This is a token-control aid, not a judgement. It gives strong weight to
    numbers and distinctive terms from the linked span/claim, then preserves
    source order for the selected excerpts. If no signal can be located it
    returns the beginning of the source and explicitly flags the fallback.
    """

    source_text = _text(source_text)
    focus = _focus_text(claim, anchor)
    numbers = number_tokens(focus)
    words = _keywords(focus)

    # Prefer paragraph boundaries, but split very long paragraphs into chunks.
    raw_segments = [s.strip() for s in re.split(r"\n\s*\n+", source_text) if s.strip()]
    segments: list[str] = []
    for segment in raw_segments or [source_text]:
        if len(segment) <= 4_000:
            segments.append(segment)
        else:
            for i in range(0, len(segment), 3_500):
                chunk = segment[i : i + 3_500].strip()
                if chunk:
                    segments.append(chunk)

    scored: list[tuple[int, int, str]] = []
    for index, segment in enumerate(segments):
        normalized = _normalize_space(segment).casefold()
        score = 0
        for token in numbers:
            if token.casefold() in normalized.replace(",", ""):
                score += 12
        for word in words:
            if word.casefold() in normalized:
                score += 2
        if score:
            scored.append((score, index, segment))

    fallback = not scored
    if scored:
        chosen = sorted(scored, key=lambda item: (-item[0], item[1]))[:max_segments]
        chosen = sorted(chosen, key=lambda item: item[1])
        selected_segments = [item[2] for item in chosen]
    else:
        selected_segments = segments[:1]

    parts: list[str] = []
    used = 0
    for segment in selected_segments:
        sep = "\n\n---\n\n" if parts else ""
        room = max_chars - used - len(sep)
        if room <= 0:
            break
        piece = segment[:room]
        parts.append(sep + piece)
        used += len(sep) + len(piece)
        if used >= max_chars:
            break

    window = "".join(parts)
    return {
        "schema_version": SCHEMA_VERSION,
        "policy_version": POLICY_VERSION,
        "claim": claim,
        "anchor": anchor,
        "focus": focus,
        "numbers": numbers,
        "keywords": words,
        "source_chars": len(source_text),
        "window_chars": len(window),
        "truncated": len(window) < len(source_text),
        "fallback_to_source_start": fallback,
        "evidence_window": window,
    }


def select_replacement(candidates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Choose a repaired citation without ever treating PARTIAL as a replacement."""

    supported: list[dict[str, Any]] = []
    partial: list[dict[str, Any]] = []
    for raw in candidates:
        candidate = dict(raw)
        verdict = _text(candidate.get("verdict")).upper()
        quote_ok = bool(candidate.get("quote_verified"))
        if verdict == "SUPPORTED" and quote_ok:
            supported.append(candidate)
        elif verdict == "PARTIAL":
            partial.append(candidate)

    def rank(item: Mapping[str, Any]) -> tuple[int, float]:
        tier = _text(item.get("source_tier") or item.get("source", {}).get("source_tier") or "UNKNOWN").upper()
        return (TIER_RANK.get(tier, 9), -_float(item.get("confidence"), 0.0))

    supported.sort(key=rank)
    partial.sort(key=rank)
    replacement = supported[0] if supported else None
    best_partial = partial[0] if partial else None
    return {
        "schema_version": SCHEMA_VERSION,
        "policy_version": POLICY_VERSION,
        "replacement": replacement,
        "best_partial": best_partial,
        "supported_candidates": len(supported),
        "partial_candidates": len(partial),
        "rule": "Only SUPPORTED candidates with deterministically grounded evidence may replace a citation.",
    }


def _read_json(path: str) -> Any:
    if path == "-":
        return json.load(sys.stdin)
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _write(value: Any, pretty: bool) -> None:
    json.dump(value, sys.stdout, ensure_ascii=False, indent=2 if pretty else None)
    sys.stdout.write("\n")


def _cmd_extract(args: argparse.Namespace) -> int:
    text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
    _write([asdict(c) for c in extract_citations(text)], args.pretty)
    return 0


def _cmd_prepare(args: argparse.Namespace) -> int:
    payload = _read_json(args.input)
    source = dict(payload.get("source") or {})
    result = prepare_evidence_window(
        _text(source.get("text")),
        _text(payload.get("claim")),
        _text(payload.get("anchor")),
        max_chars=args.max_chars,
        max_segments=args.max_segments,
    )
    _write(result, args.pretty)
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    result = validate(_read_json(args.input)).to_dict()
    _write(result, args.pretty)
    return 0 if (not args.strict or result["quality_gate"] == "PASS") else 2


def _cmd_select(args: argparse.Namespace) -> int:
    payload = _read_json(args.input)
    candidates = payload.get("candidates", payload) if isinstance(payload, Mapping) else payload
    if not isinstance(candidates, Sequence) or isinstance(candidates, (str, bytes, bytearray)):
        raise ValueError("replacement input must be a JSON array or an object with a candidates array")
    _write(select_replacement(candidates), args.pretty)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SkillFoundry evidence-support guardrail")
    sub = parser.add_subparsers(dest="command", required=True)

    extract = sub.add_parser("extract", help="Extract markdown web citations")
    extract.add_argument("--file", required=True, help="Markdown file or - for stdin")
    extract.add_argument("--pretty", action="store_true")
    extract.set_defaults(func=_cmd_extract)

    prepare = sub.add_parser("prepare", help="Build a focused evidence window from source text")
    prepare.add_argument("--input", required=True, help="JSON file or - for stdin")
    prepare.add_argument("--max-chars", type=int, default=12_000)
    prepare.add_argument("--max-segments", type=int, default=6)
    prepare.add_argument("--pretty", action="store_true")
    prepare.set_defaults(func=_cmd_prepare)

    validate_cmd = sub.add_parser("validate", help="Enforce evidence-support rules on a provisional assessment")
    validate_cmd.add_argument("--input", required=True, help="JSON file or - for stdin")
    validate_cmd.add_argument("--strict", action="store_true", help="Exit 2 unless the validated quality gate is PASS")
    validate_cmd.add_argument("--pretty", action="store_true")
    validate_cmd.set_defaults(func=_cmd_validate)

    select = sub.add_parser("select-replacement", help="Choose a safe replacement from validated candidates")
    select.add_argument("--input", required=True, help="JSON file or - for stdin")
    select.add_argument("--pretty", action="store_true")
    select.set_defaults(func=_cmd_select)
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        return int(args.func(args))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"source_verifier: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
