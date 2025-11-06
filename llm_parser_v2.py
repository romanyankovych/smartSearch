"""
LLM Query Parser v2 - Two-Step Approach
Step 1: Route to correct table
Step 2: Extract parameters for that specific table
"""

import json
import requests
from typing import Dict, Any, Optional


class LLMQueryParserV2:
    """Two-step LLM query parser for better accuracy"""
    
    def __init__(
        self, 
        model: str = "llama3.2:3b",
        api_url: str = "http://localhost:11434/api/generate",
        timeout: int = 120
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
    
    def parse_query(self, user_query: str) -> Dict[str, Any]:
        """
        Parse natural language query using 2-step approach
        
        Args:
            user_query: Natural language query from user
            
        Returns:
            Dictionary with parsed query structure
            
        Raises:
            Exception: If LLM parsing fails
        """
        try:
            # STEP 1: Route to correct table
            table = self._route_to_table(user_query)
            print(f"      [Step 1] Routed to table: {table}")
            
            # STEP 2: Extract parameters for that table
            params = self._extract_parameters(user_query, table)
            print(f"      [Step 2] Extracted params: {json.dumps(params, indent=14)}")
            
            # Combine results
            params['primary_table'] = table
            return params
            
        except Exception as e:
            raise Exception(f"2-step LLM parsing error: {e}")
    
    def _route_to_table(self, query: str) -> str:
        """
        STEP 1: Determine which table to query
        
        Args:
            query: User's natural language query
            
        Returns:
            Table name (events, vessels, wifi, radio, mobility, celltower, location)
        """
        # Keyword-based routing (fast and accurate for obvious cases)
        query_lower = query.lower()
        
        # VESSELS: Ship names, MMSI, maritime terms
        if any(keyword in query_lower for keyword in [
            'vessel', 'ship', 'boat', 'maritime', 'mmsi', 'cargo', 'naval',
            'expert-3', 'varna', 'destination', 'sailing'
        ]):
            return 'vessels'
        
        # WIFI: Network terms, SSID keywords
        if any(keyword in query_lower for keyword in [
            'wifi', 'wi-fi', 'wireless', 'ssid', 'bssid', 'network',
            'sara98', 'postal', 'honor', 'galaxy', 'access point'
        ]):
            return 'wifi'
        
        # RADIO: Frequency, radio terms
        if any(keyword in query_lower for keyword in [
            'radio', 'frequency', 'signal', 'transmission', 'mhz', 'khz',
            '156500000', 'broadcast'
        ]):
            return 'radio'
        
        # MOBILITY: Mobile phone, cellular data
        if any(keyword in query_lower for keyword in [
            'mobile', 'cellular', 'phone', 'telefonica', 'carrier',
            'smartphone', 'device location', 'mobile device'
        ]):
            return 'mobility'
        
        # CELLTOWER: Cell tower, base station
        if any(keyword in query_lower for keyword in [
            'cell tower', 'celltower', 'base station', 'telecom tower',
            'lte', 'umts', 'sk telecom', 'operator'
        ]):
            return 'celltower'
        
        # LOCATION: Infrastructure, airports, ports
        if any(keyword in query_lower for keyword in [
            'airport', 'heliport', 'seaport', 'port', 'railway', 'station',
            'powerplant', 'refinery', 'infrastructure', 'building', 'facility'
        ]):
            return 'location'
        
        # EVENTS: Incidents, attacks, crimes
        if any(keyword in query_lower for keyword in [
            'bombing', 'attack', 'protest', 'crime', 'fire', 'explosion',
            'incident', 'disaster', 'accident', 'vandalism', 'robbery',
            'netherlands', 'amsterdam', 'extinction rebellion'
        ]):
            return 'events'
        
        # If no keywords match, use LLM as fallback
        prompt = f"""Which database table should I query?

TABLES AND WHAT THEY CONTAIN:
- events: incidents like bombings, protests, fires, crimes, attacks
- vessels: ships and maritime vessels (ship names, MMSI numbers, destinations)
- wifi: wireless networks (SSIDs like "sara98", "postal", WiFi access points)
- radio: radio signals and frequencies (like 156500000 MHz)
- mobility: mobile phone and cellular device tracking
- celltower: cell towers and telecom infrastructure (LTE, UMTS, operators like SK Telecom)
- location: airports, ports, seaports, buildings, infrastructure

USER QUERY: "{query}"

Think carefully. If the query mentions:
- A ship name, MMSI, or destination → vessels
- A WiFi network name or SSID → wifi
- Radio frequency or signals → radio
- Mobile phone or cellular → mobility
- Cell tower or telecom → celltower
- Airport or infrastructure → location
- An incident or event → events

Respond with ONLY the table name (one word):"""

        try:
            response = self._call_ollama(prompt, max_tokens=20, temperature=0.1)
            table = response.strip().lower()
            
            # Validate table name
            valid_tables = ['events', 'vessels', 'wifi', 'radio', 
                          'mobility', 'celltower', 'location']
            
            # Extract just the table name if there's extra text
            for valid_table in valid_tables:
                if valid_table in table:
                    return valid_table
            
            # Default to events if unclear
            return 'events'
            
        except Exception as e:
            print(f"      Warning: Table routing failed ({e}), defaulting to 'events'")
            return 'events'
    
    def _extract_parameters(self, query: str, table: str) -> Dict[str, Any]:
        """
        STEP 2: Extract search parameters for specific table
        
        Args:
            query: User's query
            table: Target table name
            
        Returns:
            Dictionary of extracted parameters
        """
        # Table-specific prompts
        if table == 'events':
            return self._extract_events_params(query)
        elif table == 'vessels':
            return self._extract_vessels_params(query)
        elif table == 'wifi':
            return self._extract_wifi_params(query)
        elif table == 'radio':
            return self._extract_radio_params(query)
        elif table == 'mobility':
            return self._extract_mobility_params(query)
        elif table == 'celltower':
            return self._extract_celltower_params(query)
        elif table == 'location':
            return self._extract_location_params(query)
        else:
            return self._extract_events_params(query)
    
    def _extract_events_params(self, query: str) -> Dict[str, Any]:
        """Extract parameters for events table"""
        prompt = f"""Extract search parameters from this events/incidents query.

Query: "{query}"

JSON format:
{{
  "location": "city or country name",
  "event_type": "bombing/protest/fire/crime/attack/etc or null",
  "date_expression": "date phrase like 'last week', '2024', 'yesterday' or null",
  "search_terms": ["keyword1", "keyword2"]
}}

Respond JSON only:"""

        return self._call_ollama_json(prompt)
    
    def _extract_vessels_params(self, query: str) -> Dict[str, Any]:
        """Extract parameters for vessels table"""
        prompt = f"""Extract search parameters from this ships/vessels query.

Query: "{query}"

JSON format:
{{
  "location": "destination or location",
  "vessel_name": "ship name or null",
  "destination": "port/location or null",
  "mmsi": "MMSI number or null",
  "country_code": "country code or null",
  "date_expression": "date phrase or null"
}}

Respond JSON only:"""

        return self._call_ollama_json(prompt)
    
    def _extract_wifi_params(self, query: str) -> Dict[str, Any]:
        """Extract parameters for wifi table"""
        prompt = f"""Extract search parameters from this WiFi/wireless query.

Query: "{query}"

JSON format:
{{
  "location": "city or country",
  "country_code": "country code like IRN, USA, etc or null",
  "ssid": "network name or null",
  "search_terms": ["keyword1"]
}}

Respond JSON only:"""

        return self._call_ollama_json(prompt)
    
    def _extract_radio_params(self, query: str) -> Dict[str, Any]:
        """Extract parameters for radio table"""
        prompt = f"""Extract search parameters from this radio signals query.

Query: "{query}"

JSON format:
{{
  "location": "country or region",
  "country_code": "country code or null",
  "frequency": "frequency value or null",
  "date_expression": "date phrase or null",
  "search_terms": ["keyword1"]
}}

Respond JSON only:"""

        return self._call_ollama_json(prompt)
    
    def _extract_mobility_params(self, query: str) -> Dict[str, Any]:
        """Extract parameters for mobility table"""
        prompt = f"""Extract search parameters from this mobile/cellular query.

Query: "{query}"

JSON format:
{{
  "location": "city or country",
  "country_code": "country code or null",
  "carrier": "carrier name or null",
  "date_expression": "date phrase or null",
  "search_terms": ["keyword1"]
}}

Respond JSON only:"""

        return self._call_ollama_json(prompt)
    
    def _extract_celltower_params(self, query: str) -> Dict[str, Any]:
        """Extract parameters for celltower table"""
        prompt = f"""Extract search parameters from this cell tower query.

Query: "{query}"

JSON format:
{{
  "location": "city or country",
  "country_code": "country code or null",
  "operator": "operator name or null",
  "date_expression": "date phrase or null",
  "search_terms": ["keyword1"]
}}

Respond JSON only:"""

        return self._call_ollama_json(prompt)
    
    def _extract_location_params(self, query: str) -> Dict[str, Any]:
        """Extract parameters for location table"""
        prompt = f"""Extract search parameters from this infrastructure/location query.

Query: "{query}"

JSON format:
{{
  "location": "city or country",
  "infrastructure_type": "airport/port/railway/powerplant/refinery or null",
  "country_code": "country code or null",
  "search_terms": ["keyword1"]
}}

Respond JSON only:"""

        return self._call_ollama_json(prompt)
    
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
    
    def _call_ollama_json(self, prompt: str) -> Dict[str, Any]:
        """
        Call Ollama API expecting JSON response
        
        Returns:
            Parsed JSON dictionary
        """
        try:
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 150
                    }
                },
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                raise Exception(f"Ollama returned status {response.status_code}")
            
            result = response.json()
            parsed = json.loads(result.get('response', '{}'))
            
            return parsed
            
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON: {e}")
        except Exception as e:
            raise Exception(f"Ollama JSON call failed: {e}")
    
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

