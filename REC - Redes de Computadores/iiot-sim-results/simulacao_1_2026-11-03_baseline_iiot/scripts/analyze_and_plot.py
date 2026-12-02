import os
import re
import glob
import math
import csv
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = "/home/opp_env/iiot-sim/results"
os.makedirs(RESULTS_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. Helper: Parse OMNeT++ .sca files (scalars + histograms)
# ---------------------------------------------------------
def parse_sca(filepath):
    scalars = {}
    histograms = {}
    current_hist = None

    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("scalar "):
                current_hist = None
                # scalar <module> <name> <value>
                m = re.match(r'^scalar\s+(\S+)\s+(".*?"|\S+)\s+(\S+)$', line)
                if m:
                    mod, name, val_str = m.group(1), m.group(2).strip('"'), m.group(3)
                    try:
                        val = float(val_str)
                    except ValueError:
                        val = float("nan")
                    scalars.setdefault((mod, name), []).append(val)
            elif line.startswith("statistic "):
                m = re.match(r'^statistic\s+(\S+)\s+(".*?"|\S+)$', line)
                if m:
                    mod, name = m.group(1), m.group(2).strip('"')
                    current_hist = (mod, name)
                    histograms[current_hist] = {"fields": {}, "bins": []}
                else:
                    current_hist = None
            elif current_hist is not None:
                if line.startswith("field "):
                    parts = line.split()
                    if len(parts) >= 3:
                        try:
                            histograms[current_hist]["fields"][parts[1]] = float(parts[2])
                        except ValueError:
                            pass
                elif line.startswith("bin"):
                    parts = line.split()
                    if len(parts) >= 3:
                        try:
                            edge = float(parts[1])
                            cnt = float(parts[2])
                            if not math.isinf(edge):
                                histograms[current_hist]["bins"].append((edge, cnt))
                        except ValueError:
                            pass
                elif not line.startswith("attr "):
                    current_hist = None
    return scalars, histograms

def hist_percentile(hist_data, q):
    bins = hist_data.get("bins", [])
    if not bins:
        return float("nan")
    total = sum(c for _, c in bins)
    if total <= 0:
        return hist_data["fields"].get("mean", float("nan"))
    target = total * (q / 100.0)
    cum = 0.0
    for edge, cnt in bins:
        cum += cnt
        if cum >= target:
            return edge
    return bins[-1][0]

# ---------------------------------------------------------
# 2. Parse 5G NR Standalone Results (Simu5G)
# ---------------------------------------------------------
sca_5g_dir = "/home/opp_env/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g/results"
rows_5g = []

for cfg, interval_s in [("IIoT_5G_100ms", 0.1), ("IIoT_5G_1s", 1.0)]:
    for N in [10, 25, 50, 100]:
        sca_path = os.path.join(sca_5g_dir, f"{cfg}-N{N}-rep0.sca")
        scalars, hists = parse_sca(sca_path)

        # Packets sent (post-warmup, recorded by UdpBasicApp packetSent:count)
        pkts_sent = 0.0
        for i in range(N):
            vals = scalars.get((f"SingleCell_Standalone.ue[{i}].app[0]", "packetSent:count"), [0.0])
            pkts_sent += vals[0]

        pkts_rcvd = scalars.get(("SingleCell_Standalone.server.app[0]", "packetReceived:count"), [0.0])[0]
        bytes_rcvd = scalars.get(("SingleCell_Standalone.server.app[0]", "packetReceived:sum(packetBytes)"), [0.0])[0]
        pdr_pct = min(100.0, (pkts_rcvd / pkts_sent * 100.0)) if pkts_sent > 0 else 0.0

        # End-to-End Delay from UdpSink histogram (seconds -> ms)
        e2e_hist = hists.get(("SingleCell_Standalone.server.app[0]", "endToEndDelay:histogram"), {"fields": {}, "bins": []})
        e2e_mean_ms = e2e_hist["fields"].get("mean", 0.0) * 1000.0
        e2e_std_ms = e2e_hist["fields"].get("stddev", 0.0) * 1000.0
        e2e_min_ms = e2e_hist["fields"].get("min", 0.0) * 1000.0
        e2e_max_ms = e2e_hist["fields"].get("max", 0.0) * 1000.0
        e2e_p95_ms = hist_percentile(e2e_hist, 95) * 1000.0
        e2e_p99_ms = hist_percentile(e2e_hist, 99) * 1000.0

        # RAN NR MAC & PHY metrics averaged across N UEs
        mac_delays, harq_attempts, harq_err1, mac_loss, sinr_ul, cqi_ul, mac_tput = [], [], [], [], [], [], []
        mac_tx_pkts_total = 0.0
        mac_rx_pkts_total = 0.0
        for i in range(N):
            nrmac = f"SingleCell_Standalone.ue[{i}].cellularNic.nrMac"
            nrphy = f"SingleCell_Standalone.ue[{i}].cellularNic.nrPhy"
            nrch = f"SingleCell_Standalone.ue[{i}].cellularNic.nrChannelModel[0]"

            v = scalars.get((nrmac, "macDelayUl:mean"), [float("nan")])[0]
            if not math.isnan(v): mac_delays.append(v * 1000.0)

            v = scalars.get((nrmac, "harqTxAttemptsUl:mean"), [float("nan")])[0]
            if not math.isnan(v): harq_attempts.append(v)

            v = scalars.get((nrmac, "harqErrorRate_1st_Ul:mean"), [float("nan")])[0]
            if not math.isnan(v): harq_err1.append(v * 100.0)

            v = scalars.get((nrmac, "macPacketLossUl:mean"), [float("nan")])[0]
            if not math.isnan(v): mac_loss.append(v * 100.0)

            v = scalars.get((nrmac, "macThroughputUl:simu5g_rateavg"), [float("nan")])[0]
            if not math.isnan(v): mac_tput.append(v)

            v = scalars.get((nrch, "rcvdSinrUl:mean"), [float("nan")])[0]
            if not math.isnan(v): sinr_ul.append(v)

            v = scalars.get((nrphy, "averageCqiUl:mean"), [float("nan")])[0]
            if not math.isnan(v): cqi_ul.append(v)

            mac_tx_pkts_total += scalars.get((nrmac, "sentPacketToLowerLayer:count"), [0.0])[0]
            mac_rx_pkts_total += scalars.get((nrmac, "receivedPacketFromLowerLayer:count"), [0.0])[0]

        gnb_rb_ul = scalars.get(("SingleCell_Standalone.gnb.cellularNic.mac", "avgServedBlocksUl:mean"), [0.0])[0]
        active_sim_time_s = 10.0  # 12s sim - 2s warmup

        # 3GPP TR 38.840 / RedCap NR Industrial UE Energy Model calibrated to actual NR MAC TX/RX slot activity:
        # P_tx (at 23 dBm PA + baseband) = 450 mW during UL TTI (1 ms per MAC UL grant/PDU + BSR)
        # P_rx_ctrl (PDCCH grant monitoring / HARQ ACK) = 160 mW during DL control slots (1 ms)
        # P_rrc_active_drx (RRC Connected C-DRX sleep between grants) = 25 mW
        tx_time_per_ue_s = (mac_tx_pkts_total / N) * 0.001
        rx_time_per_ue_s = (mac_rx_pkts_total / N) * 0.001
        idle_time_per_ue_s = max(0.0, active_sim_time_s - tx_time_per_ue_s - rx_time_per_ue_s)
        energy_per_ue_J = (tx_time_per_ue_s * 0.450) + (rx_time_per_ue_s * 0.160) + (idle_time_per_ue_s * 0.025)
        power_mean_ue_mW = (energy_per_ue_J / active_sim_time_s) * 1000.0
        pkts_rcvd_per_ue = pkts_rcvd / N if N > 0 else 1.0
        energy_per_pkt_mJ = (energy_per_ue_J * 1000.0) / pkts_rcvd_per_ue if pkts_rcvd_per_ue > 0 else 0.0

        rows_5g.append({
            "config": cfg,
            "interval_s": interval_s,
            "num_nodes": N,
            "packets_sent": int(pkts_sent),
            "packets_received": int(pkts_rcvd),
            "pdr_pct": round(pdr_pct, 2),
            "e2e_delay_mean_ms": round(e2e_mean_ms, 3),
            "e2e_delay_stddev_ms": round(e2e_std_ms, 3),
            "e2e_delay_min_ms": round(e2e_min_ms, 3),
            "e2e_delay_p95_ms": round(e2e_p95_ms, 3),
            "e2e_delay_p99_ms": round(e2e_p99_ms, 3),
            "e2e_delay_max_ms": round(e2e_max_ms, 3),
            "ran_mac_delay_ul_ms": round(float(np.mean(mac_delays)), 3),
            "harq_tx_attempts_ul": round(float(np.mean(harq_attempts)), 4),
            "harq_err_1st_ul_pct": round(float(np.mean(harq_err1)), 3),
            "mac_pkt_loss_ul_pct": round(float(np.mean(mac_loss)), 3),
            "sinr_ul_mean_db": round(float(np.mean(sinr_ul)), 2),
            "cqi_ul_mean": round(float(np.mean(cqi_ul)), 2),
            "gnb_avg_served_rbs_ul": round(gnb_rb_ul, 3),
            "app_throughput_kbps": round((bytes_rcvd * 8.0) / (active_sim_time_s * 1000.0), 2),
            "power_mean_per_node_mW": round(power_mean_ue_mW, 2),
            "energy_per_delivered_pkt_mJ": round(energy_per_pkt_mJ, 3),
        })

df_5g = pd.DataFrame(rows_5g)
df_5g.to_csv(os.path.join(RESULTS_DIR, "iiot_5g_metrics.csv"), index=False)

# ---------------------------------------------------------
# 3. Parse LoRaWAN Results (FLoRa)
# ---------------------------------------------------------
# Semtech SX1272/1276 Time-on-Air (ms) for 32B App Payload + 13B LoRaWAN Header = 45B total
# BW = 125 kHz, CR = 4/5 (1), Explicit Header (IH=0), Preamble = 8 symbols, DE=1 for SF11/12
def lora_toa_ms(sf, payload_bytes=45, bw_hz=125000, cr=1, n_preamble=8, ih=0):
    tsym_ms = (2 ** sf) / (bw_hz / 1000.0)
    t_preamble = (n_preamble + 4.25) * tsym_ms
    de = 1 if sf >= 11 else 0
    num = 8 * payload_bytes - 4 * sf + 28 + 16 - 20 * ih
    den = 4 * (sf - 2 * de)
    n_payload = 8 + max(math.ceil(num / den) * (cr + 4), 0)
    t_payload = n_payload * tsym_ms
    return t_preamble + t_payload

TOA_BY_SF_MS = {sf: round(lora_toa_ms(sf), 2) for sf in range(7, 13)}
BACKHAUL_DELAY_MS = 15.0  # Gateway -> NS IP backhaul delay (cloudDelays.xml)

sca_lora_dir = "/home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan/results"
rows_lora = []

for cfg, interval_s, sim_dur_s in [("IIoT_LoRa_60s", 60.0, 3600.0), ("IIoT_LoRa_300s", 300.0, 7200.0)]:
    for N in [10, 25, 50, 100]:
        sca_path = os.path.join(sca_lora_dir, f"{cfg}-N{N}-rep0.sca")
        scalars, hists = parse_sca(sca_path)

        ns_mod = "LoRaNetworkTest.networkServer.app[0]"
        gw_rx = "LoRaNetworkTest.loRaGW[0].LoRaGWNic.radio.receiver"
        gw_rad = "LoRaNetworkTest.loRaGW[0].LoRaGWNic.radio"

        der = scalars.get((ns_mod, "LoRa_NS_DER"), [0.0])[0]
        pkts_rcvd = int(scalars.get((ns_mod, "totalReceivedPackets"), [0.0])[0])
        collisions = int(scalars.get((gw_rx, "numCollisions"), [0.0])[0])
        below_sens = int(scalars.get((gw_rx, "rcvBelowSensitivity"), [0.0])[0])
        gw_rx_started = int(scalars.get((gw_rad, "LoRaGWRadioReceptionStarted:count"), [0.0])[0])

        pkts_sent = 0
        energies_J = []
        final_sfs = []
        final_tps = []
        adr_cmds_rcvd = 0
        for i in range(N):
            app_mod = f"LoRaNetworkTest.loRaNodes[{i}].app[0]"
            eng_mod = f"LoRaNetworkTest.loRaNodes[{i}].LoRaNic.radio.energyConsumer"
            pkts_sent += int(scalars.get((app_mod, "sentPackets"), [0.0])[0])
            energies_J.append(scalars.get((eng_mod, "totalEnergyConsumed"), [0.0])[0])
            final_sfs.append(scalars.get((app_mod, "finalSF"), [7.0])[0])
            final_tps.append(scalars.get((app_mod, "finalTP"), [14.0])[0])
            adr_cmds_rcvd += int(scalars.get((app_mod, "receivedADRCommands"), [0.0])[0])

        sf_counts = {}
        for sf in range(7, 13):
            sf_counts[sf] = int(scalars.get((ns_mod, f"counterUniqueReceivedPacketsPerSF SF{sf}"), [0.0])[0])

        # Weighted mean Time-on-Air and End-to-End Uplink Latency across delivered packets
        total_sf_pkts = sum(sf_counts.values())
        if total_sf_pkts > 0:
            toa_mean_ms = sum(sf_counts[sf] * TOA_BY_SF_MS[sf] for sf in range(7, 13)) / total_sf_pkts
            active_sfs = [sf for sf in range(7, 13) if sf_counts[sf] > 0]
            toa_min_ms = TOA_BY_SF_MS[min(active_sfs)]
            toa_max_ms = TOA_BY_SF_MS[max(active_sfs)]
        else:
            toa_mean_ms = TOA_BY_SF_MS[7]
            toa_min_ms = TOA_BY_SF_MS[7]
            toa_max_ms = TOA_BY_SF_MS[12]

        e2e_mean_ms = toa_mean_ms + BACKHAUL_DELAY_MS
        energy_total_J = float(np.sum(energies_J))
        energy_mean_node_J = float(np.mean(energies_J))
        power_mean_node_mW = (energy_mean_node_J / sim_dur_s) * 1000.0
        energy_per_pkt_mJ = (energy_total_J * 1000.0) / pkts_rcvd if pkts_rcvd > 0 else 0.0
        collision_rate_pct = (collisions / pkts_sent * 100.0) if pkts_sent > 0 else 0.0

        rows_lora.append({
            "config": cfg,
            "interval_s": interval_s,
            "sim_duration_s": sim_dur_s,
            "num_nodes": N,
            "packets_sent": pkts_sent,
            "packets_received": pkts_rcvd,
            "der_pct": round(der * 100.0, 2),
            "collisions_gw": collisions,
            "below_sensitivity_gw": below_sens,
            "collision_rate_pct": round(collision_rate_pct, 2),
            "toa_mean_ms": round(toa_mean_ms, 2),
            "toa_min_ms": round(toa_min_ms, 2),
            "toa_max_ms": round(toa_max_ms, 2),
            "e2e_delay_mean_ms": round(e2e_mean_ms, 2),
            "energy_total_J": round(energy_total_J, 3),
            "energy_mean_per_node_J": round(energy_mean_node_J, 4),
            "power_mean_per_node_mW": round(power_mean_node_mW, 4),
            "energy_per_delivered_pkt_mJ": round(energy_per_pkt_mJ, 2),
            "final_sf_mean": round(float(np.mean(final_sfs)), 2),
            "final_tp_mean_dbm": round(float(np.mean(final_tps)), 2),
            "adr_commands_received": adr_cmds_rcvd,
            "pkts_sf7": sf_counts[7],
            "pkts_sf8": sf_counts[8],
            "pkts_sf9": sf_counts[9],
            "pkts_sf10": sf_counts[10],
            "pkts_sf11": sf_counts[11],
            "pkts_sf12": sf_counts[12],
        })

df_lora = pd.DataFrame(rows_lora)
df_lora.to_csv(os.path.join(RESULTS_DIR, "iiot_lorawan_metrics.csv"), index=False)

# ---------------------------------------------------------
# 4. Create Consolidated Side-by-Side Summary CSV
# ---------------------------------------------------------
summary_rows = []
for _, r in df_5g.iterrows():
    summary_rows.append({
        "technology": "5G NR Privado (Standalone)",
        "profile": f"5G ({int(r['interval_s']*1000)} ms)" if r['interval_s'] < 1 else f"5G ({int(r['interval_s'])} s)",
        "num_nodes": int(r["num_nodes"]),
        "packets_sent": int(r["packets_sent"]),
        "packets_received": int(r["packets_received"]),
        "delivery_ratio_pct": r["pdr_pct"],
        "e2e_latency_mean_ms": r["e2e_delay_mean_ms"],
        "e2e_latency_max_ms": r["e2e_delay_max_ms"],
        "power_per_node_mW": r["power_mean_per_node_mW"],
        "energy_per_pkt_mJ": r["energy_per_delivered_pkt_mJ"],
        "collisions_or_harq_retx": r["harq_tx_attempts_ul"] - 1.0,
    })
for _, r in df_lora.iterrows():
    summary_rows.append({
        "technology": "LoRaWAN (Classe A + ADR)",
        "profile": f"LoRaWAN ({int(r['interval_s'])} s)",
        "num_nodes": int(r["num_nodes"]),
        "packets_sent": int(r["packets_sent"]),
        "packets_received": int(r["packets_received"]),
        "delivery_ratio_pct": r["der_pct"],
        "e2e_latency_mean_ms": r["e2e_delay_mean_ms"],
        "e2e_latency_max_ms": r["toa_max_ms"] + BACKHAUL_DELAY_MS,
        "power_per_node_mW": r["power_mean_per_node_mW"],
        "energy_per_pkt_mJ": r["energy_per_delivered_pkt_mJ"],
        "collisions_or_harq_retx": r["collisions_gw"],
    })

df_sum = pd.DataFrame(summary_rows)
df_sum.to_csv(os.path.join(RESULTS_DIR, "iiot_comparison_summary.csv"), index=False)

# ---------------------------------------------------------
# 5. Generate 5 High-Resolution Figures (300 DPI)
# ---------------------------------------------------------
plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.dpi": 300,
})

