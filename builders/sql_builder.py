"""
SQL Query Builder Module
Builds and executes safe SQL queries from parsed data using schema metadata.
"""

from __future__ import annotations

import os
import sqlite3
from typing import Any, Dict, List, Tuple, Optional, Protocol, Sequence

from dotenv import load_dotenv
from utils.date_parser import DateParser
from utils.schema_registry import SchemaRegistry, get_schema_registry


load_dotenv()


class DatabaseUnavailableError(RuntimeError):
    """Raised when the configured database backend cannot be reached."""


class DatabaseAdapter(Protocol):
    def execute(self, query: str, params: Sequence[Any]) -> List[Dict]:
        ...


class SQLiteAdapter:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def execute(self, query: str, params: Sequence[Any]) -> List[Dict]:
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in rows]
        except sqlite3.Error as exc:
            raise Exception(f"Database error: {exc}") from exc
        except Exception as exc:
            raise Exception(f"Query execution error: {exc}") from exc


class ClickHouseAdapter:
    def __init__(self) -> None:
        # Import lazily to avoid ClickHouse deps when unused.
        from clients.clickhouse_client import run_query

        self._run_query = run_query

    def execute(self, query: str, params: Sequence[Any]) -> List[Dict]:
        rendered_query, named_params = convert_positional_params(query, params)
        print("[DB] Using ClickHouse backend")
        print(f"[DB] Query: {rendered_query}")
        try:
            data, response = self._run_query(rendered_query, named_params)
        except Exception as exc:
            print(f"[DB] Connection error: {exc}")
            raise DatabaseUnavailableError(
                "ClickHouse connection failed. Verify CH_* settings and server availability."
            ) from None
        if response.status != 200:
            raise DatabaseUnavailableError(f"ClickHouse query failed: {response.message}")
        return [dict(row._mapping) if hasattr(row, "_mapping") else dict(row) for row in data]


def convert_positional_params(query: str, params: Sequence[Any]) -> Tuple[str, Dict[str, Any]]:
    if not params:
        return query, {}

    parts = query.split("?")
    if len(parts) - 1 != len(params):
        raise ValueError("Mismatch between placeholders and parameters for ClickHouse query.")

    rebuilt: List[str] = []
    named_params: Dict[str, Any] = {}
    for idx, part in enumerate(parts[:-1]):
        key = f"p{idx}"
        rebuilt.append(part)
        rebuilt.append(f":{key}")
        named_params[key] = params[idx]
    rebuilt.append(parts[-1])
    return "".join(rebuilt), named_params


