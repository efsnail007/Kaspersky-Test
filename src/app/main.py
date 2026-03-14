import argparse
from pathlib import Path

from app.application.use_cases.process_report_file import \
    build_default_use_case
from app.infrastructure.morphology.pymorphy_word_normalizer import \
    PymorphyWordNormalizer


def main() -> None:
    parser = argparse.ArgumentParser(description="Build xlsx report from a text file.")
    parser.add_argument("source", type=Path, help="Path to source text file")
    parser.add_argument("destination", type=Path, help="Path to destination xlsx file")
    args = parser.parse_args()

    use_case = build_default_use_case(normalizer=PymorphyWordNormalizer())
    result = use_case.execute(
        source_path=args.source, destination_path=args.destination
    )
    print(
        "Processed "
        f"{result.aggregation_result.total_lines} lines and "
        f"{len(result.aggregation_result.frequencies)} unique normalized word forms. "
        f"Saved to {result.destination_path}"
    )


if __name__ == "__main__":
    main()
