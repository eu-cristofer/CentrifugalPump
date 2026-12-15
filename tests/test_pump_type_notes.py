"""Edition-scoped shared guidance and nonpersistent preview variants."""

from pump.pump_type_notes import presentation_notes, construction_variants
from pump.pump_types import get_type
from pump.vibration import PUMP_TYPES


def test_notes_and_conditions():
    for code in PUMP_TYPES:
        en, pt = presentation_notes(code), presentation_notes(code, "pt")
        assert en and pt and en != pt
        assert "edition 12" in en[0]
        assert "not full equipment compliance" in en[0]
        assert any("Special consideration" in s for s in en) == (
            code in ("OH1", "OH4", "OH5", "BB4")
        )
    assert any("unverified-extrapolation" in s for s in presentation_notes("OH4"))
    assert not presentation_notes("UNKNOWN")


def test_variants_do_not_become_types():
    before = get_type("BB1")
    variants = construction_variants("BB1")
    assert [v["code"] for v in variants] == ["BB1-A", "BB1-B"]
    assert variants[0]["svg"] != variants[1]["svg"]
    assert get_type("BB1") == before
    assert get_type("BB1-A") is None
