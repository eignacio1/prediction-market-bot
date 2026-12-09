"""W152.2: render the tables of RESULT_W152_2.md from results.json (replicate.py output). Prints markdown to stdout."""
import json, sys


def cell(s):
    if not s or not s.get("games"):
        return "0 games"
    iv = " [%+.4f, %+.4f]" % (s["lo90"], s["hi90"]) if "lo90" in s else " (interval withheld, < 5 games)"
    det = "%.4f" % s["detectable"] if s.get("detectable") is not None else "n/a"
    return "%+.4f%s; %d games, %d rows; win %.1f%% vs paid %.1f%%; detectable %s" % (
        s["mean"], iv, s["games"], s["rows"], 100 * s["win_rate"], 100 * s["mean_price_paid"], det)


d = json.load(open(sys.argv[1]))
nfl = d["KXNFLSPREAD"]
print("### NFL spread, primary grid (T3 = start-55 min, T2 = start-465 min)\n")
g = nfl[0]
print("Funnel: %d markets, %d with a two-sided T3 quote, %d lack a T2 quote, %d T3 rows with a move, %d games.\n" % (
    g["markets"], g["t3_two_sided"], g["t2_missing_among_markets"], g["t3_rows_with_move"], g["games_in_family"]))
print("| Rows | Net per contract [90% game-clustered] / n / win vs paid / detectable |\n|---|---|")
for lab, k in (("**The rule: fav >= 80c, YES mid down >= 0.5c (v1 leaf)**", "rule_down"), ("  of which NO-favoured", "rule_down_NOfav"),
               ("  of which YES-favoured", "rule_down_YESfav"), ("Baseline: fav >= 80c, any move", "bin4"),
               ("Baseline, move not down (up + flat)", "bin4_not_down"), ("  not down, NO-favoured", "bin4_not_down_NOfav"),
               ("  up", "bin4_up"), ("  flat", "bin4_flat")):
    print("| %s | %s |" % (lab, cell(g[k])))
print("\n### Sensitivity to the snapshot grid (rule rows)\n\n| T3 / T2 (min before start) | Rule net | Baseline (no move condition) | Not-down |\n|---|---|---|---|")
for x in nfl:
    print("| %d / %d | %s | %s | %s |" % (x["grid"][0], x["grid"][1], cell(x["rule_down"]), cell(x["bin4"]), cell(x["bin4_not_down"])))
print("\n### Transfer: the same v1 rule, 2025-26 game markets (primary grid; description only)\n")
print("| Market | Rows | Rule (down), NO-favoured | Rule (down), YES-favoured | Baseline bin 4 (any move) |\n|---|---|---|---|---|")
for ser, lab in (("KXNBASPREAD", "NBA spread (1-in-3 game sample)"), ("KXNBAGAME", "NBA moneyline"), ("KXNHLSPREAD", "NHL puck line"), ("KXNHLGAME", "NHL moneyline")):
    if ser in d:
        x = d[ser][0]
        print("| %s | %d T3 rows with a move, %d games | %s | %s | %s |" % (lab, x["t3_rows_with_move"], x["games_in_family"], cell(x["rule_down_NOfav"]), cell(x["rule_down_YESfav"]), cell(x["bin4"])))
    else:
        print("| %s | not fetched | | | |" % lab)
