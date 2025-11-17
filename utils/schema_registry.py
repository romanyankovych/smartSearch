"""
Schema registry loader.

Loads metadata about each database table from YAML so both the parser and SQL
builder can stay in sync with the actual database schema.
"""

from __future__ import annotations

import functools
import os
from typing import Any, Dict, List, Optional

import yaml


class SchemaRegistry:
    """Access schema metadata shared across the system."""

    def __init__(self, config_path: str = "config/schema_registry.yaml") -> None:
        self.config_path = config_path
        self._data = self._load_yaml(config_path)

    @staticmethod
    def _load_yaml(path: str) -> Dict[str, Any]:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Schema registry not found at {path}")
        with open(path, "r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}

    @functools.lru_cache(maxsize=None)
    def get_table(self, table_name: str) -> Dict[str, Any]:
        """Return schema definition for a table (case-insensitive lookup)."""
        tables = self._data.get("tables", {})
        table = tables.get(table_name) or tables.get(table_name.lower())
        if table:
            return table
        # attempt to find by lowercase key
        lowered_map = {key.lower(): value for key, value in tables.items()}
        return lowered_map.get(table_name.lower(), {})

    def list_tables(self) -> List[str]:
        return sorted(self._data.get("tables", {}).keys())

    @functools.lru_cache(maxsize=512)
    def geo_code_for(self, location: str) -> Optional[str]:
        """Resolve human-readable location to ISO code."""
        if not location:
            return None
        clean = location.strip()
        aliases = self._data.get("geo_aliases", {})
        # direct match
        if clean in aliases:
            return aliases[clean]
        # case-insensitive match
        lowered = {k.lower(): v for k, v in aliases.items()}
        return lowered.get(clean.lower())

    def available_fields(self, table_name: str) -> List[str]:
        table = self.get_table(table_name)
        return list((table.get("columns") or {}).keys())

    def extraction_prompts(self, table_name: str) -> Dict[str, Dict[str, Any]]:
        table = self.get_table(table_name)
        return table.get("extraction_fields", {}) or {}

    def default_timestamp_column(self, table_name: str) -> Optional[str]:
        table = self.get_table(table_name)
        return table.get("default_timestamp")

    def indexed_columns(self, table_name: str) -> List[str]:
        table = self.get_table(table_name)
        return table.get("indexed_columns", []) or []


# shared singleton loader
@functools.lru_cache(maxsize=1)
def get_schema_registry() -> SchemaRegistry:
    return SchemaRegistry()

