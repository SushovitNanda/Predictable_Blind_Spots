"""LaTeX for Appendix K (forecasting blind spots), from the outputs of scripts/blindspot_forecast.py.

  python scripts/forecast_appendix_tables.py    # -> results/all_models/forecast/appendix_block.tex

The block was pasted into report/main.tex on 5 Dec 2026 (the attacker, wording and paraphrase tables there).
"""
import json

import pandas as pd

import _common  # noqa: F401
from _common import ROOT

FC = ROOT / "results" / "all_models" / "forecast"
BS = chr(92)
d = json.load(open(FC / "forecast.json", encoding="utf-8"))
RULES = [("error", "Final"), ("author", "Author"), ("intersection", "Strict"), ("union", "Lenient")]
ENS = [("best closed model per developer", "Best closed model of each developer (4)"),
       ("three strongest closed models", "Three strongest closed models"),
       ("all closed models", "All 9 closed models"),
       ("best closed model per developer; attacker on original, defender on paraphrase",
        "Best of each developer; attacker on original, defender on paraphrase")]


def f(x):
    return f"{x:.2f}"


def p(x, n):
    if n == 0:
        return "--"
    return "$<$0.001" if x < 0.001 else f"{x:.3f}"


L = []
L.append(BS + "section{Forecasting Blind Spots (Exploratory)}")
L.append(BS + "label{app:forecast}")
L.append("")
L.append("These analyses were added after the final results were known (Appendix~" + BS + "ref{app:deviations}). They use "
         "the balanced runs (runs 1--2, single prompt) of all 20 models and are repeated under the four label rules. "
         "Code: " + BS + "code{scripts/blindspot" + BS + "_forecast.py}; outputs: " + BS +
         "code{results/all" + BS + "_models/forecast/}.")
L.append("")
# attacker table
L.append(BS + "begin{table}[H]")
L.append(BS + "centering" + BS + "footnotesize")
L.append(BS + "caption{Attacker's choice. The attacker ranks the 30 controls by how often the 11 open-weight models "
         "missed them and takes the top five. A defender ensemble of closed-weight models finds a flaw when any member "
         "reports it. Detection: share of removed-control occasions (wording $" + BS + "times$ run) found, over all "
         "controls, over the attacker's five and over five controls with the same tier mix. Misses: the ensemble's "
         "missed occasions that fall in the top five, of all its missed occasions. $p$: share of all five-control sets "
         "(or of those with the same tier mix) that hold at least as many of the misses.}")
L.append(BS + "label{tab:attacker}")
L.append(BS + "setlength{" + BS + "tabcolsep}{3.5pt}")
L.append(BS + "begin{tabular}{p{5.6cm}rrrrrr}")
L.append(BS + "toprule")
L.append(" & " + BS + "multicolumn{3}{c}{Detection} & & " + BS + "multicolumn{2}{c}{$p$} " + BS + BS)
L.append(BS + "cmidrule(lr){2-4}" + BS + "cmidrule(lr){6-7}")
L.append("Defender ensemble & All & Top five & Tier-matched & Misses & Any five & Tier mix " + BS + BS)
L.append(BS + "midrule")
for key, name in RULES:
    a = d[key]["attacker"]
    top = ", ".join(a[ENS[0][0]]["attacker_top_k"])
    L.append(BS + "multicolumn{7}{l}{" + BS + "textit{" + name + " labels; attacker's top five: " + top + "}} " + BS + BS)
    for ek, en in ENS:
        s = a[ek]
        n = int(round(s["ensemble_missed_occasions_total"]))
        extra = ""
        if ek.endswith("paraphrase") and s["attacker_top_k"] != a[ENS[0][0]]["attacker_top_k"]:
            extra = " (top five: " + ", ".join(s["attacker_top_k"]) + ")"
        L.append(BS + "quad " + en + extra + " & " + f(s["detection_all"]) + " & " + f(s["detection_top_k"]) + " & "
                 + f(s["detection_tier_matched"]) + " & " + f"{int(round(s['ensemble_missed_occasions_in_top_k']))}/{n}"
                 + " & " + p(s["p_exact_random_k"], n) + " & " + p(s["p_exact_tier_matched_k"], n) + " " + BS + BS)
