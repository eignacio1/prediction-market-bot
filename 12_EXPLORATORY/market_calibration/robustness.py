"""W170.1 step 3, the post-hoc checks behind RESULT_W170_1.md. EXPLORATORY. usage: robustness.py (reads rows.parquet)."""
from measure import LABELS, Cell, family_names, load


def show(rs) -> str:
    if not rs:
        return "none"
    c = Cell(rs)
    m, se = c.est("diff")
    return f"n={c.N} G={c.G} realized-mid={float(m):+.3f} se={se:.3f}"


def main() -> None:
    rows, _ = load()
    for fam in ["NFL_TOTAL", "NFL_TEAMTOTAL"]:
        mine = [r for r in rows if fam in family_names(r)]
        two_h = {r["game"] for r in mine if r["horizon"] == "2h"}
        for h in ["24h", "30m"]:
            for label, rs in [("all", [r for r in mine if r["horizon"] == h])] + [
                (f"bucket {LABELS[b]}", [r for r in mine if r["horizon"] == h and r["bucket"] == b]) for b in (0, 6)
            ]:
                print(fam, h, label, "| games with a 2h quote:", show([r for r in rs if r["game"] in two_h]),
                      "| other games:", show([r for r in rs if r["game"] not in two_h]))
    top = [r for r in rows if r["horizon"] == "2h" and r["bucket"] == 6 and "NFL_TEAMTOTAL" in family_names(r)]
    one = {}
    for r in top:
        if r["game"] not in one or abs(r["mid"] - 0.95) < abs(one[r["game"]]["mid"] - 0.95):
            one[r["game"]] = r
    wins = sum(r["y"] for r in one.values())
    mean_mid = sum(r["mid"] for r in one.values()) / len(one)
    print(f"survivor cell, one rung per game: {int(wins)}/{len(one)} YES, mean mid {mean_mid:.3f}, "
          f"chance of a clean sweep if the mid is right (games independent) {mean_mid ** len(one):.2f}")


if __name__ == "__main__":
    main()
