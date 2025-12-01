# Intelligence Query System

Natural language to SQL query system for intelligence database analysis using local LLM (Ollama).

## Overview

This system converts natural language queries into SQL, executes them against a local SQLite intelligence database, and returns structured results. All processing happens locally using Ollama with no cloud dependencies.

## Features

- **Natural Language Processing**: Parse queries like "bombing Kyiv last week"
- **Boolean Query Logic**: Understand explicit connectors like "and/or/not" for keyword filters
- **Multi-Table Support**: Events, vessels, locations, radio signals, WiFi, mobility, cell towers
- **Smart Date Parsing**: Timezone-aware `dateparser` core understands "last quarter", "Q1 2023", "from 1st to 10th July", etc.
- **Complete Logging**: All queries logged to `query_log.txt`
- **Secure**: Parameterized SQL queries prevent injection attacks
- **Local Processing**: Uses Ollama for complete data privacy

## Prerequisites

1. **Python 3.7+**
2. **Ollama** installed and running
3. **gemma3:4b** model downloaded (or adjust `--model` if you prefer another)

## Quick Setup

1. **Install dependencies**
   - Install Python 3.7+ and Git.
   - Install Ollama from https://ollama.com/download and make sure the service is running.
2. **Fetch the model**
   - `ollama pull gemma3:4b`
   - Verify it with `ollama list`.
3. **Clone & install**
   - `git clone <repo>`
   - `cd SmartSearch` and run `pip install -r requirements.txt`
4. **Verify assets**
   - Ensure `intelligence.db` is present (or run `python create_database.py` if you want a fresh copy).
5. **Run it**
   - `python -m scripts.manual_query_tester --api-url http://localhost:11434/api/generate --model gemma3:4b`
   - Or run the regression suite with `python run_tests.py`.

### Setup Ollama

```bash
# Ollama should already be running (check with):
curl http://localhost:11434/api/tags

# Model should already be downloaded:
ollama list
# Should show: llama3.2:3b
```

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Verify database exists
ls intelligence.db
```

## Usage

### Run Tests

```bash
python run_tests.py
```

This tests the system against 19 verified sample queries across all 7 tables.

### Example Queries

**Events:**
- `"bombing Kyiv last week"`
- `"protests Minsk yesterday"`
- `"attack Tel Aviv from 10th till 15th of August"`
- `"earthquake Mexico City last year"`
- `"events Berlin last weekend"`

**Vessels:**
- `"cargo vessels Black Sea yesterday"`
- `"ship movements Singapore from 1st till 10th April"`
- `"vessel movements Arctic Ocean yesterday"`

**Infrastructure:**
- `"airports Paris from 1st September till 5th September"`
- `"ports Istanbul last week"`
- `"railway stations Krakow yesterday"`
- `"metro stations New York last night"`
- `"powerplants Tehran last week"`
- `"oil refineries Baku from 3rd to 10th July"`

**Signals:**
- `"mobile signals Donetsk from 21 of September"`
- `"radio signals Baltic Sea from 1st till 12th of September"`

## Database Schema

### Events Table
Security events, incidents, crimes, disasters
- Types: Hazard, Criminality, Bombing, Protest, Other
- Fields: title, type, subType, location, timestamp, coordinates, fatalities, etc.

### Vessels Table
Ship tracking (AIS data)
- Fields: name, mmsi, callSign, destination, timestamp, coordinates

### Location Table
Points of interest and infrastructure
- Types: airport, seaport, railway_station, metro_station, powerplant, oil_refinery
- Fields: locName, locType, locAddrs, coordinates

### Radio Table
Radio frequency signals
- Fields: frequency, frequencyBand, timestamp, coordinates

### Mobility Table
Mobile device location data
- Fields: carrier, cityHASC, timestamp, coordinates

### WiFi Table
WiFi access point locations
- Fields: ssID, bssid, coordinates

### CellTower Table
Cell tower infrastructure
- Fields: operator, radio, timestamp, coordinates

## Query Logging

All queries are automatically logged to `query_log.txt`:

```json
{
  "timestamp": "2025-11-02 14:09:18",
  "user_query": "bombing Netherlands 2024",
  "parsed_data": {...},
  "sql_query": "SELECT ...",
  "result_count": 1,
  "execution_time_seconds": 2.145,
  "success": true
}
```

## Architecture

### Components

1. **utils/date_parser.py** - Converts natural language dates to datetime ranges
2. **parsers/llm_parser.py** - Uses Ollama with 2-step parsing and async micro-prompts (schema-aware)
   - Emits keyword-focused `search_logic` trees when queries contain explicit boolean connectors.
3. **builders/sql_builder.py** - Builds and executes safe SQL queries using the schema registry
   - Renders keyword logic trees into nested SQL `AND`/`OR` groups with escaped LIKE patterns.
4. **utils/query_logger.py** - Logs all queries and results
5. **utils/date_parser.py** - Timezone-aware natural language date parser backed by `dateparser`
6. **config/schema_registry.yaml** / **utils/schema_registry.py** - Shared metadata registry for tables/columns
7. **run_tests.py** - Test runner for system validation
8. **tests/test_samples.py** - Verified test queries plus unit checks for date parsing

### Query Flow (V3: 2-Step with Async Micro-Prompts)

```
User Query
    ↓
