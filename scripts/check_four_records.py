"""Read-only four-record diagnostic; prints aggregates, never story text/ratings.
Run: .venv-my-analysis/Scripts/python.exe -B -I -X utf8 scripts/check_four_records.py
Writes no files. Expected summaries are supplied findings, not final references.
"""
import csv
import hashlib
import math
from pathlib import Path
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/train-00000-of-00001.parquet'
SOURCE = ROOT / 'data/source/creative-story-gen/human_eval'
PINS = {
    RAW: '364aed74294510697084bda4e171773d1e42f3e9402f01e051832236c102e65a',
    SOURCE / 'raw_expert_data.csv': '8de3f86d72808fce9f1f719800189ef6899c54782181d408b5c0386653c3fb6c',
    SOURCE / 'filtered_non_expert_data.csv': '540fe26d4aeec8ad8f51570b29a174c01a63356f3aa9e769f523439215c23e82',
}
EXPECTED = {
    '73d9ee812266': ('AI', (2, 5, 2.5), (5, 21, 4.2)),
    'b65a1a3c906d': ('AI', (3, 8, 8 / 3), (5, 22, 4.4)),
    '088ef61f5efa': ('AI', (2, 4, 2), (0, 0, None)),
    'R_8LtUJwc0nMwsLzG_Q1': ('human', (3, 12, 4), (5, 17, 3.4)),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    before = {p: digest(p) for p in PINS}
    for p, expected in PINS.items():
        assert before[p] == expected, 'Input checksum mismatch; stop'
        print('Verified SHA-256', p.relative_to(ROOT).as_posix(), before[p])
    print('Script SHA-256', digest(Path(__file__)))
    m = pq.ParquetFile(RAW).metadata
    print('Parquet metadata rows:', m.num_rows, 'columns:', m.num_columns,
          'summed row-group rows:', sum(m.row_group(i).num_rows for i in range(m.num_row_groups)))
    rows = pq.read_table(RAW, columns=['id', 'author', 'expert_creativity', 'non_expert_creativity']).to_pylist()
    selected = [r for r in rows if r['id'] in EXPECTED]
    print(f'Spot-check selection: rows {len(rows)} -> {len(selected)}; reason: four requested audit IDs; no scoring sample or saved subset')
    assert len(selected) == 4, 'Expected four records'
    print('id,origin,expert_n,expert_sum,expert_mean,nonexpert_n,nonexpert_sum,nonexpert_mean')
    for sid, (origin_expected, *summaries_expected) in EXPECTED.items():
        matches = [r for r in selected if r['id'] == sid]
        assert len(matches) == 1, 'Expected exactly one record per ID'
        row = matches[0]
        origin = 'human' if row['author'].casefold() == 'human' else 'AI'
        assert origin == origin_expected, 'Origin disagreement'
        output = [sid, origin]
        for field, expected in zip(('expert_creativity', 'non_expert_creativity'), summaries_expected):
            values = row[field]
            assert all(isinstance(v, (int, float)) and math.isfinite(v) for v in values), 'Invalid rating; no silent removal'
            n, total = len(values), math.fsum(values)
            mean = total / n if n else None
            assert n == expected[0] and math.isclose(total, expected[1]), 'Count/sum disagreement'
            assert (mean is None and expected[2] is None) or (mean is not None and expected[2] is not None and math.isclose(mean, expected[2], abs_tol=1e-6)), 'Mean disagreement'
            output.extend([n, total, 'undefined' if mean is None else f'{mean:.6f}'])
        print(','.join(map(str, output)))
    for name in ('raw_expert_data.csv', 'filtered_non_expert_data.csv'):
        with (SOURCE / name).open(encoding='utf-8-sig', newline='') as handle:
            source_rows = list(csv.DictReader(handle))
        numeric, missing, invalid = [], 0, 0
        for row in source_rows:
            value = row['creativity'].strip()
            if value.casefold() in {'', 'null', 'na', 'nan'}:
                missing += 1
                continue
            try:
                number = float(value)
            except ValueError:
                invalid += 1
                continue
            if math.isfinite(number):
                numeric.append(number)
            else:
                invalid += 1
        print(f'CSV numeric diagnostic selection {name}: records {len(source_rows)} -> {len(numeric)}; reason: summarize finite numeric creativity, report missing/invalid separately; no source rows changed')
        print(f'{name}: observed minimum={min(numeric)}, maximum={max(numeric)}, missing={missing}, invalid={invalid}; observed range does not verify human rubric endpoints')
    for p, sha in before.items():
        assert digest(p) == sha, 'Protected input changed'
    print('PASS protected input checksums unchanged')
    print('PASS assistant local check complete; Arianna Parquet comparison and human-origin source check remain pending her review')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('INCOMPLETE CHECK:', type(error).__name__, '(details suppressed)')
        raise SystemExit(1)