L.append(BS + "bottomrule")
L.append(BS + "end{tabular}")
L.append(BS + "end{table}")
L.append("")
# wording by control
w = pd.read_csv(FC / "wording_by_control.csv")
w = w[w["shift"].abs() >= 0.095].sort_values("shift")
L.append(BS + "begin{table}[H]")
L.append(BS + "centering" + BS + "small")
L.append(BS + "caption{Controls whose detection changed by 0.10 or more between the original wording and the "
         "paraphrase (all 20 models, removed state, runs 1--2, final labels). Lower / higher: number of models whose "
         "detection rate fell / rose. Sign test, two-sided, not adjusted.}")
L.append(BS + "label{tab:wording_ctl}")
L.append(BS + "begin{tabular}{llrrrrr}")
L.append(BS + "toprule")
L.append("Control & Tier, category & $H$ original & $H$ paraphrase & Lower & Higher & Sign test $p$ " + BS + BS)
L.append(BS + "midrule")
for r in w.itertuples():
    L.append(f"{r.control} & {r.tier}, {r.category} & {f(r.H_original)} & {f(r.H_paraphrase)} & {r.n_down} & {r.n_up} & "
             f"{r.sign_p:.3f} " + BS + BS)
L.append(BS + "bottomrule")
L.append(BS + "end{tabular}")
L.append(BS + "end{table}")
L.append("")
# paraphrase union
L.append(BS + "begin{table}[H]")
L.append(BS + "centering" + BS + "small")
L.append(BS + "caption{Two runs of one model: the share of removed (and intact) controls reported by at least one of "
         "the two runs, when both runs read the same wording or one reads the original and one the paraphrase "
         "(mean over models and controls). Difference: cross minus same wording for removed controls, with a "
         "bootstrap interval over controls.}")
L.append(BS + "label{tab:paraphrase_union}")
L.append(BS + "begin{tabular}{lrrrlrrr}")
L.append(BS + "toprule")
L.append(" & " + BS + "multicolumn{4}{c}{Removed controls} & " + BS + "multicolumn{3}{c}{Intact controls} " + BS + BS)
L.append(BS + "cmidrule(lr){2-5}" + BS + "cmidrule(lr){6-8}")
L.append("Label rule & One run & Same & Cross & Difference [95" + BS + "% CI] & One run & Same & Cross " + BS + BS)
L.append(BS + "midrule")
for key, name in RULES:
    r, i = d[key]["paraphrase"]["removed"], d[key]["paraphrase"]["intact"]
    L.append(f"{name} & {f(r['single'])} & {f(r['same_wording_union'])} & {f(r['cross_wording_union'])} & "
             f"{f(r['diff'])} [{f(r['diff_lo'])}, {f(r['diff_hi'])}] & {f(i['single'])} & "
             f"{f(i['same_wording_union'])} & {f(i['cross_wording_union'])} " + BS + BS)
L.append(BS + "bottomrule")
L.append(BS + "end{tabular}")
L.append(BS + "end{table}")
L.append("")
L.append(BS + "begin{figure}[H]")
L.append(BS + "centering")
L.append(BS + "includegraphics[width=0.52" + BS + "linewidth]{fig_main_tier_price.png}")
L.append(BS + "caption{Detection margin $" + BS + "Delta = H - F$ by flaw tier for the three price tiers (balanced runs, "
         "final labels).}")
L.append(BS + "label{fig:tierprice}")
L.append(BS + "end{figure}")
out = "\n".join(L).replace("-0.00", "0.00").replace("[-", "[" + BS + "ensuremath{-}").replace(" -0", " " + BS + "ensuremath{-}0")
(FC / "appendix_block.tex").write_text(out + "\n", encoding="utf-8")
print(f"{len(out.splitlines())} lines -> {FC / 'appendix_block.tex'}")
