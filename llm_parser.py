"""
LLM Query Parser Module
Uses Ollama to parse natural language queries into structured format
"""

import json
import requests
from typing import Dict, Any, Optional


# Database schema context for LLM
SCHEMA_CONTEXT = """
DATABASE SCHEMA:

1. EVENTS TABLE - Security events, incidents, crimes, disasters
   Columns: edID, title, type, subType, fatalities, dangerScore, metadata, 
            description, location, urls, tags, actors, s2CellID, 
            longitude, latitude, timestamp, countryCode, dataset
   Event Types: Hazard, Criminality, Bombing, Protest, Other
   SubTypes: Fire, Arson, Vandalism, Demonstration, Armed Robbery, IED, 
             Improvised Incendiary Device, Burglary/Theft, Drug Possession

2. RADIO TABLE - Radio frequency signals and communications
   Columns: s2CellID, longitude, latitude, edID, timestamp, dataSet, 
            frequency, countryCode, frequencyBand, metadata
   Use for: radio signals, radio communications, frequency monitoring

3. VESSELS TABLE - Ship tracking and vessel movements (AIS data)
   Columns: vesselID, mmsi, timestamp, positionAccuracy, longitude, latitude,
            trueHeading, imo, callSign, name, shipType, dimension, etaMonth,
            etaDay, etaHour, etaMinute, destination, vendor, s2CellID,
            countryCode, dataset
   Use for: ships, vessels, cargo ships, maritime traffic

4. WIFI TABLE - WiFi access point locations and networks
   Columns: s2CellID, ssID, bssid, longitude, latitude, countryCode, 
            isMobile, status
   Use for: WiFi networks, wireless access points

5. MOBILITY TABLE - Mobile device location and network data
   Columns: edID, s2CellID, sdID, longitude, latitude, timestamp, 
            ipAddress, ipAddressV6, ha, countryCode, cityHASC, carrier, dataSet
   Use for: mobile signals, mobile networks, cellular data

6. CELLTOWER TABLE - Cell tower infrastructure
   Columns: edID, tedID, s2CellID, longitude, latitude, timestamp, radio,
            mcc, net, cell, range, countryCode, operator, dataSet
   Use for: cell towers, cellular infrastructure

7. LOCATION TABLE - Points of interest and infrastructure
   Columns: edID, locID, slocID, metadata, locName, countryCode, locType,
            locSubType, locOperator, locWeb, locPhone, locAddrs, latitude,
            longitude, locSurf, locPol, timestamp, dataset
   Location Types: heliport, small_airport, medium_airport, large_airport,
                   seaport, railway_station, powerplant, oil_refinery,
                   industrial_plant, metro_station
   Use for: airports, ports, seaports, railway stations, metro stations,
            powerplants, refineries, industrial facilities
"""


class LLMQueryParser:
    """Parse natural language queries using Ollama LLM"""
    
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
        Parse natural language query into structured format
        
        Args:
            user_query: Natural language query from user
            
        Returns:
            Dictionary with parsed query structure
            
        Raises:
            Exception: If LLM parsing fails
        """
        prompt = self._build_prompt(user_query)
        
        try:
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.1,  # Low temperature for consistent parsing
                        "num_predict": 150   # Limit response length
                    }
                },
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                raise Exception(f"Ollama API returned status {response.status_code}: {response.text}")
            
            result = response.json()
            
            if 'response' not in result:
                raise Exception(f"Unexpected Ollama response format: {result}")
            
            # Parse JSON response
            parsed_json = json.loads(result['response'])
            
            # Validate required fields
            if 'primary_table' not in parsed_json:
                parsed_json['primary_table'] = 'events'  # Default
            
            return parsed_json
            
        except requests.exceptions.Timeout:
            raise Exception("Ollama API timeout - is Ollama running?")
        except requests.exceptions.ConnectionError:
            raise Exception("Cannot connect to Ollama - is it running on localhost:11434?")
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse LLM JSON response: {e}")
        except Exception as e:
            raise Exception(f"LLM parsing error: {e}")
    
    def _build_prompt(self, user_query: str) -> str:
        """Build prompt for LLM with schema context"""
        return f"""Parse this intelligence query into JSON.

Tables:
- events: bombing, protest, attack, earthquake, crime
- vessels: ships, cargo vessels, maritime
- location: airport, port, railway, metro, powerplant, refinery
- radio: radio signals
- mobility: mobile signals

Query: "{user_query}"

JSON format:
{{
  "primary_table": "events",
  "location": "city/country",
  "event_type": "bombing/protest/attack/null",
  "infrastructure_type": "airport/port/railway/null",
  "date_expression": "last week",
  "search_terms": ["keyword1"]
}}

Respond JSON only:"""
    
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

