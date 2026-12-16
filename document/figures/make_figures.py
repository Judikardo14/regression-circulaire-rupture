"""Figures pédagogiques du document final (matplotlib, vectoriel PDF + PNG)."""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Circle

OUT = pathlib.Path(__file__).resolve().parent
ROOT = OUT.parents[1]
NAVY = "#1f4e79"
RUST = "#b35c2e"
GREY = "#666666"
LIGHT = "#d9e2ec"

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10.5,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.fontsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", dpi=220, bbox_inches="tight")
    pres = ROOT / "presentation" / "figures"
    pres.mkdir(parents=True, exist_ok=True)
    fig.savefig(pres / f"{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print(name)


# ---------------------------------------------------------------- modèle
def fig_modele():
    fig = plt.figure(figsize=(7.4, 3.55))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1.0], wspace=0.28)
    ax = fig.add_subplot(gs[0, 0])
    tau, b1, b2, mu0 = 0.5, 0.8, 3.0, 55.0
    t = np.linspace(0, 1, 400)
    eta = b1 * t + b2 * np.maximum(t - tau, 0)
    mu = mu0 + np.degrees(2 * np.arctan(eta))
    ax.plot(t, mu, color=NAVY, lw=2.4)
    mu_tau = mu0 + np.degrees(2 * np.arctan(b1 * tau))
    ax.axvline(tau, color=RUST, lw=1.4, ls="--")
    ax.plot([tau], [mu_tau], "o", color=RUST, ms=6, zorder=5)
    ax.annotate(r"rupture continue en $\tau$" + "\n(pas de saut)",
                xy=(tau, mu_tau), xytext=(0.53, 78),
                arrowprops=dict(arrowstyle="->", color=RUST, lw=1.2),
                color=RUST, fontsize=9.5)
    ax.text(0.06, 92, r"pente de $\eta$ : $\beta_1$", fontsize=10)
    ax.text(0.60, 218, r"pente de $\eta$ : $\beta_1+\beta_2$", fontsize=10)
    ax.text(0.04, 238, r"$\mu'(t)=2\eta'(t)/(1+\eta(t)^2)$ :"
            "\nl'arctan atténue la rupture", fontsize=9, color=GREY)
    ax.set_xlabel(r"covariable $t$ (temps rescalé)")
    ax.set_ylabel(r"direction moyenne $\mu(t)$ (degrés)")
    ax.set_title("(a) Schéma du modèle", loc="left")
    ax.set_xlim(0, 1)
    ax.set_ylim(40, 265)
    ax.grid(alpha=0.25, lw=0.6)

    # panneau (b) : deux mini-cercles, concentration faible / forte
    rng = np.random.default_rng(20261216)
    mu_dir = np.radians(75)  # direction boussole, sens horaire depuis le nord
    for k, (kappa, titre) in enumerate([(0.7, r"$\kappa$ faible : dispersé"),
                                         (6.0, r"$\kappa$ fort : concentré")]):
        # coordonnées dans le panneau de droite, deux cercles côte à côte
        cx = 0.755 + 0.0 if k == 0 else 0.755
        # on crée deux axes superposés manuellement via inset_axes sur la figure
        left = 0.565 + k * 0.215
        axc = fig.add_axes([left, 0.30, 0.20, 0.52])
        axc.add_patch(Circle((0, 0), 1, fill=False, color=GREY, lw=1.2))
        # échantillon von Mises autour de mu (angle mathématique)
        theta_math = np.pi / 2 - mu_dir
        samp = rng.vonmises(theta_math, kappa, size=28)
        axc.plot(np.cos(samp), np.sin(samp), "o", color=NAVY, ms=3.2,
                 alpha=0.75)
        axc.annotate("", xy=(np.sin(mu_dir), np.cos(mu_dir)), xytext=(0, 0),
                     arrowprops=dict(arrowstyle="->", color=RUST, lw=2))
        axc.text(0, 1.13, "N", ha="center", va="bottom", fontsize=9)
        axc.text(1.13, 0, "E", ha="left", va="center", fontsize=9)
        axc.set_title(titre, fontsize=9.5, pad=14)
        axc.set_xlim(-1.25, 1.25)
        axc.set_ylim(-1.25, 1.35)
        axc.set_aspect("equal")
        axc.axis("off")
    fig.text(0.575, 0.90, r"(b) Observations $y_i$ autour de $\mu$",
             fontsize=11, ha="left", va="bottom")
    fig.text(0.775, 0.16, r"flèche : direction moyenne $\mu$",
             fontsize=9, ha="center", color=RUST)
    save(fig, "fig_modele")