[Step 1: Route to Table] → Keyword matching + LLM fallback
    ↓
[Step 2: Extract Parameters] → Parallel async micro-prompts
    ↓                            (location, date, event_type, etc.)
[Date Parser] → Resolve relative dates
    ↓
[SQL Builder] → Generate parameterized SQL
    ↓
[Execute] → Query database
    ↓
[Display] → Format and show results
    ↓
[Logger] → Log everything
```

### How V3 Parser Works

1. **Table Routing** (Step 1):
   - Uses keyword matching for fast, accurate routing
   - Falls back to LLM only if keywords ambiguous
   - Achieved 100% table routing accuracy

2. **Parameter Extraction** (Step 2):
   - Breaks down into separate micro-prompts for each field
   - Runs all micro-prompts in parallel using async HTTP
   - Each micro-prompt is strict, minimal, and deterministic (temperature=0.0)
   - Response cleaning removes verbose LLM explanations
   - Examples: location, date, event_type, vessel_name, ssid, frequency, etc.

## Troubleshooting

### "Cannot connect to Ollama"
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not, it should already be running (error message means it is running)
# Port 11434 should be in use
```

### "Model not found"
```bash
# Check available models
ollama list

# Download if needed
ollama pull llama3.2:3b
```

### "No results found"
The query executed successfully but no matching data in database. Try:
- Check date ranges (sample data is from 2022-2024)
- Broaden your search criteria
- Check the generated SQL in output to verify filters

### Timeout Issues
If queries timeout:
- Model might be loading (first query is slower)
- Increase timeout in `parsers/llm_parser.py` (currently 120s)
- Use simpler queries
- With async micro-prompts, first query can take longer as multiple LLM calls run in parallel

## Performance

- **First query**: 10-30s (model loading)
- **Subsequent queries**: 2-5s
- **Database queries**: <100ms
- **Memory usage**: ~4-6 GB (llama3.2:3b model)

## Security

- **No cloud access**: Everything runs locally
- **SQL injection protected**: Parameterized queries only
- **Data privacy**: Intelligence data never leaves your machine
- **Audit trail**: Complete query logging

## Files

```
intelligence.db               # SQLite database with 7 tables
config/schema_registry.yaml   # Declarative table metadata
parsers/llm_parser.py         # V3 LLM query parser (async micro-prompts)
builders/sql_builder.py       # Schema-driven SQL builder
utils/date_parser.py          # Date expression parser
utils/query_logger.py         # Query logger
utils/schema_registry.py      # Registry loader helpers
tests/test_samples.py         # Verified test queries
run_tests.py                  # Test runner / telemetry
query_log.txt                 # Query log file (auto-created)
requirements.txt              # Python dependencies
create_database.py            # Database setup script
README.md                     # This file
```

## Sample Data

The database contains sample intelligence data:
- 10 events (Netherlands, 2022-2024)
- 13 vessel records (Bulgaria, 2022)
- 9 radio logs (Central Asia, Middle East, 2023)
- 7 WiFi records (Iran)
- 9 mobility records (Argentina, 2022)
- 11 cell tower records (South Korea)
- 3 locations (USA airports)

## License

For intelligence and security research purposes.


