"""Patch all chapter files to use pdf_styles import."""
import os, glob

CHAPTERS_DIR = r"c:\Users\ramen\OneDrive\Desktop\ai\notes\01_stats_and_async\chapters"
OLD = "from notes.01_stats_and_async.styles import (\n    STYLES, create_callout, create_math_box, create_styled_table, create_code_block\n)"
NEW = "from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block"

for fp in glob.glob(os.path.join(CHAPTERS_DIR, "chapter*.py")):
    with open(fp, "r", encoding="utf-8") as f:
        content = f.read()
    if OLD in content:
        content = content.replace(OLD, NEW)
        with open(fp, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Patched: {os.path.basename(fp)}")
    else:
        print(f"No match in: {os.path.basename(fp)}")
