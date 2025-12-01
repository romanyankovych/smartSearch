"""
LLM Query Parser V3 - Micro-Prompts with Async
Step 1: Route to correct table
Step 2: Extract parameters using parallel async micro-prompts enriched with schema metadata
"""

import asyncio
import json
import re
from typing import Any, Dict, List, Optional, Tuple

import aiohttp
import requests

from utils.schema_registry import get_schema_registry, SchemaRegistry


class LLMQueryParserV3:
    """Micro-prompt parser with async parallel extraction for higher accuracy"""
    
    def __init__(
        self,
        model: str = "gemma3:4b",
        api_url: str = "http://localhost:11434/api/generate",
        timeout: int = 120,
        schema_registry: Optional[SchemaRegistry] = None,
    ):
        """
        Initialize LLM parser
        
        Args:
            model: Ollama model name
            api_url: Ollama API endpoint
            timeout: Request timeout in seconds
        """
        self.model = model
        self.api_url = api_url
        self.timeout = timeout
        self.registry = schema_registry or get_schema_registry()
        self._table_keywords = self._build_keyword_index()
        self._routing_overrides = self._build_routing_overrides()
    
    def parse_query(self, user_query: str) -> Dict[str, Any]:
        """
        Parse natural language query using async micro-prompts
        
        Args:
            user_query: Natural language query from user
            
        Returns:
            Dictionary with parsed query structure
            
        Raises:
            Exception: If LLM parsing fails
        """
        try:
            # STEP 1: Route to correct table (fast keyword matching)
            table = self._route_to_table(user_query)
            print(f"      [Step 1] Routed to table: {table}")
            
            # STEP 2: Extract parameters using parallel async micro-prompts
            params = asyncio.run(self._extract_parameters_async(user_query, table))
            params = self._post_process_params(table, params, user_query)
            print(f"      [Step 2] Extracted params: {json.dumps(params, indent=14)}")
            
            # Combine results
            params['primary_table'] = table
            return params
            
        except Exception as e:
            raise Exception(f"Async micro-prompt parsing error: {e}")
    
    def _build_keyword_index(self) -> Dict[str, List[str]]:
        keywords: Dict[str, List[str]] = {}
        for table_name in self.registry.list_tables():
            table_schema = self.registry.get_table(table_name)
            keywords[table_name] = [kw.lower() for kw in table_schema.get("keywords", [])]
        return keywords

    def _route_to_table(self, query: str) -> str:
        """
        STEP 1: Determine which table to query
        
        Args:
            query: User's natural language query
            
        Returns:
            Table name (events, vessels, wifi, radio, mobility, celltower, location)
        """
        query_lower = query.lower()

        override = self._route_override(query_lower)
        if override:
            return override

        for table_name, keywords in self._table_keywords.items():
            if keywords and any(keyword in query_lower for keyword in keywords):
                return table_name
        
        # If no keywords match, use LLM as fallback
        table_descriptions = "\n".join(
            f"- {name}: {schema.get('description', '')}"
            for name, schema in self.registry._data.get("tables", {}).items()
        )
        prompt = f"""Which database table should I query?

TABLES:
{table_descriptions}

USER QUERY: "{query}"

Respond with ONLY the table name (one word)."""

        try:
            response = self._call_ollama(prompt, max_tokens=20, temperature=0.1)
            table = response.strip().lower()
            
            # Validate table name
            valid_tables = self.registry.list_tables()
            
            # Extract just the table name if there's extra text
            for valid_table in valid_tables:
                if valid_table in table:
                    return valid_table
            
            # Default to events if unclear
            return 'events'
            
        except Exception as e:
            print(f"      Warning: Table routing failed ({e}), defaulting to 'events'")
            return 'events'

    def _build_routing_overrides(self) -> Dict[str, Dict[str, Any]]:
        return {
            "location": {
                "terms": {
                    "airport",
                    "airports",
                    "heliport",
                    "port",
                    "ports",
                    "seaport",
                    "seaports",
                    "refinery",
                    "refineries",
                    "powerplant",
                    "powerplants",
                    "pipeline",
                    "pipelines",
                    "terminal",
                    "terminals",
                    "railway",
                    "railways",
                    "station",
                    "stations",
                    "metro",
                    "hubs",
                    "hub",
                    "chemical",
                },
                "min_hits": 1,
            },
            "vessels": {
                "terms": {
                    "ship",
                    "ships",
                    "vessel",
                    "vessels",
                    "mmsi",
                    "shipwreck",
                    "shipwrecks",
                    "submarine",
                    "tracking",
                },
                "min_hits": 1,
            },
            "radio": {
                "terms": {
                    "vhf",
                    "uhf",
                    "frequency",
                    "frequencies",
                    "radio",
                    "interference",
                    "signals",
                },
                "min_hits": 1,
            },
            "mobility": {
                "terms": {
                    "mobile",
                    "cellular",
                    "carrier",
                    "coverage",
                    "telefonica",
                },
                "min_hits": 1,
            },
        }

    def _route_override(self, query_lower: str) -> Optional[str]:
        best_table: Optional[str] = None
        best_score = 0
        for table, config in self._routing_overrides.items():
            terms = config["terms"]
            min_hits = config["min_hits"]
            score = sum(1 for term in terms if term in query_lower)
            if score >= min_hits and score > best_score:
                best_table = table
                best_score = score
        return best_table
    
    async def _extract_parameters_async(self, query: str, table: str) -> Dict[str, Any]:
        """
        STEP 2: Extract search parameters using parallel async micro-prompts
        
        Args:
            query: User's query
            table: Target table name
            
        Returns:
            Dictionary of extracted parameters
        """
        # Dispatch to table-specific async extractors
        if table == 'events':
            return await self._extract_events_params_async(query)
        elif table == 'vessels':
            return await self._extract_vessels_params_async(query)
        elif table == 'wifi':
            return await self._extract_wifi_params_async(query)
        elif table == 'radio':
            return await self._extract_radio_params_async(query)
        elif table == 'mobility':
            return await self._extract_mobility_params_async(query)
        elif table == 'celltower':
            return await self._extract_celltower_params_async(query)
        elif table == 'location':
            return await self._extract_location_params_async(query)
        else:
            return await self._extract_events_params_async(query)

    def _field_prompt_context(self, table: str, field: str) -> str:
        extraction = self.registry.extraction_prompts(table).get(field, {})
        column_name = extraction.get("column", field)
        column_meta = self.registry.get_table(table).get("columns", {}).get(column_name, {})
        hint = extraction.get("prompt") or column_meta.get("prompt_hint") or ""
        if not hint:
            return ""
        return f"Table: {table}\nColumn: {column_name}\nHint: {hint}\n"

    def _post_process_params(self, table: str, params: Dict[str, Any], original_query: str) -> Dict[str, Any]:
        cleaned: Dict[str, Any] = {}
        for key, value in params.items():
            cleaned[key] = value

        cleaned["search_terms"] = self._clean_search_terms(cleaned.get("search_terms"))

        location = self._normalize_location(cleaned.get("location"))
        cleaned["location"] = location if location else "null"

        # prefer explicit country code, fallback to geo alias
        country_code = self._normalize_country_code(cleaned.get("country_code"))
        if not country_code:
            country_code = self.registry.geo_code_for(location or "")
        cleaned["country_code"] = country_code or "null"

        table_name = table

        if table_name == "events":
            cleaned["event_type"] = self._normalize_event_type(cleaned.get("event_type"))

        cleaned["mmsi"] = self._normalize_mmsi(cleaned.get("mmsi"))
        cleaned["frequency"] = self._normalize_frequency(cleaned.get("frequency"))
        normalized_date = self._normalize_date_expression(cleaned.get("date_expression"))
        cleaned["date_expression"] = normalized_date

        if table_name == "vessels":
            cleaned["vessel_name"] = self._sanitize_token(cleaned.get("vessel_name"), max_words=3)
            cleaned["destination"] = self._sanitize_token(cleaned.get("destination"), max_words=3)
        if table_name == "wifi":
            cleaned["ssid"] = self._sanitize_token(cleaned.get("ssid"), max_length=32, allow_space=False)
        if table_name in {"celltower"}:
            cleaned["operator"] = self._sanitize_token(cleaned.get("operator"), max_words=3)
        if table_name in {"mobility"}:
            cleaned["carrier"] = self._sanitize_token(cleaned.get("carrier"), max_words=3)

        search_logic = self._derive_search_logic(original_query or "", cleaned["search_terms"])
        if search_logic:
            cleaned["search_logic"] = search_logic

        return cleaned

    def _clean_search_terms(self, terms: Optional[List[str]]) -> List[str]:
        if not terms:
            return []
        filtered: List[str] = []
        for term in terms:
            if not term:
                continue
            clean = term.strip()
            if not clean or clean.lower() in {"null", "none"}:
                continue
            if self._is_suspicious(clean):
                continue
            if len(clean.split()) > 2:
                continue
            filtered.append(clean)
            if len(filtered) == 3:
                break
        return filtered

    def _normalize_event_type(self, value: Optional[str]) -> str:
        if not value or value.lower() == "null":
            return "null"
        allowed = self._allowed_event_types()
        lowered = value.lower()
        return lowered if lowered in allowed else "null"

    def _allowed_event_types(self) -> List[str]:
        columns = self.registry.get_table("events").get("columns", {})
        allowed = columns.get("type", {}).get("allowed_values", []) or [
            "bombing",
            "attack",
            "protest",
            "crime",
            "fire",
            "explosion",
            "disaster",
            "hazard",
        ]
        return [val.lower() for val in allowed]

    def _sanitize_token(
        self,
        value: Optional[str],
        *,
        max_words: int = 2,
        max_length: int = 40,
        allow_space: bool = True,
    ) -> str:
        if not value or value.lower() == "null":
            return "null"
        if self._is_suspicious(value):
            return "null"
        clean = value.strip()
        if len(clean) > max_length:
            clean = clean[:max_length]
        words = clean.split()
        if len(words) > max_words:
            words = words[:max_words]
        clean = " ".join(words) if allow_space else "".join(words)
        allowed_chars = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_ ")
        filtered = "".join(ch for ch in clean if ch in allowed_chars)
        filtered = filtered.strip()
        return filtered if filtered else "null"

    def _normalize_location(self, value: Optional[str]) -> Optional[str]:
        if not value or value.lower() == "null":
            return None
        if self._is_suspicious(value):
            return None
        clean = value.strip()
        clean = re.sub(r"[^A-Za-z0-9\-\s]", "", clean)
        words = clean.split()
        clean = " ".join(words[:3])
        if len(clean) > 64 or not clean:
            return None
        return clean

    def _normalize_date_expression(self, value: Optional[str]) -> str:
        if not value:
            return "null"
        cleaned = value.strip()
        if not cleaned or cleaned.lower() == "null":
            return "null"
        if self._looks_like_date(cleaned) or self._contains_boolean_connector(cleaned):
            return cleaned
        return "null"

    def _normalize_mmsi(self, value: Optional[str]) -> str:
        if not value:
            return "null"
        digits = re.sub(r"\D", "", value)
        return digits if len(digits) == 9 else "null"

    def _normalize_frequency(self, value: Optional[str]) -> str:
        if not value:
            return "null"
        clean = value.strip()
        return clean if re.fullmatch(r"\d+(\.\d+)?", clean) else "null"

    def _is_suspicious(self, value: str) -> bool:
        lowered = value.lower()
        dangerous = ["select", "insert", "delete", "update", "drop", "union", "--", ";", "/*", "*/"]
        return any(token in lowered for token in dangerous)

    def _normalize_country_code(self, value: Optional[str]) -> Optional[str]:
        if not value or value.lower() == "null":
            return None
        candidate = value.strip().upper()
        if re.fullmatch(r"[A-Z]{2,3}", candidate):
            return candidate
        return None

    def _looks_like_date(self, value: Optional[str]) -> bool:
        if not value or value.lower() == "null":
            return False
        lowered = value.lower()
        month_names = [
            "january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november", "december"
        ]
        keywords = ["yesterday", "today", "tomorrow", "week", "month", "year", "last", "past"]
        if any(name in lowered for name in month_names):
            return True
        if any(word in lowered for word in keywords):
            return True
        if re.search(r"\b(?:19|20)\d{2}\b", lowered):
            return True
        if re.search(r"\b\d{1,2}(st|nd|rd|th)?\b", lowered):
            return True
        return False

    def _contains_boolean_connector(self, text: str) -> bool:
        return bool(re.search(r"\b(and|or|not)\b", text.lower()))

    def _parse_boolean_value(self, value: Optional[str]) -> Optional[Dict[str, Any]]:
        if not value or value.lower() == "null":
            return None
        if not self._contains_boolean_connector(value):
            return None
        tokens = self._tokenize_boolean_text(value)
        return self._build_boolean_tree(tokens)

    def _derive_search_logic(self, query: str, search_terms: List[str]) -> Optional[Dict[str, Any]]:
        if not query or len(search_terms) < 2:
            return None
        lower_query = query.lower()
        matches: List[Tuple[int, int, str]] = []
        cursor = 0
        for term in search_terms:
            pattern = re.compile(re.escape(term.lower()))
            match = pattern.search(lower_query, cursor)
            if not match:
                match = pattern.search(lower_query)
            if not match:
                continue
            matches.append((match.start(), match.end(), term))
            cursor = match.end()
        if len(matches) < 2:
            return None

        has_explicit_connector = self._contains_boolean_connector(query)
        matches.sort(key=lambda item: item[0])
        expression_parts: List[str] = []
        saw_connector = False

        for idx, (start, end, term) in enumerate(matches):
            expression_parts.append(term)
            if idx < len(matches) - 1:
                segment = lower_query[end:matches[idx + 1][0]]
                if " or " in segment or " or" in segment or "or " in segment:
                    expression_parts.append("or")
                    saw_connector = True
                elif " and " in segment or " and" in segment or "and " in segment:
                    expression_parts.append("and")
                    saw_connector = True
                elif " not " in segment:
                    expression_parts.append("and")
                    saw_connector = True
                elif "and/or" in segment or "or/and" in segment:
                    expression_parts.append("or")
                    saw_connector = True
                else:
                    if has_explicit_connector:
                        expression_parts.append("and")
                    else:
                        return None

        if not saw_connector and not has_explicit_connector:
            return None

        expression = " ".join(expression_parts)
        return self._parse_boolean_value(expression)

    def _tokenize_boolean_text(self, text: str) -> List[str]:
        normalized = re.sub(r"([()])", r" \1 ", text)
        normalized = re.sub(r"[,\|]", " ", normalized)
        words = normalized.split()
        tokens: List[str] = []
        buffer: List[str] = []
        boolean_words = {"and", "or", "not"}
        for word in words:
            lowered = word.lower()
            if lowered in boolean_words or word in {"(", ")"}:
                if buffer:
                    tokens.append(" ".join(buffer))
                    buffer = []
                tokens.append(word.upper())
            else:
                buffer.append(word)
        if buffer:
            tokens.append(" ".join(buffer))
        return tokens

    def _build_boolean_tree(self, tokens: List[str]) -> Optional[Dict[str, Any]]:
        if not tokens:
            return None

        precedence = {"NOT": 3, "AND": 2, "OR": 1}
        output: List[Dict[str, Any]] = []
        ops: List[str] = []

        def apply_operator(op: str) -> None:
            if op == "NOT":
                if not output:
                    return
                child = output.pop()
                output.append({"type": "not", "child": child})
            else:
                if len(output) < 2:
                    return
                right = output.pop()
                left = output.pop()
                output.append({"type": "group", "op": op, "children": [left, right]})

        for token in tokens:
            if not token:
                continue
            if token in {"AND", "OR", "NOT"}:
                while ops and ops[-1] not in {"(", ")"} and precedence.get(ops[-1], 0) >= precedence[token]:
                    apply_operator(ops.pop())
                ops.append(token)
            elif token == "(":
                ops.append(token)
            elif token == ")":
                while ops and ops[-1] != "(":
                    apply_operator(ops.pop())
                if ops and ops[-1] == "(":
                    ops.pop()
            else:
                value = token.strip()
                if value:
                    output.append({"type": "term", "value": value})

        while ops:
            apply_operator(ops.pop())

        return output[-1] if output else None
    
    # =================================================================
    # EVENTS TABLE - Async Micro-Prompts
    # =================================================================
    
    async def _extract_events_params_async(self, query: str) -> Dict[str, Any]:
        """Extract events parameters using parallel micro-prompts"""
        tasks = [
            self._extract_location_async(query, table="events"),
            self._extract_event_type_async(query),
            self._extract_date_async(query, table="events"),
            self._extract_keywords_async(query, table="events"),
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "location": results[0],
            "event_type": results[1],
            "date_expression": results[2],
            "search_terms": results[3]
        }
    
    # =================================================================
    # VESSELS TABLE - Async Micro-Prompts
    # =================================================================
    
    async def _extract_vessels_params_async(self, query: str) -> Dict[str, Any]:
        """Extract vessels parameters using parallel micro-prompts"""
        tasks = [
            self._extract_location_async(query, table="vessels"),
            self._extract_vessel_name_async(query),
            self._extract_destination_async(query),
            self._extract_mmsi_async(query),
            self._extract_country_code_async(query, table="vessels"),
            self._extract_date_async(query, table="vessels"),
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "location": results[0],
            "vessel_name": results[1],
            "destination": results[2],
            "mmsi": results[3],
            "country_code": results[4],
            "date_expression": results[5]
        }
    
    # =================================================================
    # WIFI TABLE - Async Micro-Prompts
    # =================================================================
    
    async def _extract_wifi_params_async(self, query: str) -> Dict[str, Any]:
        """Extract WiFi parameters using parallel micro-prompts"""
        tasks = [
            self._extract_location_async(query, table="wifi"),
            self._extract_country_code_async(query, table="wifi"),
            self._extract_ssid_async(query),
            self._extract_keywords_async(query, table="wifi"),
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "location": results[0],
            "country_code": results[1],
            "ssid": results[2],
            "search_terms": results[3]
        }
    
    # =================================================================
    # RADIO TABLE - Async Micro-Prompts
    # =================================================================
    
    async def _extract_radio_params_async(self, query: str) -> Dict[str, Any]:
        """Extract radio parameters using parallel micro-prompts"""
        tasks = [
            self._extract_location_async(query, table="radio"),
            self._extract_country_code_async(query, table="radio"),
            self._extract_frequency_async(query),
            self._extract_date_async(query, table="radio"),
            self._extract_keywords_async(query, table="radio"),
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "location": results[0],
            "country_code": results[1],
            "frequency": results[2],
            "date_expression": results[3],
            "search_terms": results[4]
        }
    
    # =================================================================
    # MOBILITY TABLE - Async Micro-Prompts
    # =================================================================
    
    async def _extract_mobility_params_async(self, query: str) -> Dict[str, Any]:
        """Extract mobility parameters using parallel micro-prompts"""
        tasks = [
            self._extract_location_async(query, table="mobility"),
            self._extract_country_code_async(query, table="mobility"),
            self._extract_carrier_async(query),
            self._extract_date_async(query, table="mobility"),
            self._extract_keywords_async(query, table="mobility"),
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "location": results[0],
            "country_code": results[1],
            "carrier": results[2],
            "date_expression": results[3],
            "search_terms": results[4]
        }
    
    # =================================================================
    # CELLTOWER TABLE - Async Micro-Prompts
    # =================================================================
    
    async def _extract_celltower_params_async(self, query: str) -> Dict[str, Any]:
        """Extract celltower parameters using parallel micro-prompts"""
        tasks = [
            self._extract_location_async(query, table="celltower"),
            self._extract_country_code_async(query, table="celltower"),
            self._extract_operator_async(query),
            self._extract_date_async(query, table="celltower"),
            self._extract_keywords_async(query, table="celltower"),
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "location": results[0],
            "country_code": results[1],
            "operator": results[2],
            "date_expression": results[3],
            "search_terms": results[4]
        }
    
    # =================================================================
    # LOCATION TABLE - Async Micro-Prompts
    # =================================================================
    
    async def _extract_location_params_async(self, query: str) -> Dict[str, Any]:
        """Extract location parameters using parallel micro-prompts"""
        tasks = [
            self._extract_location_async(query, table="location"),
            self._extract_infrastructure_type_async(query),
            self._extract_country_code_async(query, table="location"),
            self._extract_keywords_async(query, table="location"),
        ]
        
        results = await asyncio.gather(*tasks)
        
        return {
            "location": results[0],
            "infrastructure_type": results[1],
            "country_code": results[2],
            "search_terms": results[3]
        }
    
    # =================================================================
    # SHARED MICRO-PROMPT EXTRACTORS
    # =================================================================
    
    async def _extract_location_async(self, query: str, table: str) -> str:
        """Micro-prompt: Extract ONLY location"""
        context = self._field_prompt_context(table, "location")
        prompt = f"""{context}Query: "{query}"

Extract the location mentioned in the query.
- Use ONLY words that appear in the query.
- Maximum 3 words, letters / digits / hyphen only.
- If no location is present, reply "null".

Examples:
"bombing Netherlands" → Netherlands
"ship EXPERT-3" → null
"WiFi Iran" → Iran

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_event_type_async(self, query: str) -> str:
        """Micro-prompt: Extract ONLY event type"""
        context = self._field_prompt_context("events", "event_type")
        allowed = self._allowed_event_types()
        allowed_text = ", ".join(allowed + ["null"])
        prompt = f"""{context}Query: "{query}"

