# Intelligence Query System

Natural language to SQL query system for intelligence database analysis using local LLM (Ollama).

## Overview

This system converts natural language queries into SQL, executes them against a local SQLite intelligence database, and returns structured results. All processing happens locally using Ollama with no cloud dependencies.

## Features

- **Natural Language Processing**: Parse queries like "bombing Kyiv last week"
- **Multi-Table Support**: Events, vessels, locations, radio signals, WiFi, mobility, cell towers
- **Smart Date Parsing**: Understands "yesterday", "last week", "from 1st to 10th July", etc.
- **Complete Logging**: All queries logged to `query_log.txt`
- **Secure**: Parameterized SQL queries prevent injection attacks
- **Local Processing**: Uses Ollama for complete data privacy

## Prerequisites

1. **Python 3.7+**
2. **Ollama** installed and running
3. **llama3.2:3b** model downloaded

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

### Interactive CLI

```bash
python llm_to_sql.py
```

Then enter natural language queries:

```
Query> bombing Netherlands 2024
Query> cargo vessels Black Sea yesterday
Query> airports Paris last month
Query> exit
```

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

1. **date_parser.py** - Converts natural language dates to datetime ranges
2. **llm_parser.py** - Uses Ollama to parse queries into structured JSON
3. **sql_builder.py** - Builds and executes safe SQL queries
4. **query_logger.py** - Logs all queries and results
5. **llm_to_sql.py** - Main CLI interface

### Query Flow

```
User Query
    ↓
[LLM Parser] → Structured JSON
    ↓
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
- Increase timeout in `llm_parser.py` (currently 120s)
- Use simpler queries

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
intelligence.db         # SQLite database with 7 tables
llm_to_sql.py          # Main CLI interface
date_parser.py         # Date expression parser
llm_parser.py          # LLM query parser
sql_builder.py         # SQL query builder
query_logger.py        # Query logger
query_log.txt          # Query log file (auto-created)
requirements.txt       # Python dependencies
create_database.py     # Database setup script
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


