import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bb  # noqa: E402

EXC = {("buffalo'dan", 7), ("o'shannessi", 1)}


def test_canonicalise_keeps_exceptions_and_tutuq():
    t = "WNED Buffalo'dan ko'p ma'lumot, Devid O'Shannessi to'g'ri"
    c, n_og, n_exc = bb.canonicalise(t, EXC)
    assert c == "WNED Buffalo'dan koʻp ma'lumot, Devid O'Shannessi toʻgʻri"
    assert (n_og, n_exc) == (3, 2)


def test_conditions_change_only_og_sites():
    item = {"item_id": 7, "fields": [bb.canonicalise("ko'p Radio'da ma'no to'g'ri", {("radio'da", 5)})[0],
                                     "o'n", "bir", "ikki", "uch"]}
    sites = bb.U.find_sites(item["fields"])
    for cond in ["C2", "C3", "C4", "C5", "C6", "C7"]:
        f, _ = bb.build_condition(item, cond)
        assert "Radio'da" in f[0] and "ma'no" in f[0]
        assert not bb.U.diff_only_at_sites(item["fields"], f, sites, 1 if cond == "C7" else 2)
