import difflib
import re
from sldb.stores.documents.records.search_record import SearchRecord

_KIND_TERMS = {"stores", "models", "docs", "sections", "fields"}


def search_records(records: list[SearchRecord], term: str, search_in: str, regex: bool = False, fuzzy: bool = False, kinds: set[str] | None = None) -> list[SearchRecord]:
    if term in _KIND_TERMS:
        kind = term[:-1] if term.endswith("s") else term
        return [record for record in records if record.kind == kind]
    if kinds: records = [record for record in records if record.kind in kinds]
    if not term: return records
    return _filter_records(records, term, search_in, regex, fuzzy)


def ranked_search_records(records: list[SearchRecord], term: str, search_in: str, regex: bool = False, fuzzy: bool = False, kinds: set[str] | None = None) -> list[SearchRecord]:
    """`search_records` with a relevance `score` on each match, best first.

    The score (0..1) is the best over the same haystacks the matching uses:
    an exact value scores 1.0; a prefix 0.85; a word-boundary occurrence 0.7;
    any other literal occurrence 0.6 less a tenth scaled by how far in it
    starts. A regex scores by where it matched (full value 1.0, start 0.8,
    elsewhere 0.6, minus the same position tenth); fuzzy scores the
    `difflib` ratio the matcher already requires (a substring scores at
    least 0.75). Ties keep the order the unranked search returned.
    """
    matched = search_records(records, term, search_in, regex, fuzzy, kinds)
    for record in matched:
        record.score = 1.0 if term in _KIND_TERMS or not term else _score_record(record, term, search_in, regex, fuzzy)
    return sorted(matched, key=lambda r: r.score or 0.0, reverse=True)


def _filter_records(records, term, search_in, regex, fuzzy):
    matched = []
    for record in records:
        haystacks = _haystacks(record, search_in)
        if _matches_term(haystacks, term, regex=regex, fuzzy=fuzzy):
            matched.append(record)
    return matched


def _haystacks(record, search_in):
    haystacks: list[str] = []
    if search_in in {"physical", "both"}: haystacks.extend(record.physical)
    if search_in in {"semantic", "both"}:
        haystacks.extend(record.semantic)
        haystacks.extend(record.about or [])
    return [v for v in haystacks if v]


def _score_record(record, term, search_in, regex, fuzzy) -> float:
    return max((_score_value(value, term, regex, fuzzy) for value in _haystacks(record, search_in)), default=0.0)


def _regex_score(value: str, term: str) -> float:
    """El puntaje de un regex: donde matcheó (total 1.0, al inicio 0.8, en otro lado 0.6), menos la décima de posición."""
    match = re.search(term, value)
    if match is None: return 0.0
    base = 1.0 if match.span() == (0, len(value)) else 0.8 if match.start() == 0 else 0.6
    return base - 0.1 * (match.start() / len(value) if value else 0.0)


def _fuzzy_score(value: str, term: str) -> float:
    """El puntaje difuso: el ratio de `difflib`, con piso 0.75 si el término está contenido."""
    ratio = difflib.SequenceMatcher(a=term.lower(), b=value.lower()).ratio()
    return max(ratio, 0.75) if term.lower() in value.lower() else ratio


def _score_value(value: str, term: str, regex: bool, fuzzy: bool) -> float:
    if regex: return _regex_score(value, term)
    if fuzzy: return _fuzzy_score(value, term)
    if value == term: return 1.0
    if value.startswith(term): return 0.85
    if re.search(rf"(?<![A-Za-z0-9_]){re.escape(term)}(?![A-Za-z0-9_])", value): return 0.7
    at = value.find(term)
    return 0.6 - 0.1 * (at / len(value)) if at >= 0 else 0.0


def _matches_term(haystacks: list[str], term: str, regex: bool, fuzzy: bool) -> bool:
    if regex:
        return any(re.search(term, value) is not None for value in haystacks)
    if fuzzy:
        target = term.lower()
        return any(difflib.SequenceMatcher(a=target, b=v.lower()).ratio() >= 0.7 or target in v.lower() for v in haystacks)
    return any(term == value or term in value for value in haystacks)
