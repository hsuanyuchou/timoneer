#!/usr/bin/env -S uv run --script
#
# /// script
# dependencies = []
# ///
"""
Phase 1 ANOSIM Analysis - Backward Compatibility Wrapper

This script has been refactored into modular components.
It now redirects to the orchestrator script that runs all analyses.

New structure:
- scripts/anosim_lib.py - Shared utilities
- scripts/anosim_composition.py - Composition matrix builder
- scripts/analyze-anosim-aggregated.py - Aggregated analysis
- scripts/analyze-anosim-temporal-snapshot.py - Temporal snapshot (R(t))
- scripts/analyze-anosim-temporal-cumulative.py - Temporal cumulative (T=0 to T)
- scripts/analyze-phase1-anosim-all.py - Orchestrator (runs all three)

For individual analyses, run the specific script directly.
For backward compatibility, this script redirects to the orchestrator.
"""

import subprocess
import sys
from pathlib import Path


def main():
    print("=" * 70)
    print("DEPRECATION NOTICE")
    print("=" * 70)
    print("This script has been refactored into modular components.")
    print("Redirecting to: analyze-phase1-anosim-all.py")
    print()
    print("For individual analyses, use:")
    print("  - scripts/analyze-anosim-aggregated.py")
    print("  - scripts/analyze-anosim-temporal-snapshot.py")
    print("  - scripts/analyze-anosim-temporal-cumulative.py")
    print("=" * 70)
    print()

    # Redirect to orchestrator
    orchestrator = Path(__file__).parent / "analyze-phase1-anosim-all.py"
    result = subprocess.run(["uv", "run", str(orchestrator)] + sys.argv[1:])
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
