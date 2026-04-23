This readme file was generated on 2026-04-21 by Hsuan-Yu CHOU

# GENERAL INFORMATION

- Title of Dataset: Timoneer Phase 1 Signal Response Characterization
- Authors
  - Hsuan-Yu Chou
    - ORCID: https://orcid.org/0009-0005-6894-9364
    - Institution: Duke University
    - Email: hsuan-yu.chou@duke.edu
  - Xiaowei Yang
    - ORCID: https://orcid.org/0000-0002-0664-3846
    - Institution: Duke University
    - Email: xiaowei.yang@duke.edu
- Date of data collection: 2026-04-17 to 2026-04-20
- Geographic location of data collection: Durham, North Carolina, USA
- Information about funding sources that supported the collection of the data: [TBA]

# SHARING/ACCESS INFORMATION

- Licenses/restrictions placed on the data: [TBA]
- Links to publications that cite or use the data: [TBA]
- Links to other publicly accessible locations of the data: [TBA]
- Links/relationships to ancillary data sets: [TBA]
- Was data derived from another source? Yes
  - Source: Bluesky Discover feed (at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot)
- Recommended citation for this dataset: [TBA]

# DATA & FILE OVERVIEW

## File List

### Root Level

- `README.md`: This file (dataset documentation)
- `create-phase1-accounts.sh`: Bot account creation script
- `generate-env-files-from-credentials.sh`: Environment file generator
- `analyze.sh`: Main analysis pipeline (orchestrates all processing steps)

### `0-raw/`: Raw Experimental Data

- `feed-public.jsonl`: Unauthenticated baseline feed (1 file)
- `feed-bot-{signal}-{replica}.taipei.hsuanyuchou.net.jsonl`: Bot feed logs (65 files)
- `interaction-bot-{signal}-{replica}.taipei.hsuanyuchou.net.jsonl`: Interaction signal logs (60 files, excludes control bots)

Signal codes: `0` (control), `rL` (requestLess), `rM` (requestMore), `cI` (clickthroughItem), `cA` (clickthroughAuthor), `cR` (clickthroughReposter), `cE` (clickthroughEmbed), `iS` (interactionSeen), `iL` (interactionLike), `iR` (interactionRepost), `iC` (interactionReply), `iQ` (interactionQuote), `iX` (interactionShare)

Replica indices: 0-4 (5 replicates per signal type)

### `1-interim/`: Transformed Data (66 TSV files, generated)

- `feed-public.tsv`: Public feed in TSV format
- `feed-bot-{signal}-{replica}.taipei.hsuanyuchou.net.tsv`: Extracted feedContext distributions

Format: Three columns (timestamp, postUri, feedContext) extracted from JSONL logs

### `2-processed/`: Analysis Results (~78 files, generated)

**ANOSIM Statistical Analysis (DV1):**

- `anosim-aggregated.tsv`: Aggregated ANOSIM R statistics (steady-state personalization strength)
- `anosim-temporal-snapshot.tsv`: R(t) at each timepoint (dynamics)
- `anosim-temporal-snapshot.png`: Visualization of R(t) evolution
- `anosim-temporal-cumulative.tsv`: Cumulative R from T=0 to T
- `anosim-temporal-cumulative.png`: Visualization of cumulative R

**Post Reappearance Analysis (DV2):**

- `reappearance-bot-{signal}-{replica}.txt`: Post reappearance analysis for each experimental bot (60 files)

**Temporal Occurrence Analysis:**

- `first-occurrence-bot-{signal}-{replica}.txt`: feedContext first occurrence timestamps (13 files, 1 per signal type)

### `scripts/`: Python Analysis Scripts

**ANOSIM Analysis (modular):**

- `analyze-phase1-anosim-all.py`: Orchestrator (runs all three ANOSIM analyses)
- `analyze-anosim-aggregated.py`: Aggregated ANOSIM only
- `analyze-anosim-temporal-snapshot.py`: Temporal snapshot (R(t) at each timepoint)
- `analyze-anosim-temporal-cumulative.py`: Temporal cumulative (R from T=0 to T)
- `analyze-phase1-anosim.py`: Backward compatibility wrapper (redirects to orchestrator)

**Support Libraries:**

- `data_utils.py`: Shared constants, data loading, and utility functions
- `statistical_tests.py`: Composition matrix builder and statistical tests (ANOSIM, PERMANOVA)

**Data Processing:**

