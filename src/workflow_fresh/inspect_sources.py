"""Verify provenance and print aggregate schema and coverage diagnostics."""

import hashlib
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/source/creative-story-gen"


def verify_sources():
    entries = json.loads((SOURCE / "manifest.json").read_text())["files"]
    if len(entries) != 5:
        raise ValueError("Expected five source files in manifest")
    for entry in entries:
        path = SOURCE / entry["path"]
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != entry["sha256"]:
            raise ValueError(f"Hash mismatch for {path.name}")
        print(f"SHA-256 verified: {path.name}")


def load(name, columns):
    return pd.read_csv(
        SOURCE / "human_eval" / name, usecols=columns, dtype=str,
        keep_default_na=False,
    )


if __name__ == "__main__":
    verify_sources()
    rating_columns = ["eval_id", "user_id", "story_id", "creativity"]
    for name, extra in [
        ("raw_expert_data.csv", ["status"]),
        ("filtered_non_expert_data.csv", ["story_ext_id", "story_author", "control_story"]),
    ]:
        data = load(name, rating_columns + extra)
        print(name, "rows", len(data))
        for column in ["creativity"] + [col for col in extra if col not in {"story_ext_id"}]:
            print(column, data[column].value_counts().sort_index().to_dict())
        print("Unique raters", data.user_id.nunique())
        print("Repeated evaluation IDs", int(data.eval_id.duplicated().sum()))
        print("Repeated internal rater-story keys", int(data.duplicated(["user_id", "story_id"]).sum()))
        print("Blank rater or story keys", int((data[["user_id", "story_id"]] == "").any(axis=1).sum()))
    stories = load("story_id_data.csv", ["story_id", "story_ext_id", "story_author"])
    print("Story map rows", len(stories))
    print("Author counts", stories.story_author.value_counts().sort_index().to_dict())
    print("Repeated internal and external keys", int(stories.story_id.duplicated().sum()),
          int(stories.story_ext_id.duplicated().sum()))
    metrics = load("autometric_data.csv", ["story_ext_id"])
    print("Metric rows", len(metrics), "unique external keys", metrics.story_ext_id.nunique())
