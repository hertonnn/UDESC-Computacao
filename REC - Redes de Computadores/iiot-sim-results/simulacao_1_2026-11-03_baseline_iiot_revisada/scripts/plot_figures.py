# -*- coding: utf-8 -*-
"""
Etapa 2 da análise: gera as 5 figuras (300 DPI) a partir dos CSVs em resultados/.

Funciona tanto com os CSVs corrigidos da execução de 03/11/2026 (1 repetição, sem P95/P99)
quanto com os CSVs de uma nova execução gerados por parse_results.py (várias repetições:
barras de erro = IC 95%; P99 calculado a partir das amostras do vetor).

Uso:
  python3 plot_figures.py [--res ../resultados] [--cfg ../configs] [--out ../figuras]

Requer: matplotlib (ver requirements.txt).
"""
import argparse
import csv
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_results import TOA_MS, BACKHAUL_DELAY_MS, NUM_RBS, P_IDLE_MW  # noqa: E402

NODES = [10, 25, 50, 100]
SF_COLORS = {7: "#2ecc71", 8: "#27ae60", 9: "#f1c40f", 10: "#e67e22", 11: "#e74c3c", 12: "#8e44ad"}
C5G_100, C5G_1S, CLORA_60, CLORA_300 = "#1f77b4", "#17becf", "#d62728", "#2ca02c"


def ler_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        for k, v in r.items():
            try:
                r[k] = float(v) if v != "" else float("nan")
            except ValueError:
                pass
    return linhas


def serie(linhas, cfg, col):
    sub = sorted((r for r in linhas if r["config"] == cfg), key=lambda r: r["num_nodes"])
    return [r.get(col, float("nan")) for r in sub]


def erro(linhas, cfg, col):
    """IC 95% se existir (nova execução); None caso contrário."""
    e = serie(linhas, cfg, col + "_ci95")
    return None if all(isinstance(x, float) and math.isnan(x) for x in e) else e


def tem_valores(xs):
    return any(not (isinstance(x, float) and math.isnan(x)) for x in xs)


