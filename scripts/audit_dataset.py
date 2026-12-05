"""Aggregate-only raw Parquet audit. No input changes, scoring, or exclusions.
Run: .venv-my-analysis/Scripts/python.exe -B -I -X utf8 scripts/audit_dataset.py
Writes only verification/dataset_audit.txt. Dataset cells never enter output.
"""
import csv
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import sys
import unicodedata
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/source/creative-story-gen'
REPORT = ROOT / 'verification/dataset_audit.txt'
COMMIT = 'e0a187cd9a54c7a7772ace4c655526efd23bacea'
RAW_HASH = '364aed74294510697084bda4e171773d1e42f3e9402f01e051832236c102e65a'
PINS = {
    'filtered_non_expert_data.csv': '540fe26d4aeec8ad8f51570b29a174c01a63356f3aa9e769f523439215c23e82',
    'autometric_data.csv': '8abd33d946f94995ec0fc48700ecb053db234b2caed52e8f643d02fd75b24443',
    'story_data.csv': '2e411f18590e6b32088e65d032b136b0cb52d95eb4a3b4753f65cac87dfc377c',
    'story_id_data.csv': 'ae00d8bbb1f699dd4cef2b9fdc07b33afa43669ededccb6b710f6471832123ce',
    'raw_expert_data.csv': '8de3f86d72808fce9f1f719800189ef6899c54782181d408b5c0386653c3fb6c',
}
DIMENSIONS = ('creativity', 'originality', 'surprise', 'value')
LISTS = [f'{group}_{dim}' for dim in DIMENSIONS for group in ('expert', 'non_expert')]
LISTS += ['expert_author', 'non_expert_author']
EXPECTED = ['id', 'item_id', 'author', 'story'] + LISTS
lines, discrepancies = [], []


def emit(label, value):
    lines.append(f'{label}: {json.dumps(value, ensure_ascii=True, sort_keys=True)}')


def check(label, actual, expected=0):
    ok = actual == expected
    emit(('PASS ' if ok else 'DISCREPANCY ') + label,
         {'observed': actual, 'expected': expected})
    if not ok:
        discrepancies.append(label)
    return ok


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def missing(v):
    return v is None or (isinstance(v, str) and v.strip().casefold() in {'', 'null', 'na', 'nan'}) or (isinstance(v, float) and math.isnan(v))