- `extract-feed-contexts.py`: Extract timestamp/URI/feedContext from JSONL
- `analyze-post-reappearance.py`: Analyze post reappearance after interaction
- `extract-first-occurrences.py`: Find first occurrence of each feedContext

## Relationship between files

**Data Flow Pipeline:**

```
0-raw/feed-*.jsonl (raw logs)
    ↓ (Step 1: TSV extraction)
1-interim/feed-*.tsv (feedContext distributions)
    ↓ (Step 4: ANOSIM analysis)
2-processed/anosim-*.tsv (statistical results)
```

**Parallel Processing:**

- Step 2 (reappearance): `0-raw/feed-*.jsonl` + `0-raw/interaction-*.jsonl` → `2-processed/reappearance-*.txt`
- Step 3 (first occurrence): `1-interim/feed-*.tsv` → `2-processed/first-occurrence-*.txt`

**Dependencies:**

- `1-interim/` files must exist before running ANOSIM analysis
- `0-raw/` files must exist before running any processing step
- All steps are automated via `./analyze.sh`

## Additional related data collected that was not included in the current data package

- Account credentials (`.env.account.*` files, excluded for security)
- Bot account metadata (DIDs, creation timestamps)
- Raw API responses beyond feed and interaction logs

## Are there multiple versions of the dataset?

No. This is the complete Phase 1 dataset from the single experimental run (2026-04-17 to 2026-04-20).

# METHODOLOGICAL INFORMATION

## Description of methods used for collection/generation of data

**Experimental Design:**

- **Type:** Between-subjects completely randomized design (CRD)
- **Independent Variable:** Interaction signal type (13 levels: 1 control + 12 experimental)
- **Dependent Variables:**
  - DV1: Feed composition (measured via ANOSIM with Bray-Curtis dissimilarity)
  - DV2: Post reappearance behavior (binary: reappeared/not reappeared)
- **Sample Size:** 66 accounts (65 bots + 1 public observer)
  - Control group: 5 bots (signal type `0`)
  - 12 experimental groups: 5 bots each (signals: rL, rM, cI, cA, cR, cE, iS, iL, iR, iC, iQ, iX)
  - Public baseline: 1 unauthenticated observer
- **Temporal Design:** 178 timepoints, 30-minute intervals, 3.7 days total duration

**Data Collection Procedure:**

1. **Bot Setup:** Create 65 Bluesky accounts with unique credentials
2. **Feed Observation:** Every 30 minutes, each bot:
   - Authenticates via password session
   - Fetches Discover feed (30 posts per request)
   - Logs complete feed response to JSONL
3. **Interaction Signals:** Experimental bots (n=60) send assigned signal to first post matching feedContext pattern `t-pets-blip2`
4. **Control Bots:** 5 control bots observe without sending signals
5. **Public Baseline:** 1 unauthenticated account fetches public feed (no personalization)

**Signal Types Tested:**

- Feed preference: `requestLess`, `requestMore`
- Clickthrough: `clickthroughItem`, `clickthroughAuthor`, `clickthroughReposter`, `clickthroughEmbed`
- Interaction: `interactionSeen`, `interactionLike`, `interactionRepost`, `interactionReply`, `interactionQuote`, `interactionShare`

**Implementation:**

- Platform: Bluesky AT Protocol
- Bot framework: Timoneer (Node.js/TypeScript)
- Execution: Cron-based automation (30-minute intervals)
- Feed URI: `at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot`

## Methods for processing the data

Run the complete analysis pipeline:

```bash
./analyze.sh
```

This executes all processing steps from raw JSONL logs to publication-ready ANOSIM results (~5-7 minutes).

**Processing Pipeline (automated via `./analyze.sh`):**

**Step 1: Format Transformation (JSONL → TSV)**

- Script: `scripts/extract-feed-contexts.py`
- Input: `0-raw/feed-*.jsonl` (126 JSONL files)
- Output: `1-interim/feed-*.tsv` (66 TSV files)
- Operation: Extract timestamp, postUri, feedContext fields into tab-separated format
- Purpose: Convert nested JSON to flat table for statistical analysis

**Step 2: Post Reappearance Analysis (DV2)**

- Script: `scripts/analyze-post-reappearance.py`
- Input: `0-raw/feed-*.jsonl` + `0-raw/interaction-*.jsonl` (pairs for each bot)
- Output: `2-processed/reappearance-bot-*.txt` (60 files, one per experimental bot)
- Operation: For each interaction, check if interacted post reappears in subsequent feeds
- Purpose: Test whether signals act as "read receipts" (prevent post reappearance)

