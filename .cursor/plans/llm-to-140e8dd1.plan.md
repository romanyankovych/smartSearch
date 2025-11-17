<!-- 140e8dd1-a9c2-45a5-882b-d9f4f751a355 c84fa094-9f00-4426-99ce-3ba185c56b9b -->
# Implement Async Micro-Prompts for LLM Parser V3

## Overview

Transform the LLM parser to use parallel async micro-prompts for each field, improving accuracy from ~58% to ~80-90% while maintaining the same speed.

## Implementation Steps

### 1. Update Dependencies

**File: requirements.txt**

- Add `aiohttp>=3.9.0` for async HTTP requests
- Keep existing `requests>=2.31.0` for backward compatibility

### 2. Transform llm_parser_v2.py to V3 with Async

**File: llm_parser_v2.py** (will be modified in place)

#### 2.1 Update Imports

- Add: `import asyncio`, `import aiohttp`
- Keep: `json`, `requests`, `typing`

#### 2.2 Rename Class

- Rename `LLMQueryParserV2` to `LLMQueryParserV3`
- Update docstring to mention "Micro-prompt parser with async parallel extraction"

#### 2.3 Modify parse_query Method

Change from:

```python
params = self._extract_parameters(user_query, table)
```

To:

```python
params = asyncio.run(self._extract_parameters_async(user_query, table))
```

#### 2.4 Create Async Parameter Extraction Method

Replace `_extract_parameters()` with `_extract_parameters_async()` that dispatches to table-specific async extractors

#### 2.5 Create Micro-Prompt Extractors for Each Table

**Events Table (4 micro-prompts):**

- `_extract_location_async(query)` - Extract location only
- `_extract_event_type_async(query)` - Extract event type only
- `_extract_date_async(query)` - Extract date expression only
- `_extract_keywords_async(query)` - Extract search keywords only

**Vessels Table (6 micro-prompts):**

- `_extract_location_async(query)` - Reuse from events
- `_extract_vessel_name_async(query)` - Extract ship name
- `_extract_destination_async(query)` - Extract port/destination
- `_extract_mmsi_async(query)` - Extract MMSI number
- `_extract_country_code_async(query)` - Extract country code
- `_extract_date_async(query)` - Reuse from events

**WiFi Table (4 micro-prompts):**

- `_extract_location_async(query)` - Reuse
- `_extract_country_code_async(query)` - Reuse
- `_extract_ssid_async(query)` - Extract WiFi network name
- `_extract_keywords_async(query)` - Reuse

**Radio Table (5 micro-prompts):**

- `_extract_location_async(query)` - Reuse
- `_extract_country_code_async(query)` - Reuse
- `_extract_frequency_async(query)` - Extract radio frequency
- `_extract_date_async(query)` - Reuse
- `_extract_keywords_async(query)` - Reuse

**Mobility Table (5 micro-prompts):**

- `_extract_location_async(query)` - Reuse
- `_extract_country_code_async(query)` - Reuse
- `_extract_carrier_async(query)` - Extract carrier name
- `_extract_date_async(query)` - Reuse
- `_extract_keywords_async(query)` - Reuse

**CellTower Table (5 micro-prompts):**

- `_extract_location_async(query)` - Reuse
- `_extract_country_code_async(query)` - Reuse
- `_extract_operator_async(query)` - Extract telecom operator
- `_extract_date_async(query)` - Reuse
- `_extract_keywords_async(query)` - Reuse

**Location Table (4 micro-prompts):**

- `_extract_location_async(query)` - Reuse
- `_extract_infrastructure_type_async(query)` - Extract infrastructure type
- `_extract_country_code_async(query)` - Reuse
- `_extract_keywords_async(query)` - Reuse

#### 2.6 Create Async Ollama API Call

- Add `_call_ollama_async(prompt, max_tokens, temperature)` using aiohttp
- Use `ClientSession` and `ClientTimeout` for proper async handling
- Return stripped response text

#### 2.7 Remove Old Methods

- Delete `_extract_events_params()` (old single prompt version)
- Delete `_extract_vessels_params()` (old single prompt version)
- Delete all old `_extract_*_params()` methods
- Delete `_call_ollama_json()` (no longer needed - micro-prompts use text responses)

#### 2.8 Keep Existing Methods Unchanged

- Keep `_route_to_table()` as-is (keyword routing works great)
- Keep `_call_ollama()` for any sync fallback needs
- Keep `test_connection()`

### 3. Create New Test Script

**File: llm_to_sql_v3.py** (new file, copy from llm_to_sql.py)

- Import: `from llm_parser_v2 import LLMQueryParserV3` (note: file is llm_parser_v2.py but class is V3)
- Change: `self.parser = LLMQueryParserV3()` in IntelligenceQuerySystem.**init**
- Add banner: "V3 - Async Micro-Prompts" in header

### 4. Update Test Scripts

**File: run_tests.py**

- Update import: `from llm_parser_v2 import LLMQueryParserV3`
- Update instantiation: `parser = LLMQueryParserV3()`
- Add note in output: "Testing V3 (Async Micro-Prompts)"

**File: quick_test_v2.py**

- Rename to: `quick_test_v3.py`
- Update imports and class references to V3
- Update title to "V3 Parser"

### 5. Testing & Validation

Run tests to verify:

- Table routing still 100% accurate
- Parameter extraction improved (target 80%+)
- Speed remains ~8 seconds per query
- No async errors or timeouts

## Key Micro-Prompt Design Principles

Each micro-prompt should:

1. Be extremely focused (extract ONE field only)
2. Be 3-5 lines max
3. Include clear rules and examples
4. Return "null" if field not mentioned
5. Use temperature=0.1 for consistency
6. Use max_tokens=20-30 (very short responses)

## Expected Results

- Accuracy: 58% → 80-90%
- Speed: Same (~8 seconds with parallel execution)
- Maintainability: Much easier to debug per-field
- Scalability: Easy to add new fields or tables

## Files Changed

1. `requirements.txt` - Add aiohttp
2. `llm_parser_v2.py` - Transform to V3 with async micro-prompts (400+ lines)
3. `llm_to_sql_v3.py` - New test CLI (copy + modify)
4. `run_tests.py` - Update to use V3
5. `quick_test_v2.py` - Rename and update to V3