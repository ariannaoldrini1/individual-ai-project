"""Run the aggregate ratings tool using a project JSON config."""

import argparse
from pathlib import Path
import sys

from ratings_tool.analysis import analyze
from ratings_tool.inputs import AnalysisError, Audit, load_ratings, project_path, read_config
from ratings_tool.interaction import analyze_interactions
from ratings_tool.outputs import write_outputs
from ratings_tool.plot_data import build_plot_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="JSON config path within the project")
    parser.add_argument("--results-artifacts", action="store_true",
                        help="Save the redesigned app's plot data in a fresh run folder")
    args = parser.parse_args()
    try:
        config_path = project_path(args.config)
        config, config_hash, source, out = read_config(config_path)
        if args.results_artifacts and out.exists():
            raise AnalysisError("Choose a fresh run folder for the additional plot data.")
        audit = Audit()
        frame, input_hash = load_ratings(source, config, audit)
        summaries, frames = analyze(frame, config, audit)
        frames.update(analyze_interactions(summaries, config, audit))
        extra = (build_plot_data(frame, frames["descriptives.csv"], frames["regressions.csv"], config)
                 if args.results_artifacts else None)
        write_outputs(out, summaries, frames, audit, config, config_hash, input_hash,
                      config_path, source, Path(__file__).resolve(), extra=extra)
    except AnalysisError as error:
        print(f"Ratings analysis stopped. {error}", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"Ratings analysis stopped. Unexpected {type(error).__name__} while running "
              "the analysis or saving artifacts.", file=sys.stderr)
        return 1
    print("Ratings analysis completed. Aggregate artifacts and manifest saved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