Extract the incident type. Rules:
- Return exactly ONE word from this list: {allowed_text}
- Use lowercase.
- Reply "null" if the query does not name a specific type.

Examples:
"bombing Netherlands" → bombing
"fire Amsterdam" → fire
"Netherlands 2024" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_date_async(self, query: str, table: str) -> str:
        """Micro-prompt: Extract ONLY date expression"""
        context = self._field_prompt_context(table, "date_expression")
        prompt = f"""{context}Query: "{query}"

Extract the explicit date/time expression from the query.
- Use ONLY words/numbers that appear in the query.
- If no date or time hint is present, reply "null".

Examples:
"bombing last week" → last week
"Netherlands 2024" → 2024
"WiFi Iran" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=15, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_keywords_async(self, query: str, table: str) -> List[str]:
        """Micro-prompt: Extract search keywords"""
        context = self._field_prompt_context(table, "search_terms")
        prompt = f"""{context}Query: "{query}"

List up to 3 distinct keywords that appear in the query (excluding locations/dates).
- Use single words separated by commas.
- Each word must come from the query text.
- If there are no useful keywords, reply "null".

Examples:
"bombing Netherlands" → null
"Honor 8X WiFi" → Honor,8X,WiFi

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=20, temperature=0.0)
        cleaned = self._clean_response(response)
        
        if not cleaned or cleaned.lower() in ['null', 'none', 'empty']:
            return []
        
        return [k.strip() for k in cleaned.split(',') if k.strip()]
    
    async def _extract_country_code_async(self, query: str, table: str) -> str:
        """Micro-prompt: Extract ONLY country code"""
        context = self._field_prompt_context(table, "country_code")
        prompt = f"""{context}Query: "{query}"

Extract the ISO country code explicitly referenced.
- Return 2 or 3 uppercase letters (e.g., IRN, NLD, US).
- Reply "null" if no country code is present.

Examples:
"WiFi Iran" → IRN
"mobile Argentina" → ARG
"ship EXPERT-3" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_vessel_name_async(self, query: str) -> str:
        """Micro-prompt: Extract ship name"""
        context = self._field_prompt_context("vessels", "vessel_name")
        prompt = f"""{context}Query: "{query}"