**Step 3: First Occurrence Analysis**

- Script: `scripts/extract-first-occurrences.py`
- Input: `1-interim/feed-*.tsv` (66 TSV files)
- Output: `2-processed/first-occurrence-bot-*.txt` (13 files, one per signal type)
- Operation: Identify timestamp when each feedContext first appeared in feed
- Purpose: Understand temporal dynamics of feed personalization

**Step 4: Composition Statistical Analysis (DV1)**

- Scripts: `scripts/analyze-composition-snapshot.py`, `scripts/analyze-composition-cumulative.py`
- Support: `scripts/data_utils.py` (shared library), `scripts/statistical_tests.py` (test implementations)
- Input: `1-interim/feed-*.tsv` (66 TSV files)
- Output:
  - `2-processed/anosim-aggregated.tsv`: Overall R statistics (steady-state)
  - `2-processed/anosim-temporal-snapshot.tsv/.png`: R(t) at each timepoint
  - `2-processed/anosim-temporal-cumulative.tsv/.png`: Cumulative R from T=0 to T
- Operation:
  1. Build feedContext composition matrices (65 bots × T timepoints × N unique feedContexts)
  2. Compute Bray-Curtis dissimilarity matrices between all bot pairs
  3. Apply ANOSIM test: Compare within-group vs. between-group dissimilarities
  4. Calculate R statistic: R = (r_B - r_W) / (N(N-1)/4), where:
     - r_B = mean rank of between-group dissimilarities
     - r_W = mean rank of within-group dissimilarities
  5. Permutation test (999 permutations) to compute p-values
  6. Temporal analysis: Compute R(t) at each timepoint to observe personalization emergence
- Purpose: Test whether feed compositions cluster by signal type (evidence of personalization)

**Time Estimates:**

- Step 1: ~30 seconds
- Step 2: ~1 minute
- Step 3: ~10 seconds
- Step 4: ~3-5 minutes (ANOSIM is computationally intensive)
- **Total: ~5-7 minutes for complete pipeline**

## Instrument- or software-specific information needed to interpret the data

**Software Requirements:**

- Python 3.12 or later
- `uv` package manager (for PEP 723 script execution)
- Python packages (auto-installed via PEP 723 metadata):
  - `pandas`: Data manipulation
  - `numpy`: Numerical operations
  - `matplotlib`: Visualization
  - `scikit-bio`: ANOSIM implementation

**Python Script Execution:**
All Python scripts use PEP 723 inline dependency declarations:

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas", "matplotlib", "scikit-bio"]
# ///
```

Scripts are directly executable: `./script.py` (no manual dependency installation needed)

**Data Collection Software:**

- Node.js v24.14.1
- pnpm v10.32.1
- TypeScript with ts-node
- Timoneer bot framework (see `../../src/` for source code)

**Operating System:**

- Data collection: Linux 6.17.7-arch1-1 (via cron)
- Analysis scripts: Platform-independent (Linux/macOS/Windows with Python 3.12+)

**File Formats:**

- `.jsonl`: JSON Lines (one JSON object per line)
- `.tsv`: Tab-separated values (UTF-8 encoding)
- `.txt`: Plain text (UTF-8 encoding)
- `.png`: Portable Network Graphics (matplotlib default)

## Environmental/experimental conditions

- **Platform State:** Bluesky Discover algorithm state during April 2026
- **Temporal Context:** 3.7-day observation window (2026-04-17 to 2026-04-20)
- **Feed Algorithm:** Bluesky Discover feed generator (version/commit unknown)
- **Network Conditions:** Standard internet connectivity (no special conditions)

## Quality-assurance procedures performed on the data

**Data Integrity Checks:**

- Missing file detection in `analyze.sh` (warns if expected files absent)
- JSONL validity (malformed JSON causes script failure, none observed)
- Timestamp monotonicity (verified in analysis scripts)
- feedContext consistency (no unexpected null values)

**Statistical Validation:**

- ANOSIM permutation test (999 permutations) for significance testing
- Bray-Curtis dissimilarity (standard ecological distance metric)
- Temporal consistency checks (R(t) should increase over time for personalized signals)

**Known Issues:**

- Some bots may have missing timepoints due to network failures (logged in cron.err)
- feedContext `t-pets-blip2` may not appear in all feeds (expected variance in feed composition)

## People involved with sample collection, processing, analysis and/or submission

- Data Collection: Hsuan-Yu Chou (bot orchestration, experiment design)
- Data Processing: Hsuan-Yu Chou (pipeline development)
- Statistical Analysis: Hsuan-Yu Chou (ANOSIM implementation)

# DATA-SPECIFIC INFORMATION

## For: 0-raw/feed-\*.jsonl

**Format:** JSON Lines (one JSON object per line)

**Number of files:** 66 (65 bots + 1 public)

**Lines per file:** Varies (typically ~30 posts × 178 timepoints = ~5340 lines per file)

**Variable List:**

- `uri`: Post URI (string, format: `at://did:plc:{did}/app.bsky.feed.post/{rkey}`)
- `feedContext`: Feed context label (string, algorithm-provided metadata)
- `timestamp`: Feed fetch timestamp (ISO 8601 string)
- Additional fields: post content, author metadata, engagement metrics (see ATProto lexicon)