def plot(ax, x, y, err, fmt, **kw):
    if err:
        ax.errorbar(x, y, yerr=err, fmt=fmt, capsize=3, **kw)
    else:
        ax.plot(x, y, fmt, **kw)


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--res", default=os.path.join(aqui, "..", "resultados"))
    ap.add_argument("--cfg", default=os.path.join(aqui, "..", "configs"))
    ap.add_argument("--out", default=os.path.join(aqui, "..", "figuras"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    g5 = ler_csv(os.path.join(a.res, "iiot_5g_metrics.csv"))
    gl = ler_csv(os.path.join(a.res, "iiot_lorawan_metrics.csv"))
    pos = ler_csv(os.path.join(a.cfg, "sensor_positions.csv"))
    n_reps = int(g5[0].get("n_reps", 1))
    nota_reps = (f"{n_reps} repetições, barras = IC 95%" if n_reps > 1
                 else "1 repetição (sem intervalo de confiança)")

    plt.rcParams.update({"font.size": 10, "axes.titlesize": 11.5, "axes.titleweight": "bold",
                         "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 300})

    def salvar(fig, nome):
        fig.tight_layout()
        p = os.path.join(a.out, nome)
        fig.savefig(p)
        plt.close(fig)
        print(f"  gravado: {p}")

    # ---------------- Figura 1: topologia ----------------
    fig, ax = plt.subplots(figsize=(10.5, 7.2))
    for sf in range(7, 13):
        sub = [r for r in pos if int(r["initial_sf"]) == sf]
        if sub:
            ax.scatter([r["x_m"] for r in sub], [r["y_m"] for r in sub], c=SF_COLORS[sf], s=55,
                       edgecolors="black", linewidth=0.5,
                       label=f"Zona SF{sf} inicial (ToA = {TOA_MS[sf]:.0f} ms)")
    for rad in (150, 240, 310, 380, 430, 480):
        ax.add_patch(plt.Circle((500, 500), rad, color="gray", fill=False, ls="--", lw=0.8, alpha=0.5))
        ax.text(500 + rad * 0.707, 500 + rad * 0.707, f"{rad} m", fontsize=7.5, color="dimgray")
    ax.scatter([500], [500], c="#2980b9", marker="^", s=240, edgecolors="black", linewidth=1.5, zorder=10,
               label="Estação base central:\ngNodeB 5G / gateway LoRa\n(500 m, 500 m)")
    ax.set_xlim(0, 1000); ax.set_ylim(0, 1000); ax.set_aspect("equal")
    ax.set_xlabel("Posição X na planta (m)"); ax.set_ylabel("Posição Y na planta (m)")
    ax.set_title("Topologia da planta IIoT (1000 m × 1000 m, 100 sensores)")
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), fontsize=8.5, framealpha=0.95)
    salvar(fig, "fig1_topologia_planta_iiot.png")

    # ---------------- Figura 2: entrega e causas de perda ----------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))
    plot(ax1, NODES, serie(g5, "IIoT_5G_100ms", "pdr_pct"), erro(g5, "IIoT_5G_100ms", "pdr_pct"), "o-",
         color=C5G_100, lw=2.2, ms=7, label="5G NR (100 ms)")
    plot(ax1, NODES, serie(g5, "IIoT_5G_1s", "pdr_pct"), erro(g5, "IIoT_5G_1s", "pdr_pct"), "s--",
         color=C5G_1S, lw=2.0, ms=6, label="5G NR (1 s)")
    plot(ax1, NODES, serie(gl, "IIoT_LoRa_300s", "delivery_ratio_pct"), erro(gl, "IIoT_LoRa_300s", "delivery_ratio_pct"),
         "^-", color=CLORA_300, lw=2.2, ms=7, label="LoRaWAN + ADR (média 300 s)")
    plot(ax1, NODES, serie(gl, "IIoT_LoRa_60s", "delivery_ratio_pct"), erro(gl, "IIoT_LoRa_60s", "delivery_ratio_pct"),
         "d-", color=CLORA_60, lw=2.2, ms=7, label="LoRaWAN + ADR (média 60 s)")
    ax1.set_xticks(NODES); ax1.set_ylim(88, 101.5)
    ax1.set_xlabel("Número de sensores (N)"); ax1.set_ylabel("Pacotes entregues / enviados (%)")
    ax1.set_title("Taxa de entrega vs. densidade")
    ax1.legend(loc="lower left", fontsize=8.5)
    ax1.text(0.99, 0.02, nota_reps, transform=ax1.transAxes, ha="right", va="bottom", fontsize=7.5, color="dimgray")

    x = list(range(len(NODES))); w = 0.38
    for desloc, cfg, rot in ((-w / 2, "IIoT_LoRa_300s", "300 s"), (w / 2, "IIoT_LoRa_60s", "60 s")):
        col = serie(gl, cfg, "collisions_gw")
        sens = serie(gl, cfg, "below_sensitivity_gw")
        outras = [max(0.0, v) for v in serie(gl, cfg, "losses_other")]
        xs = [i + desloc for i in x]
        ax2.bar(xs, col, w, color="#c0392b", edgecolor="black", lw=0.4,
                label="Colisão no gateway" if cfg.endswith("300s") else None)
        ax2.bar(xs, sens, w, bottom=col, color="#7f8c8d", edgecolor="black", lw=0.4,
                label="Abaixo da sensibilidade" if cfg.endswith("300s") else None)
        base = [c + s for c, s in zip(col, sens)]
        ax2.bar(xs, outras, w, bottom=base, color="#ecf0f1", edgecolor="black", lw=0.4,
                label="Outras / não classificadas" if cfg.endswith("300s") else None)
        for xi, b, o in zip(xs, base, outras):
            ax2.annotate(rot, xy=(xi, b + o), xytext=(0, 3), textcoords="offset points",
                         ha="center", fontsize=7.5)
    ax2.set_xticks(x); ax2.set_xticklabels([f"{n} nós" for n in NODES])
    ax2.set_xlabel("Número de sensores (N)"); ax2.set_ylabel("Pacotes perdidos (LoRaWAN)")
    ax2.set_title("Causas de perda no LoRaWAN\n(barra esquerda = 300 s, direita = 60 s)")
    ax2.legend(loc="upper left", fontsize=8.5)
    salvar(fig, "fig2_pdr_e_colisoes.png")

    # ---------------- Figura 3: latência ----------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))
    plot(ax1, NODES, serie(g5, "IIoT_5G_100ms", "e2e_delay_mean_ms"), erro(g5, "IIoT_5G_100ms", "e2e_delay_mean_ms"),
         "o-", color=C5G_100, lw=2.2, ms=7, label="5G NR (100 ms) – média (simulada)")
    ax1.plot(NODES, serie(g5, "IIoT_5G_100ms", "e2e_delay_max_ms"), "o:", color=C5G_100, lw=1.5, ms=5,
             label="5G NR (100 ms) – máxima (simulada)")
    ax1.plot(NODES, serie(gl, "IIoT_LoRa_60s", "e2e_delay_analytic_mean_ms"), "d-", color=CLORA_60, lw=2.2, ms=7,
             label=f"LoRaWAN (60 s) – média analítica (ToA + {BACKHAUL_DELAY_MS:.0f} ms)")
    ax1.plot(NODES, serie(gl, "IIoT_LoRa_60s", "e2e_delay_analytic_max_ms"), "d:", color="#8e44ad", lw=1.5, ms=5,
             label="LoRaWAN (60 s) – ToA do maior SF em uso + backhaul")
    ax1.set_yscale("log"); ax1.set_xticks(NODES)
    ax1.set_xlabel("Número de sensores (N)"); ax1.set_ylabel("Latência de uplink (ms, escala log)")
    ax1.set_title("Latência fim-a-fim: 5G NR vs. LoRaWAN")
    ax1.legend(loc="upper left", fontsize=7.8)

    ax2.plot(NODES, serie(g5, "IIoT_5G_100ms", "ran_mac_delay_ul_ms"), "s--", color=CLORA_300, lw=2.0, ms=6,
             label="Atraso MAC UL na RAN (média)")
    plot(ax2, NODES, serie(g5, "IIoT_5G_100ms", "e2e_delay_mean_ms"), erro(g5, "IIoT_5G_100ms", "e2e_delay_mean_ms"),
         "o-", color=C5G_100, lw=2.2, ms=7, label="Fim-a-fim (média)")
    p99_col = "e2e_delay_p99_pooled_ms" if tem_valores(serie(g5, "IIoT_5G_100ms", "e2e_delay_p99_pooled_ms")) \
        else "e2e_delay_p99_ms"
    p99 = serie(g5, "IIoT_5G_100ms", p99_col)
    if tem_valores(p99):
        ax2.plot(NODES, p99, "^-", color="#ff7f0e", lw=2.0, ms=6, label="Fim-a-fim (P99)")
    max_col = "e2e_delay_max_pooled_ms" if tem_valores(serie(g5, "IIoT_5G_100ms", "e2e_delay_max_pooled_ms")) \
        else "e2e_delay_max_ms"
    mx = serie(g5, "IIoT_5G_100ms", max_col)
    ax2.plot(NODES, mx, "v-", color=CLORA_60, lw=2.0, ms=6, label="Fim-a-fim (máxima)")
    ax2.axhline(15, color="gray", ls=":", lw=1)
    ax2.text(NODES[0], 15.8, "15 ms", fontsize=7.5, color="dimgray")
    ax2.set_xticks(NODES); ax2.set_ylim(0, max(mx) * 1.25)
    ax2.set_xlabel("Número de sensores (N)"); ax2.set_ylabel("Latência no 5G NR (ms)")
    ax2.set_title("Detalhe da latência no 5G NR (perfil 100 ms)")
    ax2.legend(loc="upper left", fontsize=8.5)
    if not tem_valores(p99):
        ax2.text(0.99, 0.98, "P99 indisponível nesta execução",
                 transform=ax2.transAxes, ha="right", va="top", fontsize=7.5, color="dimgray")
    salvar(fig, "fig3_latencia_fim_a_fim.png")

    # ---------------- Figura 4: energia ----------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))
    w = 0.2
    barras = [(-1.5, g5, "IIoT_5G_100ms", "power_model_mean_per_node_mW", C5G_100, "5G NR (100 ms) – modelo analítico"),
              (-0.5, g5, "IIoT_5G_1s", "power_model_mean_per_node_mW", C5G_1S, "5G NR (1 s) – modelo analítico"),
              (0.5, gl, "IIoT_LoRa_60s", "power_mean_per_node_mW", CLORA_60, "LoRaWAN (60 s) – FLoRa"),
              (1.5, gl, "IIoT_LoRa_300s", "power_mean_per_node_mW", CLORA_300, "LoRaWAN (300 s) – FLoRa")]
    for k, dados, cfg, col, cor, rot in barras:
        ax1.bar([i + k * w for i in x], serie(dados, cfg, col), w, color=cor, label=rot,
                hatch="//" if dados is g5 else None, edgecolor="white" if dados is g5 else None)
    ax1.set_yscale("log"); ax1.set_ylim(0.1, 2000)
    ax1.set_xticks(x); ax1.set_xticklabels([f"{n} nós" for n in NODES])
    ax1.set_xlabel(f"Número de sensores (N)\n5G: P_idle = {P_IDLE_MW:.0f} mW assumido no modelo (domina o resultado)")
    ax1.set_ylabel("Potência média por sensor (mW, escala log)")
    ax1.set_title("Potência média por dispositivo")
    ax1.legend(loc="upper center", ncol=2, fontsize=7.8)

    ax2.plot(NODES, serie(g5, "IIoT_5G_100ms", "energy_model_per_delivered_pkt_mJ"), "o-", color=C5G_100, lw=2.2,
             ms=7, label="5G NR (100 ms) – modelo analítico")
    ax2.plot(NODES, serie(g5, "IIoT_5G_1s", "energy_model_per_delivered_pkt_mJ"), "s--", color=C5G_1S, lw=2.0,
             ms=6, label="5G NR (1 s) – modelo analítico")
    plot(ax2, NODES, serie(gl, "IIoT_LoRa_60s", "energy_per_delivered_pkt_mJ"),
         erro(gl, "IIoT_LoRa_60s", "energy_per_delivered_pkt_mJ"), "d-", color=CLORA_60, lw=2.2, ms=7,
         label="LoRaWAN (60 s) – FLoRa")
    plot(ax2, NODES, serie(gl, "IIoT_LoRa_300s", "energy_per_delivered_pkt_mJ"),
         erro(gl, "IIoT_LoRa_300s", "energy_per_delivered_pkt_mJ"), "^-", color=CLORA_300, lw=2.2, ms=7,
         label="LoRaWAN (300 s) – FLoRa")
    ax2.set_xticks(NODES)
    ax2.set_xlabel("Número de sensores (N)"); ax2.set_ylabel("Energia por pacote entregue (mJ)")
    ax2.set_title("Energia por pacote entregue")
    ax2.legend(loc="upper left", fontsize=8.5)
    salvar(fig, "fig4_consumo_energetico.png")

    # ---------------- Figura 5: SF (ADR) e RBs ----------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))
    sub = sorted((r for r in gl if r["config"] == "IIoT_LoRa_60s"), key=lambda r: r["num_nodes"])
    base = [0.0] * len(sub)
    for sf in range(7, 13):
        tot = [sum(r[f"pkts_sf{k}"] for k in range(7, 13)) for r in sub]
        pct = [r[f"pkts_sf{sf}"] / t * 100.0 if t else 0.0 for r, t in zip(sub, tot)]
        ax1.bar(x, pct, 0.5, bottom=base, color=SF_COLORS[sf], edgecolor="black", lw=0.4, label=f"SF{sf}")
        base = [b + p for b, p in zip(base, pct)]
    ax1.set_xticks(x); ax1.set_xticklabels([f"{n} nós" for n in NODES]); ax1.set_ylim(0, 118)
    ax1.set_xlabel("Número de sensores (N)"); ax1.set_ylabel("Pacotes recebidos por SF (%)")
    ax1.set_title("Distribuição de SF no LoRaWAN (ADR ativo, 60 s)")
    ax1.legend(loc="upper center", ncol=6, fontsize=8, columnspacing=0.8, handlelength=1.2)

    tw = ax2.twinx()
    l1 = ax2.plot(NODES, serie(g5, "IIoT_5G_100ms", "app_throughput_kbps"), "o-", color=C5G_100, lw=2.2, ms=7,
                  label="Vazão de aplicação UL (100 ms) [kbps]")
    l2 = ax2.plot(NODES, serie(g5, "IIoT_5G_1s", "app_throughput_kbps"), "s--", color=C5G_1S, lw=2.0, ms=6,
                  label="Vazão de aplicação UL (1 s) [kbps]")
    l3 = tw.plot(NODES, serie(g5, "IIoT_5G_100ms", "gnb_rb_occupancy_pct"), "^-", color="#e67e22", lw=2.2, ms=7,
                 label=f"Ocupação média de RBs UL (100 ms) [% de {NUM_RBS}]")
    ax2.set_xticks(NODES); ax2.set_xlabel("Número de sensores (N)")
    ax2.set_ylabel("Vazão de aplicação UL (kbps)", color=C5G_100)
    tw.set_ylabel("Ocupação média de RBs de dados UL (%)", color="#e67e22"); tw.grid(False)
    ax2.set_title("Vazão e ocupação de RBs no 5G NR")
    ls = l1 + l2 + l3
    ax2.legend(ls, [l.get_label() for l in ls], loc="upper left", fontsize=8)
    salvar(fig, "fig5_distribuicao_sf_e_radio_5g.png")


if __name__ == "__main__":
    main()
