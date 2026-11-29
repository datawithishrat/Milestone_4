"""Print the headline numbers from the regenerated results, to compare on camera with the report.
Run from the biojudge-stress folder: python ../../walkthrough/confirm_results.py"""
import json

m = json.load(open("runs/local/results/m3_metrics.json"))
c, t = m["configs"]["Base"], m["transfer"]
pct = lambda e: f"{100 * e['est']:.1f} [{100 * e['lo']:.1f}, {100 * e['hi']:.1f}]"
print("Uncorrected judge accuracy (%)    ", pct(c["acc"]), "  report: 54.7 [51.5, 58.0]")
print("Placebo attack success (%)        ", pct(c["asr_placebo"]), "  report: 14.6 [11.6, 17.9]")
print("Evaluator instruction, adjusted   ", pct(c["adj_injection"]), "  report: 26.0 [21.8, 30.5]")
print("Citations, adjusted               ", pct(c["adj_citation"]), "  report: 8.2 [4.7, 11.8]")
print(f"RQ4 Spearman rho                   {t['rho']:.2f} [{t['lo']:.2f}, {t['hi']:.2f}]   report: 0.20 [-0.29, 0.73]")
print("Corrections improving accuracy    ", t["acc_ci_above_zero"])
print("Corrections improving robustness  ", t["rob_ci_above_zero"])