**Missing data codes:** N/A (incomplete feeds logged as-is)

**Specialized formats:**

- AT Protocol URI scheme: `at://` prefix
- Bluesky DIDs: `did:plc:{base32}` format

## For: 0-raw/interaction-\*.jsonl

**Format:** JSON Lines (one JSON object per line)

**Number of files:** 60 (excludes 5 control bots and 1 public observer)

**Lines per file:** Typically 1 per timepoint (178 total)

**Variable List:**

- `timestamp`: Interaction timestamp (ISO 8601 string)
- `event`: Signal type (string, format: `app.bsky.feed.defs#{signalName}`)
- `feedContext`: Target post feedContext (string)
- `item`: Target post URI (string)
- `reqId`: Request ID (string)

**Missing data codes:** N/A

**Specialized formats:**

- Signal event format: `app.bsky.feed.defs#{signalName}` (ATProto lexicon format)

## For: 1-interim/feed-\*.tsv

**Format:** Tab-separated values (TSV)

**Number of files:** 66

**Number of rows per file:** Varies (~5340 rows per file)

**Variable List:**

1. `timestamp`: Feed fetch timestamp (ISO 8601 string)
2. `postUri`: Post URI (string)
3. `feedContext`: Feed context label (string)

**Missing data codes:**

- Empty string for missing feedContext (rare)

## For: 2-processed/anosim-aggregated.tsv

**Format:** Tab-separated values (TSV)

**Number of rows:** 13 (one per signal type)

**Variable List:**

1. `signal`: Signal type code (string: 0, rL, rM, cI, cA, cR, cE, iS, iL, iR, iC, iQ, iX)
2. `R`: ANOSIM R statistic (float, range: -1 to 1)
3. `p_value`: Permutation test p-value (float, range: 0 to 1)
4. `n`: Sample size (int, always 5 replicates)

**Interpretation:**

- R > 0.5: Strong clustering (strong personalization)
- R > 0.25: Moderate clustering
- R < 0.1: Weak/no clustering
- p < 0.05: Statistically significant

## For: 2-processed/anosim-temporal-snapshot.tsv

**Format:** Tab-separated values (TSV)

**Number of rows:** 13 signal types × T timepoints (typically ~2340 rows)

**Variable List:**

1. `signal`: Signal type code (string)
2. `timepoint`: Time index (int, 0 to T-1)
3. `R`: ANOSIM R statistic at this timepoint (float)
4. `p_value`: Permutation test p-value (float)

## For: 2-processed/anosim-temporal-cumulative.tsv

**Format:** Tab-separated values (TSV)

**Number of rows:** 13 signal types × T timepoints (typically ~2340 rows)

**Variable List:**

1. `signal`: Signal type code (string)
2. `timepoint`: Time index (int, 0 to T-1)
3. `R`: Cumulative ANOSIM R from T=0 to T (float)
4. `p_value`: Permutation test p-value (float)

## For: 2-processed/reappearance-bot-\*.txt

**Format:** Plain text

**Number of files:** 60 (one per experimental bot)

**Content:** Summary statistics of post reappearance behavior

**Sample Output:**

```
Total interactions: 178
Posts that reappeared: 45
Posts that never reappeared: 133
Reappearance rate: 25.3%
```

## For: 2-processed/first-occurrence-bot-\*.txt

**Format:** Plain text

**Number of files:** 13 (one per signal type, aggregated across replicates)

**Content:** List of feedContext labels with first occurrence timestamps

**Sample Output:**

```
t-pets-blip2: 2026-04-13T10:00:00Z
t-news-tech: 2026-04-13T10:30:00Z
t-memes-general: 2026-04-13T11:00:00Z
```