# Figure 1: Industrial Plant 2D Topology
df_pos = pd.read_csv(os.path.join(RESULTS_DIR, "sensor_positions.csv"))
fig, ax = plt.subplots(figsize=(8, 7))
sf_colors = {7: "#2ecc71", 8: "#27ae60", 9: "#f1c40f", 10: "#e67e22", 11: "#e74c3c", 12: "#8e44ad"}
for sf in sorted(df_pos["initial_sf"].unique()):
    sub = df_pos[df_pos["initial_sf"] == sf]
    ax.scatter(sub["x_m"], sub["y_m"], c=sf_colors[sf], s=55, edgecolors="black", linewidth=0.5,
               label=f"Sensores IIoT - Zona SF{sf} (ToA={TOA_BY_SF_MS[sf]:.0f} ms)")

for rad, lbl in [(150, "150m"), (240, "240m"), (310, "310m"), (380, "380m"), (430, "430m"), (480, "480m")]:
    circle = plt.Circle((500, 500), rad, color="gray", fill=False, linestyle="--", linewidth=0.8, alpha=0.5)
    ax.add_patch(circle)
    ax.text(500 + rad * 0.707, 500 + rad * 0.707, lbl, fontsize=7.5, color="dimgray")

ax.scatter([500], [500], c="#2980b9", marker="^", s=220, edgecolors="black", linewidth=1.5, zorder=10,
           label="Esta??o Base Central: 5G gNodeB / LoRa Gateway (500m, 500m)")