# ---------------------------------------------------------------- Parakou
def fig_parakou():
    clim = pd.read_csv(ROOT / "resultats" / "climatologie_parakou.csv")
    # lissage circulaire sur 31 jours de la climatologie journalière
    d = clim.sort_values("jour_annee")
    x = d["jour_annee"].to_numpy(dtype=float)
    rad = np.radians(d["dir_moy_deg"].to_numpy())
    c, s = np.cos(rad), np.sin(rad)
    w = 15
    def smooth(v):
        ext = np.concatenate([v[-w:], v, v[:w]])
        return np.convolve(ext, np.ones(2 * w + 1) / (2 * w + 1), mode="same")[w:-w]
    lisse = np.degrees(np.arctan2(smooth(s), smooth(c))) % 360
    # dérouler pour éviter le saut 360->0 dans le tracé (valeurs entre ~50 et ~215)
    lisse = np.where(lisse > 300, lisse - 360, lisse)

    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    # zones saisonnières
    ax.axvspan(1, 59, color="#e8c39e", alpha=0.45, lw=0)
    ax.axvspan(335, 365, color="#e8c39e", alpha=0.45, lw=0)
    ax.axvspan(182, 243, color=LIGHT, alpha=0.85, lw=0)
    ax.plot(x, d["dir_moy_deg"], color=GREY, lw=0.7, alpha=0.55,
            label="moyenne par jour de l'année")
    ax.plot(x, lisse, color=NAVY, lw=2.4, label="lissage circulaire (31 jours)")
    ax.axhline(75.4, color=RUST, lw=1.1, ls=":")
    ax.axhline(210.0, color=NAVY, lw=1.1, ls=":")
    ax.axvline(51, color=RUST, lw=1.6, ls="--")
    ax.annotate(r"$\hat\tau$ moyen : jour 51" + "\n(20 février)",
                xy=(51, 122), xytext=(68, 100),
                arrowprops=dict(arrowstyle="->", color=RUST, lw=1.2),
                color=RUST, fontsize=9.5)
    ax.text(30, 268, "harmattan\ndécembre–février\n≈ 75°", ha="center",
            fontsize=9.5, color="#7a4a21")
    ax.text(212, 268, "mousson atlantique\njuillet–août\n≈ 210°", ha="center",
            fontsize=9.5, color=NAVY)
    ax.text(350, 268, "harmattan", ha="center", fontsize=9.5, color="#7a4a21")
    mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août",
            "sept.", "oct.", "nov.", "déc."]
    debuts = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
    ax.set_xticks([d0 + 14 for d0 in debuts])
    ax.set_xticklabels(mois, rotation=0, fontsize=9)
    ax.set_xlim(1, 365)
    ax.set_ylim(0, 320)
    ax.set_yticks([0, 45, 90, 135, 180, 225, 270, 315])
    ax.set_ylabel("direction moyenne du vent (degrés)\n0° = nord, 90° = est, 180° = sud")
    ax.set_title("Parakou (9,25° N ; 2,75° E) : climatologie de la direction du vent, 1981–2025",
                 loc="left", fontsize=11)
    ax.grid(alpha=0.25, lw=0.6)
    ax.legend(loc="lower right", framealpha=0.95)
    save(fig, "fig_parakou")


# ---------------------------------------------------------------- simulations
def fig_simulations():
    res = json.loads((ROOT / "resultats" / "resultats_simulations.json")
                     .read_text())["A"]
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.5), sharex=True)
    styles = {2.0: dict(color=NAVY, marker="o", ls="-"),
              4.0: dict(color=RUST, marker="s", ls="--")}
    for b2, st in styles.items():
        rows = sorted([r for r in res if r["b2"] == b2 and r["kappa"] == 5.0],
                      key=lambda r: r["n"])
        n = np.array([r["n"] for r in rows], dtype=float)
        axes[0].plot(n, [r["rmse"] for r in rows], lw=2, ms=6,
                     label=rf"$\beta_2={int(b2)}$", **st)
        axes[1].plot(n, [r["couverture"] for r in rows], lw=2, ms=6,
                     label=rf"$\beta_2={int(b2)}$", **st)
    # référence n^-1/2 ancrée sur beta2=4, n=100
    nref = np.array([100, 800], dtype=float)
    axes[0].plot(nref, 0.0439 * np.sqrt(100 / nref), color=GREY, lw=1.4,
                 ls=":", label=r"référence $n^{-1/2}$")
    axes[0].set_xscale("log")
    axes[0].set_yscale("log")
    axes[0].set_xticks([100, 200, 400, 800])
    axes[0].set_xticklabels(["100", "200", "400", "800"])
    axes[0].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axes[0].set_xlabel(r"taille d'échantillon $n$")
    axes[0].set_ylabel(r"RMSE de $\hat\tau$")
    axes[0].set_title(r"(a) Erreur d'estimation ($\kappa=5$)", loc="left")
    axes[0].grid(alpha=0.25, lw=0.6, which="both")
    axes[0].legend(framealpha=0.95)

    axes[1].axhline(0.95, color=GREY, lw=1.4, ls=":", label="niveau nominal 0,95")
    axes[1].set_xscale("log")
    axes[1].set_xticks([100, 200, 400, 800])
    axes[1].set_xticklabels(["100", "200", "400", "800"])
    axes[1].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axes[1].set_xlabel(r"taille d'échantillon $n$")
    axes[1].set_ylabel("couverture de l'intervalle profilé")
    axes[1].set_ylim(0.905, 0.965)
    axes[1].set_title(r"(b) Couverture à 95 % ($\kappa=5$)", loc="left")
    axes[1].grid(alpha=0.25, lw=0.6)
    axes[1].legend(framealpha=0.95, loc="lower right")
    fig.tight_layout()
    save(fig, "fig_simulations")


if __name__ == "__main__":
    fig_modele()
    fig_parakou()
    fig_simulations()
