"""
Interactive manual tester for natural-language -> SQL flow.

Usage:
    python -m scripts.manual_query_tester --query "bombing Kyiv last week"
    python -m scripts.manual_query_tester           # enters REPL mode
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

from builders.sql_builder import SQLQueryBuilder
from parsers.llm_parser import LLMQueryParserV3

LOG_PATH = Path("query_log.txt")


def dump_json(data: Dict[str, Any]) -> str:
    return json.dumps(data, indent=4, ensure_ascii=False)


def log_record(record: Dict[str, Any]) -> None:
    record = record.copy()
    record["timestamp"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def execute_with_logging(builder: SQLQueryBuilder, parsed: Dict[str, Any]) -> Dict[str, Any]:
    fallback_steps: Iterable[set[str]] = [
        set(),
        {"search_terms"},
        {"search_terms", "event_type", "infrastructure_type", "operator", "carrier"},
        {"search_terms", "event_type", "infrastructure_type", "operator", "carrier", "date"},
        {
            "search_terms",
            "event_type",
            "infrastructure_type",
            "operator",
            "carrier",
            "date",
            "location",
            "country_code",
        },
    ]

    attempts = []
    last_sql = ""
    last_params: list[Any] = []
    last_results: list[Dict[str, Any]] = []

    for step, disabled in enumerate(fallback_steps, start=1):
        start = time.time()
        sql, params, filters = builder._build_query(parsed, disabled)  # type: ignore[attr-defined]
        exec_start = time.time()
        results = builder._execute_query(sql, params)  # type: ignore[attr-defined]
        duration = time.time() - start
        attempts.append(
            {
                "step": step,
                "disabled_filters": sorted(disabled),
                "applied_filters": filters or ["<none>"],
                "params": params,
                "row_count": len(results),
                "duration_sec": round(duration, 3),
            }
        )
        last_sql, last_params, last_results = sql, params, results
        print(f"\n  [EXEC {step}] disabled={sorted(disabled) or '[]'} rows={len(results)} time={duration:.2f}s")
        print(f"    SQL: {sql.strip()}")
        if filters:
            print("    filters:")
            for clause in filters:
                print(f"      - {clause}")
        else:
            print("    filters: <none>")
        if results:
            break

    return {
        "attempts": attempts,
        "sql": last_sql,
        "params": last_params,
        "results": last_results,
    }


def run_single_query(query: str, show_rows: int, parser: LLMQueryParserV3, builder: SQLQueryBuilder) -> None:
    print("=" * 80)
    print(f"Query: {query}")

    stages: Dict[str, Any] = {"query": query}

    parse_start = time.time()
    parsed = parser.parse_query(query)
    parse_duration = time.time() - parse_start

    print(f"\n[PARSE] routed_table={parsed.get('primary_table')} time={parse_duration:.2f}s")
    print("[PARSE] structured params:")
    print(dump_json(parsed))

    exec_info = execute_with_logging(builder, parsed)

    print("\n[SQL]")
    print(exec_info["sql"].strip())
    print(f"Params: {exec_info['params']}")

    results = exec_info["results"]
    if results:
        print(f"\n[RESULT] {len(results)} rows (showing up to {show_rows})")
        for idx, row in enumerate(results[:show_rows], start=1):
            print(f"  Row {idx}: {row}")
    else:
        print("\n[RESULT] no rows")

    log_record(
        {
            "user_query": query,
            "routed_table": parsed.get("primary_table"),
            "parse_time_sec": round(parse_duration, 3),
            "attempts": exec_info["attempts"],
            "row_count": len(results),
            "success": bool(results),
        }
    )


def build_argparser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manual NL->SQL tester with verbose logging.")
    parser.add_argument("-q", "--query", help="Run a single query and exit.")
    parser.add_argument(
        "--show-rows",
        type=int,
        default=5,
        help="How many result rows to print (default: 5).",
    )
    parser.add_argument(
        "--model",
        default="gemma3:4b",
        help="Override LLM model name passed to LLMQueryParserV3.",
    )
    parser.add_argument(
        "--api-url",
        default="http://localhost:11434/api/generate",
        help="Override Ollama API endpoint.",
    )
    return parser


def repl(show_rows: int, parser: LLMQueryParserV3, builder: SQLQueryBuilder) -> None:
    print("Enter queries (blank line to exit).")
    while True:
        try:
            query = input("\n>>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nbye")
            break
        if not query:
            break
        run_single_query(query, show_rows, parser, builder)


def main() -> None:
    args = build_argparser().parse_args()
    parser = LLMQueryParserV3(model=args.model, api_url=args.api_url)
    builder = SQLQueryBuilder()

    if args.query:
        run_single_query(args.query, args.show_rows, parser, builder)
    else:
        repl(args.show_rows, parser, builder)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

