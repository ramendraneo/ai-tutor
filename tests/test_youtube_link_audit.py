from collections import Counter
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _python_sources():
    return list((PROJECT_ROOT / "tutor").rglob("*.py"))


def test_no_known_reused_placeholder_youtube_id_remains_in_source():
    text = "\n".join(path.read_text(encoding="utf-8") for path in _python_sources())
    assert "0kFhyb2KqR8" not in text


def test_direct_youtube_video_ids_are_not_reused_across_unrelated_topics():
    urls = []
    for path in _python_sources():
        urls.extend(re.findall(r"https?://(?:www\.)?youtube\.com/watch\?v=([^&\s\"']+)",
                               path.read_text(encoding="utf-8")))
    duplicates = {video_id: count for video_id, count in Counter(urls).items() if count > 1}
    assert not duplicates, f"A direct YouTube video ID is reused: {duplicates}"


def test_cme295_lecture_video_mapping_matches_stanford_2026_syllabus():
    source = (PROJECT_ROOT / "tutor/cme295_pathway.py").read_text(encoding="utf-8")
    expected = {
        "cme_l1": "114i2Kz-LZA",
        "cme_l2": "GaIeu3npx04",
        "cme_l3": "S3bCDcJhz4s",
        "cme_l4": "3Vaj0Oka_t4",
        "cme_l5": "25KIyaeI_Fg",
        "cme_l6": "nU2a2lm6vDE",
        "cme_l7": "uoSynlTDyMs",
        "cme_l8": "rkByitBwAQo",
        "cme_l9": "gx4J9WvG1cY",
    }
    for unit_id, video_id in expected.items():
        match = re.search(r'"id":\s*"' + re.escape(unit_id) + r'"([\s\S]*?)"video":\s*"https://www\.youtube\.com/watch\?v=([^"]+)"', source)
        assert match, f"No direct video is configured for {unit_id}"
        assert match.group(2) == video_id, f"Incorrect CME295 video for {unit_id}: {match.group(2)}"
