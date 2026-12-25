import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import uzorth as U  # noqa: E402

SRC = ["To‘g‘ri javob: O‘zbekiston, ma’no", "go‘zal", "bog‘", "a", "Sh ch"]


def test_sites():
    s = U.find_sites(SRC)
    assert [(x.field, x.letter) for x in s] == [(0, "o"), (0, "g"), (0, "O"), (1, "o"), (2, "g")]


def test_apostrophe_forms_only_change_marks():
    sites = U.find_sites(SRC)
    for c, mark in U.APOSTROPHE_FORMS.items():
        out = U.apostrophe(SRC, sites, c)
        assert out[0] == f"To{mark}g{mark}ri javob: O{mark}zbekiston, ma’no"  # tutuq untouched
        assert out[4] == "Sh ch"
        assert U.diff_only_at_sites(SRC, out, sites, 2) == []
        assert [U.round_trip(x) for x in out] == U.apostrophe(SRC, sites, "C1")


def test_c7_letters_and_sh_ch_untouched():
    sites = U.find_sites(SRC)
    out = U.new_alphabet_og(SRC, sites)
    assert out[0] == "Töğri javob: Özbekiston, ma’no"
    assert out[1] == "gözal" and out[2] == "boğ" and out[4] == "Sh ch"
    assert U.diff_only_at_sites(SRC, out, sites, 1) == []


def test_mixed_is_reproducible():
    sites = U.find_sites(SRC)
    a = U.mixed(SRC, sites, 7)
    b = U.mixed(SRC, sites, 7)
    assert a == b


def test_noise_floor_adds_exactly_k_spaces():
    c1 = U.apostrophe(SRC, U.find_sites(SRC), "C1")
    out, chosen = U.noise_floor(c1, 2, 7)
    assert len(chosen) == 2
    assert sum(map(len, out)) - sum(map(len, c1)) == 2
    assert [x.replace("  ", " ") for x in out] == c1


def test_position_map_and_boundaries_unit():
    import pipeline as P
    # NF: inserted space maps onto the C1 position where it was inserted
    m = P._c1_position_map("ab cd", "ab  cd")
    assert m[3] == 3 and m[4] == 3 and m[6] == 5
    # C7: "oʻ" (2 chars) -> "ö" (1 char)
    m = P._c1_position_map("toʻg", "tög")
    assert m[1] == 1 and m[2] == 3 and m[3] == 4
    assert P._edit_distance([1, 2, 3], [1, 4, 3]) == 1
