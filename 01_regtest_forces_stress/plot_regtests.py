"""Figures: force and stress errors of master and PR cp2k/cp2k#6710 in the regtests with changed references.

Error = default-screening result minus the EPS_SCHWARZ_FORCES 1e-14 result (identical for both builds).
"""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, MultipleLocator

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "mathtext.fontset": "dejavusans"})
HA_BOHR_TO_MEV_A = 51422.067
rows = json.load(open(sys.argv[1]))
LABELS = {"mp2-grad-1__H2O_grad_gpw": "MP2 gradient, H$_2$O\n(mp2-grad-1)",
          "ri-rpa-grad__RI_RPA_grad_MP2_H2O": "RPA gradient, H$_2$O\n(ri-rpa-grad)",
          "mp2-admm-grad__H2O_grad_admm": "MP2+ADMM gradient,\nH$_2$O (mp2-admm-grad)",
          "hfx-periodic__H2O-trunc-auto-md": "HF, H$_2$O\n(hfx-periodic)",
          "admm-4__MD-1": "PBE0+ADMM, CH$_4$\n(admm-4)",
          "hfx-stress__ch4-admm": "PBE0+ADMM, CH$_4$\n(hfx-stress)",
          "hfx-stress__h2o": "PBE0, H$_2$O\n(hfx-stress)",
          "mp2-lr-stress__CH_mp2_lr": "MP2, CH\n(mp2-lr-stress)",
          "ri-laplace-mp2-cubic-2__H2O_dh_stress": "double hybrid, H$_2$O\n(ri-laplace-mp2-cubic-2)"}
style = dict(master=dict(color="#1f4e9c", label="current CP2K master"), pr=dict(color="#d95f02", label="PR #6710"))

def legend(ax, loc):
    ax.legend(loc=loc, frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)

# forces
f = [r for r in rows if "force_err_master" in r]
order = sorted(f, key=lambda r: r["force_err_pr"])
fig, ax = plt.subplots(figsize=(6.3, 3.0))
x = range(len(order))
for k, code in enumerate(("master", "pr")):
    ax.bar([i + (k - 0.5) * 0.38 for i in x], [r[f"force_err_{code}"] * HA_BOHR_TO_MEV_A for r in order], 0.38, **style[code])
ax.set_yscale("log")
ax.set_ylim(1e-3, 1e2)
ax.yaxis.set_major_locator(LogLocator(base=10))
ax.set_xticks(list(x), [LABELS[r["test"]] for r in order], fontsize=7)
ax.set_ylabel("largest force error (meV/Å)")
ax.grid(axis="y", which="major", lw=0.4, color="0.8")
legend(ax, "upper left")
fig.tight_layout()
fig.savefig("fig_force_errors.pdf")

# stress
s = [r for r in rows if "stress_err_master" in r]
fig, ax = plt.subplots(figsize=(6.3, 2.8))
x = range(len(s))
for k, code in enumerate(("master", "pr")):
    ax.bar([i + (k - 0.5) * 0.38 for i in x], [abs(r[f"stress_err_{code}"]) for r in s], 0.38, **style[code])
ax.set_yscale("log")
ax.set_ylim(1e-2, 1e3)
ax.set_xticks(list(x), [LABELS[r["test"]] for r in s], fontsize=7)
ax.set_ylabel("error of $\\frac{1}{3}$Tr $\\sigma$ (bar)")
ax.grid(axis="y", which="major", lw=0.4, color="0.8")
legend(ax, "upper left")
fig.tight_layout()
fig.savefig("fig_stress_errors.pdf")