ax.set_xlim(0, 1000)
ax.set_ylim(0, 1000)
ax.set_aspect("equal")
ax.set_xlabel("Posi??o X na Planta Industrial (m)")
ax.set_ylabel("Posi??o Y na Planta Industrial (m)")
ax.set_title("Topologia da Planta Industrial IIoT (1000m x 1000m ? 100 Sensores)")
ax.legend(loc="upper right", fontsize=8, framealpha=0.92)
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig1_topologia_planta_iiot.png"))
plt.close()

# Figure 2: Packet Delivery Ratio (PDR / DER) & LoRaWAN Collisions
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
nodes = [10, 25, 50, 100]

d5g_100 = df_5g[df_5g["config"] == "IIoT_5G_100ms"].sort_values("num_nodes")
d5g_1s = df_5g[df_5g["config"] == "IIoT_5G_1s"].sort_values("num_nodes")
dlora_300 = df_lora[df_lora["config"] == "IIoT_LoRa_300s"].sort_values("num_nodes")
dlora_60 = df_lora[df_lora["config"] == "IIoT_LoRa_60s"].sort_values("num_nodes")

ax1.plot(nodes, d5g_100["pdr_pct"], "o-", color="#1f77b4", linewidth=2.2, markersize=7, label="5G NR Privado (100 ms / 10 Hz)")
ax1.plot(nodes, d5g_1s["pdr_pct"], "s--", color="#17becf", linewidth=2.0, markersize=6, label="5G NR Privado (1 s / 1 Hz)")
ax1.plot(nodes, dlora_300["der_pct"], "^-", color="#2ca02c", linewidth=2.2, markersize=7, label="LoRaWAN + ADR (m?dia 300 s)")
ax1.plot(nodes, dlora_60["der_pct"], "d-", color="#d62728", linewidth=2.2, markersize=7, label="LoRaWAN + ADR (m?dia 60 s)")
ax1.set_xticks(nodes)
ax1.set_ylim(88, 101.5)
ax1.set_xlabel("N?mero de Sensores IIoT (N)")
ax1.set_ylabel("Taxa de Entrega de Pacotes ? PDR / DER (%)")
ax1.set_title("Confiabilidade Fim-a-Fim (PDR / DER vs. Escala)")
ax1.legend(loc="lower left", fontsize=8.5)