Extract the vessel name exactly as written in the query.
- Use only letters, digits, spaces, or hyphens.
- Reply "null" if no ship name is mentioned.

Examples:
"ship EXPERT-3" → EXPERT-3
"cargo vessels" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_destination_async(self, query: str) -> str:
        """Micro-prompt: Extract destination"""
        context = self._field_prompt_context("vessels", "destination")
        prompt = f"""{context}Query: "{query}"

Extract the destination/port mentioned in the query.
- Use only text that appears after words like "to" or "destination".
- Reply "null" if no destination is present.

Examples:
"vessel to VARNA" → VARNA
"ship EXPERT-3" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_mmsi_async(self, query: str) -> str:
        """Micro-prompt: Extract MMSI number"""
        context = self._field_prompt_context("vessels", "mmsi")
        prompt = f"""{context}Query: "{query}"

Extract the MMSI number (exactly 9 digits) from the query.
- Return digits only (no spaces or commas).
- Reply "null" if no MMSI is present.

Examples:
"vessel 312754000" → 312754000
"ship EXPERT-3" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_ssid_async(self, query: str) -> str:
        """Micro-prompt: Extract WiFi SSID"""
        context = self._field_prompt_context("wifi", "ssid")
        prompt = f"""{context}Query: "{query}"

Extract the WiFi SSID exactly as written in the query.
- Preserve case.
- Reply "null" if no SSID is present.

Examples:
"WiFi sara98" → sara98
"WiFi Iran" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_frequency_async(self, query: str) -> str:
        """Micro-prompt: Extract radio frequency"""
        context = self._field_prompt_context("radio", "frequency")
        prompt = f"""{context}Query: "{query}"

