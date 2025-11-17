"""
LLM Query Parser V3 - Micro-Prompts with Async
Step 1: Route to correct table
Step 2: Extract parameters using parallel async micro-prompts enriched with schema metadata
"""

import asyncio
import json
import re
from typing import Any, Dict, List, Optional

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
            params = self._post_process_params(table, params)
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

    def _post_process_params(self, table: str, params: Dict[str, Any]) -> Dict[str, Any]:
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
        cleaned["date_expression"] = (
            cleaned.get("date_expression")
            if self._looks_like_date(cleaned.get("date_expression"))
            else "null"
        )

        if table_name == "vessels":
            cleaned["vessel_name"] = self._sanitize_token(cleaned.get("vessel_name"), max_words=3)
            cleaned["destination"] = self._sanitize_token(cleaned.get("destination"), max_words=3)
        if table_name == "wifi":
            cleaned["ssid"] = self._sanitize_token(cleaned.get("ssid"), max_length=32, allow_space=False)
        if table_name in {"celltower"}:
            cleaned["operator"] = self._sanitize_token(cleaned.get("operator"), max_words=3)
        if table_name in {"mobility"}:
            cleaned["carrier"] = self._sanitize_token(cleaned.get("carrier"), max_words=3)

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