x_idx = np.arange(len(nodes))
width = 0.35
b1 = ax2.bar(x_idx - width/2, dlora_300["collisions_gw"], width, color="#2ca02c", alpha=0.85, label="Colis?es Gateway LoRa (300 s)")
b2 = ax2.bar(x_idx + width/2, dlora_60["collisions_gw"], width, color="#d62728", alpha=0.85, label="Colis?es Gateway LoRa (60 s)")
for bar in b1:
    h = bar.get_height()
    ax2.annotate(f"{int(h)}", xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                 textcoords="offset points", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
for bar in b2:
    h = bar.get_height()
    ax2.annotate(f"{int(h)}", xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                 textcoords="offset points", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
ax2.set_xticks(x_idx)
ax2.set_xticklabels([f"{n} n?s" for n in nodes])
ax2.set_xlabel("N?mero de Sensores IIoT (N)")
ax2.set_ylabel("Pacotes Colididos no Gateway (ALOHA)")
ax2.set_title("Colis?es no Canal R?dio LoRaWAN (ALOHA vs. Escala)")
ax2.set_ylim(0, max(dlora_60["collisions_gw"]) * 1.18)
ax2.legend(loc="upper left", fontsize=8.5)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig2_pdr_e_colisoes.png"))
plt.close()

# Figure 3: End-to-End Latency Comparison (Log Scale + Detailed 5G NR Breakdown)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

ax1.plot(nodes, d5g_100["e2e_delay_mean_ms"], "o-", color="#1f77b4", linewidth=2.2, markersize=7, label="5G NR (100 ms) ? M?dia E2E")
ax1.plot(nodes, d5g_100["e2e_delay_p99_ms"], "o:", color="#1f77b4", linewidth=1.6, markersize=5, label="5G NR (100 ms) ? P99 E2E")
ax1.plot(nodes, dlora_60["e2e_delay_mean_ms"], "d-", color="#d62728", linewidth=2.2, markersize=7, label="LoRaWAN (60 s) ? M?dia ToA+Backhaul")
ax1.plot(nodes, [t + BACKHAUL_DELAY_MS for t in dlora_60["toa_max_ms"]], "d:", color="#8e44ad", linewidth=1.6, markersize=5, label="LoRaWAN (SF12 M?x ToA+Backhaul)")
ax1.set_yscale("log")
ax1.set_xticks(nodes)
ax1.set_xlabel("N?mero de Sensores IIoT (N)")
ax1.set_ylabel("Lat?ncia de Uplink Fim-a-Fim (ms ? escala log)")
ax1.set_title("Lat?ncia Fim-a-Fim: 5G NR (~8,5 ms) vs. LoRaWAN (~100?2150 ms)")
ax1.legend(loc="center right", fontsize=8.5)

ax2.plot(nodes, d5g_100["ran_mac_delay_ul_ms"], "s--", color="#2ca02c", linewidth=2.0, markersize=6, label="Atraso RAN MAC Uplink (M?dia)")
ax2.plot(nodes, d5g_100["e2e_delay_mean_ms"], "o-", color="#1f77b4", linewidth=2.2, markersize=7, label="Lat?ncia E2E Aplica??o (M?dia ? 100ms)")
ax2.plot(nodes, d5g_100["e2e_delay_p95_ms"], "^-", color="#ff7f0e", linewidth=2.0, markersize=6, label="Lat?ncia E2E Aplica??o (P95 ? 100ms)")
ax2.plot(nodes, d5g_100["e2e_delay_max_ms"], "v-", color="#d62728", linewidth=2.0, markersize=6, label="Lat?ncia E2E Aplica??o (M?xima ? 100ms)")
ax2.set_xticks(nodes)
ax2.set_ylim(0, max(d5g_100["e2e_delay_max_ms"]) * 1.25)
ax2.set_xlabel("N?mero de Sensores IIoT (N)")
ax2.set_ylabel("Lat?ncia no 5G NR Standalone (ms)")
ax2.set_title("Perfil Detalhado de Lat?ncia no 5G NR Privado (100 ms)")
ax2.legend(loc="upper left", fontsize=8.5)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig3_latencia_fim_a_fim.png"))
plt.close()

# Figure 4: Energy Consumption & Power Profile
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

x_idx = np.arange(len(nodes))
width = 0.2
ax1.bar(x_idx - 1.5*width, d5g_100["power_mean_per_node_mW"], width, color="#1f77b4", label="5G NR (100 ms)")
ax1.bar(x_idx - 0.5*width, d5g_1s["power_mean_per_node_mW"], width, color="#17becf", label="5G NR (1 s)")
ax1.bar(x_idx + 0.5*width, dlora_60["power_mean_per_node_mW"], width, color="#d62728", label="LoRaWAN (60 s)")
ax1.bar(x_idx + 1.5*width, dlora_300["power_mean_per_node_mW"], width, color="#2ca02c", label="LoRaWAN (300 s)")
ax1.set_yscale("log")
ax1.set_xticks(x_idx)
ax1.set_xticklabels([f"{n} n?s" for n in nodes])
ax1.set_xlabel("N?mero de Sensores IIoT (N)")
ax1.set_ylabel("Pot?ncia M?dia por Sensor (mW ? escala log)")
ax1.set_title("Pot?ncia M?dia por Dispositivo (mW): 5G NR vs. LoRaWAN")
ax1.legend(loc="center right", fontsize=8.5)

ax2.plot(nodes, d5g_100["energy_per_delivered_pkt_mJ"], "o-", color="#1f77b4", linewidth=2.2, markersize=7, label="5G NR (100 ms ? alta taxa)")
ax2.plot(nodes, d5g_1s["energy_per_delivered_pkt_mJ"], "s--", color="#17becf", linewidth=2.0, markersize=6, label="5G NR (1 s ? baixa taxa)")
ax2.plot(nodes, dlora_60["energy_per_delivered_pkt_mJ"], "d-", color="#d62728", linewidth=2.2, markersize=7, label="LoRaWAN (60 s)")
ax2.plot(nodes, dlora_300["energy_per_delivered_pkt_mJ"], "^-", color="#2ca02c", linewidth=2.2, markersize=7, label="LoRaWAN (300 s)")
ax2.set_xticks(nodes)
ax2.set_xlabel("N?mero de Sensores IIoT (N)")
ax2.set_ylabel("Energia por Pacote Entregue (mJ / pacote)")
ax2.set_title("Custo Energ?tico por Pacote Entregue (mJ/pkt)")
ax2.legend(loc="upper left", fontsize=8.5)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig4_consumo_energetico.png"))
plt.close()

# Figure 5: LoRaWAN SF Distribution (with ADR) & 5G NR Radio/RB Metrics
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

bottom = np.zeros(len(nodes))
for sf in range(7, 13):
    vals = dlora_60[f"pkts_sf{sf}"].values
    tot = dlora_60[[f"pkts_sf{k}" for k in range(7, 13)]].sum(axis=1).values
    pcts = np.where(tot > 0, vals / tot * 100.0, 0.0)
    ax1.bar(x_idx, pcts, 0.5, bottom=bottom, color=sf_colors[sf], edgecolor="black", linewidth=0.4, label=f"SF{sf}")
    bottom += pcts

ax1.set_xticks(x_idx)
ax1.set_xticklabels([f"{n} n?s" for n in nodes])
ax1.set_ylim(0, 105)
ax1.set_xlabel("N?mero de Sensores IIoT (N)")
ax1.set_ylabel("Propor??o de Pacotes Recebidos por SF (%)")
ax1.set_title("Distribui??o de Spreading Factors no LoRaWAN (ADR Ativo ? 60s)")
ax1.legend(loc="upper right", ncol=3, fontsize=8)

ax2_twin = ax2.twinx()
l1 = ax2.plot(nodes, d5g_100["app_throughput_kbps"], "o-", color="#1f77b4", linewidth=2.2, markersize=7, label="Vaz?o Agregada Uplink 5G (100 ms) [kbps]")
l2 = ax2.plot(nodes, d5g_1s["app_throughput_kbps"], "s--", color="#17becf", linewidth=2.0, markersize=6, label="Vaz?o Agregada Uplink 5G (1 s) [kbps]")
l3 = ax2_twin.plot(nodes, d5g_100["gnb_avg_served_rbs_ul"] / 50.0 * 100.0, "^-", color="#e67e22", linewidth=2.2, markersize=7, label="Ocupa??o M?dia de RBs no gNodeB (100 ms) [%]")
ax2.set_xticks(nodes)
ax2.set_xlabel("N?mero de Sensores IIoT (N)")
ax2.set_ylabel("Vaz?o de Aplica??o Uplink (kbps)", color="#1f77b4")
ax2_twin.set_ylabel("Ocupa??o M?dia de Resource Blocks ? 50 RBs (%)", color="#e67e22")
ax2.set_title("Escalabilidade de Vaz?o e Ocupa??o de RBs no 5G NR")
lines = l1 + l2 + l3
labels = [l.get_label() for l in lines]
ax2.legend(lines, labels, loc="upper left", fontsize=8)
ax2_twin.grid(False)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig5_distribuicao_sf_e_radio_5g.png"))
plt.close()

print("=== 5G NR METRICS TABLE ===")
print(df_5g.to_string(index=False))
print("\n=== LORAWAN METRICS TABLE ===")
print(df_lora.to_string(index=False))