class SQLQueryBuilder:
    """Build and execute SQL queries from structured data."""

    def __init__(
        self,
        db_path: str = "intelligence.db",
        schema_registry: SchemaRegistry | None = None,
        adapter: DatabaseAdapter | None = None,
        db_backend: str | None = None,
    ):
        self.db_path = db_path
        self.date_parser = DateParser()
        self.registry = schema_registry or get_schema_registry()
        self.last_filters: List[str] = []
        self.last_params: List[Any] = []
        self.adapter = adapter or self._create_adapter(db_backend)

    def build_and_execute(self, parsed_data: Dict[str, Any]) -> Tuple[str, List[Any], List[Dict]]:
        fallback_steps = [
            set(),
            {"search_terms"},
            {"search_terms", "event_type", "infrastructure_type", "operator", "carrier"},
            {"search_terms", "event_type", "infrastructure_type", "operator", "carrier", "date"},
            {"search_terms", "event_type", "infrastructure_type", "operator", "carrier", "date", "location", "country_code"},
        ]

        last_sql = ""
        last_params: List[Any] = []
        last_results: List[Dict] = []

        for disabled_keys in fallback_steps:
            sql, params, filter_strings = self._build_query(parsed_data, disabled_keys)
            results = self._execute_query(sql, params)
            self.last_filters = filter_strings
            self.last_params = params
            last_sql, last_params, last_results = sql, params, results
            if results:
                break

        return last_sql, last_params, last_results

    def _build_query(
        self,
        parsed_data: Dict[str, Any],
        disabled_keys: Optional[set] = None,
    ) -> Tuple[str, List[Any], List[str]]:
        table = parsed_data.get("primary_table", "events")
        schema = self.registry.get_table(table)
        if not schema:
            raise ValueError(f"Unknown table '{table}'")

        filters: List[Tuple[str, str, List[Any]]] = []

        self._apply_location_filters(table, parsed_data, filters)
        self._apply_table_specific_filters(table, parsed_data, filters)
        self._apply_search_terms(table, parsed_data, filters)
        self._apply_date_filter(table, parsed_data, filters)

        where_sql, params, filter_strings = self._merge_filters(filters, disabled_keys or set())
        query = self._select_statement_for(table, where_sql)
        return query, params, filter_strings

    def _apply_location_filters(
        self,
        table: str,
        parsed_data: Dict[str, Any],
        filters: List[Tuple[str, str, List[Any]]],
    ) -> None:
        location = parsed_data.get("location")
        country_code = parsed_data.get("country_code")

        if location and location.lower() != "null":
            self._apply_match_filter(table, "location", location, filters)

        if country_code and country_code.lower() != "null":
            self._apply_exact_filter(table, ["countryCode"], country_code, filters, "country_code")

    def _apply_table_specific_filters(
        self,
        table: str,
        parsed_data: Dict[str, Any],
        filters: List[Tuple[str, str, List[Any]]],
    ) -> None:
        # Events
        if table == "events":
            self._apply_match_filter(table, "event_type", parsed_data.get("event_type"), filters)

        # Location infrastructure
        if table == "location":
            self._apply_match_filter(
                table,
                "infrastructure_type",
                parsed_data.get("infrastructure_type"),
                filters,
            )

        # Vessels-specific fields
        if table == "vessels":
            self._apply_match_filter(table, "vessel_name", parsed_data.get("vessel_name"), filters)
            self._apply_match_filter(table, "destination", parsed_data.get("destination"), filters)
            self._apply_exact_filter(table, self._match_columns(table, "mmsi"), parsed_data.get("mmsi"), filters, "mmsi")

        # WiFi
        if table == "wifi":
            self._apply_match_filter(table, "ssid", parsed_data.get("ssid"), filters)

        # Radio
        if table == "radio":
            self._apply_exact_filter(table, self._match_columns(table, "frequency"), parsed_data.get("frequency"), filters, "frequency")

        # Mobility
        if table == "mobility":
            self._apply_match_filter(table, "carrier", parsed_data.get("carrier"), filters)

        # Cell tower
        if table == "celltower":
            self._apply_match_filter(table, "operator", parsed_data.get("operator"), filters)

    def _apply_search_terms(
        self,
        table: str,
        parsed_data: Dict[str, Any],
        filters: List[Tuple[str, str, List[Any]]],
    ) -> None:
        logic = parsed_data.get("search_logic")
        if logic:
            clause, params = self._build_logic_clause(table, "search_terms", logic)
            if clause:
                filters.append(("search_logic", clause, params))
            return
        search_terms = parsed_data.get("search_terms")
        if not search_terms:
            return
        for term in search_terms:
            self._apply_match_filter(table, "search_terms", term, filters)

    def _apply_date_filter(
        self,
        table: str,
        parsed_data: Dict[str, Any],
        filters: List[Tuple[str, str, List[Any]]],
    ) -> None:
        timestamp_column = self.registry.default_timestamp_column(table)
        if not timestamp_column or not self._column_exists(table, timestamp_column):
            return

        date_expression = parsed_data.get("date_expression")
        if not date_expression or (isinstance(date_expression, str) and date_expression.lower() == "null"):
            return
        try:
            start_date, end_date = self.date_parser.parse_date_expression(date_expression)
            clause = f"{timestamp_column} BETWEEN ? AND ?"
            filters.append(
                (
                    "date",
                    clause,
                    [
                        self.date_parser.format_datetime(start_date),
                        self.date_parser.format_datetime(end_date),
                    ],
                )
            )
        except Exception as exc:
            print(f"Warning: Could not parse date expression '{date_expression}': {exc}")

    def _apply_match_filter(
        self,
        table: str,
        field_key: str,
        value: Any,
        filters: List[Tuple[str, str, List[Any]]],
    ) -> None:
        if not value or (isinstance(value, str) and value.lower() == "null"):
            return
        clause, params = self._render_like_clause(table, field_key, value)
        if clause:
            filters.append((field_key, clause, params))

    def _apply_exact_filter(
        self,
        table: str,
        columns: List[str],
        value: Any,
        filters: List[Tuple[str, str, List[Any]]],
        filter_key: str,
    ) -> None:
        if not value or (isinstance(value, str) and value.lower() == "null"):
            return
        valid_columns = [col for col in columns if self._column_exists(table, col)]
        if not valid_columns:
            return
        clause = "(" + " OR ".join(f"{col} = ?" for col in valid_columns) + ")"
        filters.append((filter_key, clause, [value] * len(valid_columns)))

    def _build_logic_clause(
        self,
        table: str,
        field_key: str,
        logic_tree: Dict[str, Any],
    ) -> Tuple[str, List[Any]]:
        return self._render_logic_node(table, field_key, logic_tree)

    def _render_logic_node(
        self,
        table: str,
        field_key: str,
        node: Dict[str, Any],
    ) -> Tuple[str, List[Any]]:
        if not isinstance(node, dict):
            return "", []
        node_type = node.get("type")
        if node_type == "term":
            return self._render_like_clause(table, field_key, node.get("value"))
        if node_type == "group":
            op = node.get("op", "AND").upper()
            if op not in {"AND", "OR"}:
                op = "AND"
            clauses: List[str] = []
            params: List[Any] = []
            for child in node.get("children", []):
                clause, child_params = self._render_logic_node(table, field_key, child)
                if clause:
                    clauses.append(f"({clause})")
                    params.extend(child_params)
            if not clauses:
                return "", []
            joiner = f" {op} "
            return joiner.join(clauses), params
        if node_type == "not":
            clause, child_params = self._render_logic_node(table, field_key, node.get("child"))
            if clause:
                return f"NOT ({clause})", child_params
        return "", []

    def _render_like_clause(self, table: str, field_key: str, value: Any) -> Tuple[str, List[Any]]:
        if not value or (isinstance(value, str) and value.lower() == "null"):
            return "", []
        columns = self._match_columns(table, field_key)
        if not columns:
            return "", []
        like_value = self._like_value(value)
        if like_value is None:
            return "", []
        clause = "(" + " OR ".join(f"{col} LIKE ?" for col in columns) + ")"
        return clause, [like_value] * len(columns)

    def _like_value(self, raw: Any) -> Optional[str]:
        if raw is None:
            return None
        text = str(raw).strip()
        if not text or text.lower() == "null":
            return None
        return f"%{text}%"

    def _match_columns(self, table: str, field_key: str) -> List[str]:
        extraction = self.registry.extraction_prompts(table).get(field_key, {})
        columns = extraction.get("match_columns") or []
        column = extraction.get("column")
        if column:
            columns.append(column)
        if not columns:
            return []
        # preserve order while ensuring unique
        seen = set()
        ordered: List[str] = []
        for col in columns:
            if not col:
                continue
            if col not in seen and self._column_exists(table, col):
                seen.add(col)
                ordered.append(col)
        return ordered

    def _column_exists(self, table: str, column: str) -> bool:
        return column in (self.registry.get_table(table).get("columns") or {})

    def _merge_filters(
        self,
        filters: List[Tuple[str, str, List[Any]]],
        disabled_keys: set,
    ) -> Tuple[str, List[Any], List[str]]:
        where_clauses: List[str] = []
        params: List[Any] = []
        filter_strings: List[str] = []
        for key, clause, clause_params in filters:
            if key in disabled_keys:
                continue
            where_clauses.append(clause)
            params.extend(clause_params)
            filter_strings.append(clause)
        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
        return where_sql, params, filter_strings

    def _select_statement_for(self, table: str, where_sql: str) -> str:
        schema = self.registry.get_table(table)
        table_name = schema.get("tablename", table)
        
        if table == "events":
            return f"""
                SELECT edID, title, type, subType, location, timestamp,
                       latitude, longitude, countryCode, dangerScore, fatalities, description
                FROM {table_name}
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        if table == "location":
            return f"""
                SELECT locID, locName, locType, locSubType, locAddrs,
                       countryCode, latitude, longitude, locOperator
                FROM {table_name}
                WHERE {where_sql}
                LIMIT 100
            """
        if table == "vessels":
            return f"""
                SELECT vesselID, name, mmsi, callSign, destination,
                       latitude, longitude, timestamp, countryCode
                FROM {table_name}
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        if table == "radio":
            return f"""
                SELECT edID, s2CellID, frequency, frequencyBand, countryCode,
                       latitude, longitude, timestamp
                FROM {table_name}
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        if table == "mobility":
            return f"""
                SELECT edID, s2CellID, countryCode, cityHASC, carrier,
                       latitude, longitude, timestamp
                FROM {table_name}
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        if table == "celltower":
            return f"""
                SELECT edID, s2CellID, radio, operator, countryCode,
                       latitude, longitude, timestamp
                FROM {table_name}
                WHERE {where_sql}
                ORDER BY timestamp DESC
                LIMIT 100
            """
        if table == "wifi":
            return f"""
                SELECT s2CellID, ssID, bssid, countryCode,
                       latitude, longitude
                FROM {table_name}
                WHERE {where_sql}
                LIMIT 100
            """
        return f"""
            SELECT *
            FROM {table_name}
            WHERE {where_sql}
            LIMIT 100
        """

    def _execute_query(self, query: str, params: List[Any]) -> List[Dict]:
        return self.adapter.execute(query, params)

    def _create_adapter(self, backend: str | None) -> DatabaseAdapter:
        backend_choice = (backend or os.getenv("DB_BACKEND", "sqlite")).lower()
        print(f"[DB] Selected backend: {backend_choice}")
        if backend_choice == "clickhouse":
            return ClickHouseAdapter()
        return SQLiteAdapter(self.db_path)



