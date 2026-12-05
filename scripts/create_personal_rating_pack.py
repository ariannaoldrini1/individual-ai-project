"""Create a blinded random 15-story pack and a separate post-rating key.

Uses only verified local sources. No source text, IDs, ratings, guesses, origin
counts, or key contents are printed. Existing files are never overwritten.
Additional user-provided seen IDs can be supplied with repeated --exclude flags.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/source/creative-story-gen"
PACK = ROOT / "data/derived/personal_rating_pack.md"
KEY = ROOT / "verification/personal_rating_key.csv"
CUES = {
    "stamp-letter-send": ("stamp", "letter", "send"),
    "gloom-payment-exist": ("gloom", "payment", "exist"),
    "petrol-diesel-pump": ("petrol", "diesel", "pump"),
    "organ-empire-comply": ("organ", "empire", "comply"),
}


def stop(message):
    raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exclude", action="append", default=[])
    args = parser.parse_args()
    if PACK.exists() or KEY.exists():
        stop("a destination already exists; no files created")
    # Capture the aggregate audit to avoid exposing origin counts in this task.
    audit = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(ROOT / "scripts/audit_source_pool.py")],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    if audit.returncode != 0:
        stop("source-pool audit did not pass; no pack created")
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    verified = {}
    for entry in manifest["files"]:
        raw = (SOURCE / entry["path"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            stop("source checksum mismatch; no pack created")
        verified[Path(entry["path"]).name] = raw
    tables = {}
    wanted = {
        "filtered_non_expert_data.csv": ("story_ext_id", "story_id", "story_item_id"),
        "autometric_data.csv": ("story_ext_id",),
        "story_data.csv": ("story_ext_id", "story_item_id", "story_text"),
        "story_id_data.csv": ("story_id", "story_ext_id", "story_item_id"),
    }
    for name, fields in wanted.items():
        reader = csv.DictReader(io.StringIO(verified[name].decode("utf-8-sig"), newline=""))
        if not set(fields).issubset(reader.fieldnames or []):
            stop("required ID, text, or cue column unavailable; no pack created")
        tables[name] = [{field: row[field] for field in fields} for row in reader]
    filtered = tables["filtered_non_expert_data.csv"]
    metrics = tables["autometric_data.csv"]
    pool = {r["story_ext_id"] for r in filtered} & {r["story_ext_id"] for r in metrics}
    if len(pool) != 273:
        stop("source-pool size differs; no pack created")
    stories = {r["story_ext_id"]: r for r in tables["story_data.csv"]}
    if len(stories) != len(tables["story_data.csv"]):
        stop("duplicate source story IDs; no pack created")
    for sid in pool:
        if sid not in stories or stories[sid]["story_item_id"] not in CUES:
            stop("cue words cannot be identified unambiguously; no pack created")
        if not stories[sid]["story_text"].strip():
            stop("missing story text; no pack created")
    for name in ("filtered_non_expert_data.csv", "story_id_data.csv"):
        if any(r["story_item_id"] != stories[r["story_ext_id"]]["story_item_id"]
               for r in tables[name] if r["story_ext_id"] in pool):
            stop("source cue mappings disagree; no pack created")
    print("PASS source checksums and aggregate audit verified")
    print("PASS unambiguous cue mappings for all 273 pool stories")
    excluded = {"73d9ee812266", *args.exclude}
    eligible = sorted(pool - excluded)
    print(f"PASS seen-ID exclusion: stories {len(pool)} -> {len(eligible)}; reason=user-provided previously seen IDs")
    if len(eligible) < 15:
        stop("fewer than 15 eligible stories; no pack created")
    # Uniform sampling without replacement; sample order randomly assigns labels.
    chosen = random.SystemRandom().sample(eligible, 15)
    labels = [f"P{i:02d}" for i in range(1, 16)]
    pack_parts = [
        "# Personal creativity rating pack\n\n",
        "Rate each story using the creativity rubric. Enter one whole number from 1 to 5 in each blank field. Complete these ratings before viewing any scores.\n\n",
    ]
    for label, sid in zip(labels, chosen):
        row = stories[sid]
        words = ", ".join(CUES[row["story_item_id"]])
        text = row["story_text"]
        fence_length = max([3] + [len(m.group()) + 1 for m in re.finditer(r"`+", text)])
        fence = "`" * fence_length
        pack_parts.append(f"## {label}\n\nCue words: {words}\n\n{fence}text\n{text}\n{fence}\n\nRating (1-5): ____\n\n")
    pack_text = "".join(pack_parts)
    if len(chosen) != len(set(chosen)) or set(chosen) & excluded:
        stop("sample validation failed; no pack created")
    if pack_text.count("Rating (1-5): ____") != 15:
        stop("blank-field validation failed; no pack created")
    if any(sid in pack_text for sid in stories):
        stop("a source story ID occurs in the proposed pack; no pack created")
    key_buffer = io.StringIO(newline="")
    writer = csv.writer(key_buffer, lineterminator="\n")
    writer.writerow(["pack_label", "story_ext_id"])
    writer.writerows(zip(labels, chosen))
    key_text = key_buffer.getvalue()
    parsed_key = list(csv.DictReader(io.StringIO(key_text)))
    if len(parsed_key) != 15 or [r["pack_label"] for r in parsed_key] != labels:
        stop("key validation failed; no pack created")
    outputs = {PACK: pack_text.encode("utf-8"), KEY: key_text.encode("utf-8")}
    # All content validation precedes creation. Exclusive creation prevents overwrites.
    for path in outputs:
        if path.exists():
            stop("a destination appeared during preparation; refusing to overwrite")
        path.parent.mkdir(parents=True, exist_ok=True)
    for path, content in outputs.items():
        with path.open("xb") as handle:
            handle.write(content)
        if path.read_bytes() != content:
            stop("saved-byte verification failed")
    print(f"PASS random selection without replacement: eligible stories {len(eligible)} -> 15 selected")
    print("PASS pack: P01-P15, cue words, source story text, and 15 blank 1-5 fields only")
    print("PASS separate key: 15 unique label-to-external-story-ID mappings; contents not displayed")
    print("PASS output bytes verified; no existing files overwritten")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        print("FAIL " + str(error))
        sys.exit(1)
    except Exception as error:
        print(f"FAIL {type(error).__name__}; source contents suppressed")
        sys.exit(1)