def numeric(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def canonical(v):
    if missing(v):
        return ('missing',)
    if isinstance(v, list):
        return tuple(canonical(x) for x in v)
    return (type(v).__name__, v)


def duplicate_summary(values):
    counts = Counter(values)
    return {'groups': sum(n > 1 for n in counts.values()),
            'rows_in_groups': sum(n for n in counts.values() if n > 1),
            'excess_rows': sum(n - 1 for n in counts.values() if n > 1)}


def parsed(v):
    if missing(v):
        return ('missing',)
    try:
        number = float(v)
        return ('number', number) if math.isfinite(number) else ('nonfinite',)
    except (ValueError, TypeError, OverflowError):
        return ('invalid',)


def main():
    emit('Audit UTC timestamp', datetime.now(timezone.utc).isoformat())
    emit('Working directory', str(ROOT))
    emit('Command', '& .\\.venv-my-analysis\\Scripts\\python.exe -B -I -X utf8 .\\scripts\\audit_dataset.py')
    emit('Python / PyArrow', [sys.version.split()[0], pa.__version__])
    emit('Scope', '479-row raw release, separate from approved 273-story pool; no human references, sampling, scoring, cleaning, or exclusions')
    emit('Output privacy', 'Aggregate only; no IDs, story text, individual ratings, rater IDs, or authorship guesses')
    raw_path = ROOT / 'data/raw/train-00000-of-00001.parquet'
    paths = [raw_path, SOURCE / 'manifest.json', Path(__file__).resolve(), ROOT / 'plan.md', ROOT / 'data/derived/Personal_ratings_15']
    paths += [SOURCE / 'human_eval' / name for name in PINS]
    before = {p: digest(p) for p in paths}
    for p, sha in before.items():
        emit('SHA-256 ' + p.relative_to(ROOT).as_posix(), sha)
    manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8-sig'))
    valid = check('source repository', manifest.get('repository_url'), 'https://github.com/mismayil/creative-story-gen')
    valid &= check('source commit', manifest.get('commit'), COMMIT)
    entries = manifest.get('files', [])
    valid &= check('manifest file count', len(entries), len(PINS))
    valid &= check('manifest paths', sorted(e.get('path', '') for e in entries), sorted('human_eval/' + n for n in PINS))
    for name, sha in PINS.items():
        valid &= check('pinned bytes ' + name, before[SOURCE / 'human_eval' / name], sha)
        valid &= check('manifest checksum ' + name, [e.get('sha256') for e in entries if e.get('path') == 'human_eval/' + name], [sha])
    valid &= check('raw checksum against recorded inventory (not proof of remote provenance)', before[raw_path], RAW_HASH)
    if not valid:
        raise RuntimeError('unverified input')
    tables = {}
    for name in PINS:
        with (SOURCE / 'human_eval' / name).open(encoding='utf-8-sig', newline='') as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader)
            if not check('duplicate source column names ' + name, len(header) - len(set(header))):
                raise RuntimeError('ambiguous schema')
            rows = list(reader)
            if not check('malformed CSV row widths ' + name, sum(len(r) != len(header) for r in rows)):
                raise RuntimeError('malformed CSV')
            tables[name] = [dict(zip(header, r)) for r in rows]
            emit('source rows ' + name, len(rows))
    table = pq.read_table(raw_path)
    rows = table.to_pylist()
    check('raw row count', len(rows), 479)
    check('raw columns and order', table.column_names, EXPECTED)
    check('duplicate Parquet column names', len(table.column_names) - len(set(table.column_names)))
    emit('Parquet schema (field names/types only)', {f.name: str(f.type) for f in table.schema})
    if set(table.column_names) != set(EXPECTED):
        raise RuntimeError('unexpected schema')
    for name in EXPECTED:
        values = [r[name] for r in rows]
        emit('missingness ' + name, {'null_cells': sum(v is None for v in values),
             'blank_strings': sum(isinstance(v, str) and not v.strip() for v in values),
             'missing_marker_strings': sum(isinstance(v, str) and bool(v.strip()) and missing(v) for v in values)})
        expected_type = pa.list_(pa.string()) if name.endswith('_author') else pa.list_(pa.float64()) if name in LISTS else pa.string()
        check('field type ' + name, table.schema.field(name).type == expected_type, True)
    for name in ('id', 'item_id', 'author', 'story'):
        check('missing scalar ' + name, sum(missing(r[name]) for r in rows))
    for name in ('id', 'item_id'):
        emit('unique values ' + name, len({r[name] for r in rows}))
    check('duplicate raw ID excess rows', duplicate_summary(r['id'] for r in rows)['excess_rows'])
    emit('duplicate complete records', duplicate_summary(tuple(canonical(r[k]) for k in EXPECTED) for r in rows))
    emit('duplicate exact story text', duplicate_summary(r['story'] for r in rows))
    emit('duplicate diagnostic normalized story text', duplicate_summary(' '.join(unicodedata.normalize('NFKC', r['story']).casefold().split()) for r in rows))
    emit('Normalization policy', 'NFKC + casefold + whitespace collapse for duplicate diagnostic only; no stored text changed or rows removed')
    for name in LISTS:
        values = [r[name] for r in rows]
        lists = [v for v in values if isinstance(v, list)]
        emit('list-cell diagnostic selection ' + name, {'rows_before': len(values), 'rows_after': len(lists), 'reason': 'inspect list cells only; count malformed cells separately; retain raw dataset'})
        check('malformed non-list cells ' + name, len(values) - len(lists))
        emit('list lengths ' + name, dict(Counter(map(len, lists))))
        emit('list element missingness ' + name, {'elements': sum(map(len, lists)), 'missing_elements': sum(missing(x) for v in lists for x in v), 'rows_with_missing_elements': sum(any(missing(x) for x in v) for v in lists)})
        check('invalid element types ' + name, sum(not missing(x) and (not isinstance(x, str) if name.endswith('_author') else not isinstance(x, (int, float)) or isinstance(x, bool)) for v in lists for x in v))
        if not name.endswith('_author'):
            check('infinite numeric elements ' + name, sum(isinstance(x, (int, float)) and math.isinf(x) for v in lists for x in v))
    for group in ('expert', 'non_expert'):
        check('within-group list length misalignment ' + group, sum(len({len(r[f'{group}_{d}']) for d in (*DIMENSIONS, 'author')}) != 1 for r in rows))
    emit('stories with both creativity lists nonempty', sum(bool(r['expert_creativity']) and bool(r['non_expert_creativity']) for r in rows))
    source_rows = tables['story_data.csv']
    mapping_rows = tables['story_id_data.csv']
    for name, source in [('story table', source_rows), ('mapping', mapping_rows)]:
        check('duplicate external ID excess rows ' + name, duplicate_summary(r['story_ext_id'] for r in source)['excess_rows'])
        check('missing external IDs ' + name, sum(missing(r['story_ext_id']) for r in source))
    check('duplicate internal mapping ID excess rows', duplicate_summary(r['story_id'] for r in mapping_rows)['excess_rows'])
    source = {r['story_ext_id']: r for r in source_rows}
    mapping = {r['story_id']: r['story_ext_id'] for r in mapping_rows}
    raw = {r['id']: r for r in rows}
    check('raw IDs absent from source', len(raw.keys() - source.keys()))
    check('source IDs absent from raw', len(source.keys() - raw.keys()))
    check('mapping external IDs absent from raw', len(set(mapping.values()) - raw.keys()))
    check('raw IDs absent from mapping', len(raw.keys() - set(mapping.values())))
    matched = [(r, source[r['id']]) for r in rows if r['id'] in source]
    emit('ID-match diagnostic join', {'rows_before': len(rows), 'rows_after': len(matched), 'reason': 'compare matching raw/source IDs; unmatched counts above; no saved merged dataset'})
    for a, b in [('story', 'story_text'), ('item_id', 'story_item_id')]:
        check('exact source mismatch ' + a, sum(r[a] != s[b] for r, s in matched))
    check('binary origin mismatch', sum(('human' if r['author'].casefold() == 'human' else 'ai') != s['story_author'].casefold() for r, s in matched))
    emit('author representation', {'literal_label_differences': sum(r['author'] != s['story_author'] for r, s in matched), 'distinct_raw_labels': len({r['author'] for r in rows}), 'distinct_nonhuman_raw_labels': len({r['author'] for r in rows if r['author'].casefold() != 'human'}), 'human_rows': sum(r['author'].casefold() == 'human' for r in rows)})
    emit('author interpretation', 'Source story table uses binary human/AI labels; raw retains model names. Binary agreement does not verify model identities. No guesses used as origin.')
    for field in ('story_item_id', 'story_author'):
        check('mapping/story-table mismatch ' + field, sum(r['story_ext_id'] not in source or r[field] != source[r['story_ext_id']][field] for r in mapping_rows))
    ne = tables['filtered_non_expert_data.csv']
    auto_ids = {r['story_ext_id'] for r in tables['autometric_data.csv']}
    ne_ids = {r['story_ext_id'] for r in ne}
    pool = ne_ids & auto_ids
    check('approved shared pool IDs', len(pool), 273)
    check('approved pool IDs absent from raw', len(pool - raw.keys()))
    emit('Raw/pool distinction', {'raw_rows': len(rows), 'pool_shared_IDs': len(pool), 'raw_IDs_outside_pool': len(raw.keys() - pool), 'selection_performed': False})
    check('filtered nonexpert ID mapping disagreements', sum(mapping.get(r['story_id']) != r['story_ext_id'] for r in ne))
    for dim in DIMENSIONS:
        groups = defaultdict(Counter)
        for r in ne:
            groups[r['story_ext_id']][parsed(r[dim])] += 1
        failures = sum(bool(values - Counter(parsed(v) for v in raw[sid]['non_expert_' + dim])) for sid, values in groups.items() if sid in raw)
        check('filtered-source ratings not contained in raw multiset, stories: ' + dim, failures)
    experts = tables['raw_expert_data.csv']
    check('raw expert records without ID mapping', sum(r['story_id'] not in mapping for r in experts))
    for variant in ('all source records', 'completed-status diagnostic'):
        selected = experts if variant == 'all source records' else [r for r in experts if r['status'] == 'completed']
        emit('expert diagnostic selection ' + variant, {'rows_before': len(experts), 'rows_after': len(selected), 'reason': 'test release representation; no eligibility or exclusion decision; no source changes'})
        for dim in DIMENSIONS:
            groups = defaultdict(Counter)
            for r in selected:
                groups[mapping.get(r['story_id'])][parsed(r[dim])] += 1
            mismatches = sum(Counter(parsed(v) for v in r['expert_' + dim]) != groups[r['id']] for r in rows)
            if variant == 'all source records':
                check('raw/source expert representation difference, stories / ' + dim, mismatches)
            else:
                emit('expert multiset mismatch stories / ' + variant + ' / ' + dim, mismatches)
            if variant == 'completed-status diagnostic':
                check('expert release vs completed source / ' + dim, mismatches)
    emit('Expert representation interpretation', 'All 1078 source records vs 982 released entries: 96 source records are absent from the release; completed-status comparison is a diagnostic, not an approved exclusion or reconstruction of cleaned experts.')
    emit('Exit-code semantics', '0 means audit completed, not absence of discrepancies; inspect discrepancy labels and limitations. 1 means incomplete audit.')
    emit('Numeric bounds status', 'NOT VERIFIED: five pinned CSVs do not include a rubric defining numeric endpoints. No bounds inferred from observed ratings, list lengths, or authorship guesses. No values invalidated for range.')
    emit('Rubric lookup context', 'https://arxiv.org/html/2411.02316v3 (Story Evaluation by Judges; Table 2). Paper mentions a five-point creativity scale but does not establish endpoints for every released field here. No local pinned rubric available.')
    emit('Limitations', ['raw_non_expert_data.csv absent from pinned manifest: cannot reconcile full raw nonexpert lists or rater identities', 'Filtered nonexpert comparison checks multiset containment, not exact raw-list equality or rating order', 'Expert comparison ignores list order; duplicate numeric values alone do not establish duplicate raters', 'No means/medians, human-reference tables, scoring samples, or AI calls created', 'Local checksum and source matches do not prove remote HuggingFace revision; remote release revision unknown', 'Prior paper/release 480-vs-479 and 60-vs-61 nonhuman-label differences remain unresolved; no exclusions decided'])
    emit('Discrepancy labels', discrepancies)
    emit('Audit completion', 'All implemented diagnostics completed; limitations and discrepancies retained without data changes')
    for p, sha in before.items():
        check('protected bytes unchanged ' + p.relative_to(ROOT).as_posix(), digest(p), sha)
    emit('Final discrepancy count', len(discrepancies))


if __name__ == '__main__':
    status = 0
    try:
        main()
    except Exception as error:
        # Suppress exception messages and tracebacks: they may contain cells.
        emit('AUDIT INCOMPLETE', type(error).__name__)
        status = 1
    REPORT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('Aggregate audit saved to verification/dataset_audit.txt; exit code=' + str(status))
    sys.exit(status)

