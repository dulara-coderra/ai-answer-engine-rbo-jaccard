#!/bin/sh
# Re-run the whole analysis. Needs python3 with numpy. Edit the path in 01_extract_runs.py (or pass it as $1)
# if the raw workbook has moved.
set -e
cd "$(dirname "$0")"
python3 01_extract_runs.py "$1"
python3 02_within_engine.py
python3 03_pooling_curve.py 300 100     # slow (a few minutes): bootstrap sizes are the two arguments
python3 03b_pooling_difference.py
python3 04_between_engine.py
python3 05_p_sensitivity.py
python3 06_weighted_null.py
python3 07_make_tables.py
python3 08_name_matching_audit.py