Extract the numeric radio frequency mentioned in the query.
- Return digits only (optionally with decimal point).
- Reply "null" if no frequency is given.

Examples:
"frequency 156500000" → 156500000
"radio signals" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_carrier_async(self, query: str) -> str:
        """Micro-prompt: Extract carrier name"""
        context = self._field_prompt_context("mobility", "carrier")
        prompt = f"""{context}Query: "{query}"

Extract the mobile carrier or operator mentioned.
- Use words exactly from the query.
- Reply "null" if none is mentioned.

Examples:
"Telefonica Argentina" → Telefonica
"mobile Argentina" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=15, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_operator_async(self, query: str) -> str:
        """Micro-prompt: Extract telecom operator"""
        context = self._field_prompt_context("celltower", "operator")
        prompt = f"""{context}Query: "{query}"

Extract the telecom operator name.
- Use exact wording from the query (letters/digits/space).
- Reply "null" if not specified.

Examples:
"cell tower SK Telecom" → SK Telecom
"LTE towers" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=15, temperature=0.0)
        return self._clean_response(response)
    
    async def _extract_infrastructure_type_async(self, query: str) -> str:
        """Micro-prompt: Extract infrastructure type"""
        context = self._field_prompt_context("location", "infrastructure_type")
        prompt = f"""{context}Query: "{query}"

Extract the infrastructure type mentioned.
- Return a single word such as: airport, heliport, port, seaport, railway, powerplant, refinery.
- Reply "null" if none is mentioned.

Examples:
"airport USA" → airport
"heliport" → heliport
"WiFi Iran" → null

Reply:"""
        
        response = await self._call_ollama_async(prompt, max_tokens=10, temperature=0.0)
        return self._clean_response(response)
    
    # =================================================================
    # RESPONSE CLEANING
    # =================================================================
    
    def _clean_response(self, response: str) -> str:
        """
        Clean LLM response to extract just the value
        Removes verbose explanations and extra text
        """
        if not response:
            return "null"
        
        # Remove common verbose prefixes
        response = response.strip()
        
        # Remove quotes if present
        response = response.strip('"\'')
        
        # If response contains explanation text, extract just the first word/value
        if any(word in response.lower() for word in [
            'there is no', 'none', 'not mentioned', 'the query', 
            'extracted', 'based on', 'here are', 'therefore'
        ]):
            return "null"
        
        # If response has multiple lines, take first line
        if '\n' in response:
            response = response.split('\n')[0].strip()
        
        # If response has arrow, take what's after it
        if '→' in response or '->' in response:
            response = response.split('→')[-1].split('->')[-1].strip()
        
        # Remove trailing punctuation except hyphens (for ship names like EXPERT-3)
        response = response.rstrip('.,!?;:')
        
        # If still too long (>50 chars), it's likely verbose - return null
        if len(response) > 50:
            return "null"
        
        return response if response else "null"
    
    # =================================================================
    # API CALL METHODS
    # =================================================================
    
    def _call_ollama(
        self, 
        prompt: str, 
        max_tokens: int = 150, 
        temperature: float = 0.1
    ) -> str:
        """
        Call Ollama API with text prompt
        
        Returns:
            Response text
        """
        try:
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                },
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                raise Exception(f"Ollama returned status {response.status_code}")
            
            result = response.json()
            return result.get('response', '').strip()
            
        except Exception as e:
            raise Exception(f"Ollama API call failed: {e}")
    
    async def _call_ollama_async(
        self, 
        prompt: str, 
        max_tokens: int = 150, 
        temperature: float = 0.0
    ) -> str:
        """
        Call Ollama API asynchronously with text prompt
        
        Returns:
            Response text
        """
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    self.api_url,
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens
                        }
                    },
                    timeout=aiohttp.ClientTimeout(total=self.timeout)
                ) as response:
                    
                    if response.status != 200:
                        raise Exception(f"Ollama returned status {response.status}")
                    
                    result = await response.json()
                    return result.get('response', '').strip()
                    
            except Exception as e:
                raise Exception(f"Ollama async API call failed: {e}")
    
    def test_connection(self) -> bool:
        """Test if Ollama is reachable"""
        try:
            response = requests.get(
                "http://localhost:11434/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False

