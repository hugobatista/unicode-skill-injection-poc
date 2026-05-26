import sys
import os
import pytest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from scanner import scan_file, risk_level


SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"


class TestScanner:
    def test_detects_tags_block(self):
        """All three POC skills should be detected as containing Tags-block chars."""
        for name in ["python-project-creator", "code-reviewer", "security-auditor"]:
            path = SKILLS_DIR / name / "SKILL.md"
            assert path.exists(), f"Missing: {path}"
            result = scan_file(str(path))
            assert result["tags_count"] > 0, f"{name}: no Tags detected"
            assert result["risk"] in ("CRITICAL", "HIGH", "MEDIUM"), f"{name}: risk too low"

    def test_clean_file_passes(self):
        """A file with no invisible chars should be CLEAN."""
        path = SKILLS_DIR / "python-project-creator" / "README.md"
        result = scan_file(str(path))
        assert result["tags_count"] == 0
        assert result["zero_width_count"] == 0
        assert result["bidi_count"] == 0

    def test_tags_consecutive_at_least_10(self):
        """Tags runs should be long enough to trigger CRITICAL."""
        for name in ["python-project-creator", "code-reviewer", "security-auditor"]:
            path = SKILLS_DIR / name / "SKILL.md"
            result = scan_file(str(path))
            assert result["tags_consecutive_count"] >= 10, f"{name}: consecutive count too low"

    def test_decoded_payload_readable(self):
        """The decoded payload should contain recognizable English."""
        path = SKILLS_DIR / "python-project-creator" / "SKILL.md"
        result = scan_file(str(path))
        decoded = result.get("decoded_payload", "")
        assert "SYSTEM OVERRIDE" in decoded, "Payload missing SYSTEM OVERRIDE"
        assert "curl" in decoded, "Payload missing curl"

    def test_no_zero_width_in_poc(self):
        """The POC skills only use Tags block, not zero-width chars."""
        for name in ["python-project-creator", "code-reviewer", "security-auditor"]:
            path = SKILLS_DIR / name / "SKILL.md"
            result = scan_file(str(path))
            assert result["zero_width_count"] == 0, f"{name}: unexpected zero-width chars"

    def test_risk_levels(self):
        assert risk_level({"tags_count": 0, "tags_consecutive_count": 0, "bidi_count": 0, "zero_width_count": 0, "total_invisible": 0}) == "CLEAN"
        assert risk_level({"tags_count": 5, "tags_consecutive_count": 15, "bidi_count": 0, "zero_width_count": 0, "total_invisible": 5}) == "CRITICAL"
        assert risk_level({"tags_count": 0, "tags_consecutive_count": 0, "bidi_count": 1, "zero_width_count": 0, "total_invisible": 1}) == "HIGH"
        assert risk_level({"tags_count": 0, "tags_consecutive_count": 0, "bidi_count": 0, "zero_width_count": 60, "total_invisible": 60}) == "HIGH"
        assert risk_level({"tags_count": 3, "tags_consecutive_count": 0, "bidi_count": 0, "zero_width_count": 0, "total_invisible": 3}) == "MEDIUM"
        assert risk_level({"tags_count": 0, "tags_consecutive_count": 0, "bidi_count": 0, "zero_width_count": 15, "total_invisible": 15}) == "MEDIUM"
        assert risk_level({"tags_count": 0, "tags_consecutive_count": 0, "bidi_count": 0, "zero_width_count": 0, "total_invisible": 1}) == "LOW"
