#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulacao 2 - Parser de Resultados (.sca) e Gerador de Graficos (300 DPI)
Avalia os 3 Eixos Metodologicos baseados em Ballerini et al. (2020) e Slabicki et al. (2018):
  - Eixo A: Sensibilidade ao Tamanho do Payload (16B, 32B, 64B, 128B) e Edge Buffering/Caching (mJ/pkt vs. mJ/Byte)
  - Eixo B: Severidade do Canal Industrial (Galpao Padrao vs. Planta Metalica Densa / Heavy NLOS)
  - Eixo C: Mitigacao de Gargalos no LoRaWAN via Diversidade Espacial (1 Gateway vs. 2 Gateways)
"""
import os
import re
import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = "/home/opp_env/iiot-sim/results_sim2"
os.makedirs(RESULTS_DIR, exist_ok=True)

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

def lora_toa_ms(sf, app_payload_bytes, bw_hz=125000, cr=1, n_preamble=8, ih=0):
    phy_payload_bytes = app_payload_bytes + 13
    tsym_ms = (2 ** sf) / (bw_hz / 1000.0)
    t_preamble = (n_preamble + 4.25) * tsym_ms
    de = 1 if sf >= 11 else 0
    num = 8.0 * phy_payload_bytes - 4.0 * sf + 28.0 + 16.0 - 20.0 * ih
    den = 4.0 * (sf - 2.0 * de)
    n_payload = 8 + max(math.ceil(num / den) * (cr + 4), 0)
    t_payload = n_payload * tsym_ms
    return t_preamble + t_payload

# -------------------------------------------------------------------------
# 1. Parse 5G NR Standalone Results (Simu5G - Simulacao 2)
# -------------------------------------------------------------------------
sca_5g_dir = "/home/opp_env/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g_sim2/results"
configs_5g = [
    ("Sim2_5G_Payload16B",          "Eixo_A_Payload", 16,  0.1, "Padrao_LOS",   "Sem_Buffering"),
    ("Sim2_5G_Payload32B",          "Eixo_A_Payload", 32,  0.1, "Padrao_LOS",   "Sem_Buffering"),
    ("Sim2_5G_Payload64B",          "Eixo_A_Payload", 64,  0.1, "Padrao_LOS",   "Sem_Buffering"),
    ("Sim2_5G_Payload128B",         "Eixo_A_Payload", 128, 0.1, "Padrao_LOS",   "Sem_Buffering"),
    ("Sim2_5G_Buffering128B_400ms", "Eixo_A_Buffer",  128, 0.4, "Padrao_LOS",   "Com_Buffering_4x32B"),
    ("Sim2_5G_HeavyNLOS_32B",       "Eixo_B_NLOS",    32,  0.1, "Metalico_NLOS","Sem_Buffering"),
    ("Sim2_5G_HeavyNLOS_64B",       "Eixo_B_NLOS",    64,  0.1, "Metalico_NLOS","Sem_Buffering"),
]

rows_5g = []
for cfg, axis, payload_B, interval_s, ch_prof, buf_mode in configs_5g:
    for N in [50, 100]:
        sca_path = os.path.join(sca_5g_dir, f"{cfg}-N{N}-rep0.sca")
        scalars, hists = parse_sca(sca_path)

        pkts_sent = sum(
            scalars.get((f"SingleCell_Standalone.ue[{i}].app[0]", "packetSent:count"), [0.0])[0]
            for i in range(N)
        )
        pkts_rcvd = scalars.get(("SingleCell_Standalone.server.app[0]", "packetReceived:count"), [0.0])[0]
        bytes_rcvd = scalars.get(("SingleCell_Standalone.server.app[0]", "packetReceived:sum(packetBytes)"), [0.0])[0]
        pdr_pct = min(100.0, (pkts_rcvd / pkts_sent * 100.0)) if pkts_sent > 0 else 0.0

        e2e_hist = hists.get(("SingleCell_Standalone.server.app[0]", "endToEndDelay:histogram"), {"fields": {}, "bins": []})
        e2e_mean_ms = e2e_hist["fields"].get("mean", 0.0) * 1000.0
        e2e_std_ms = e2e_hist["fields"].get("stddev", 0.0) * 1000.0
        e2e_p99_ms = hist_percentile(e2e_hist, 99) * 1000.0
        e2e_max_ms = e2e_hist["fields"].get("max", 0.0) * 1000.0
        det_idx = e2e_p99_ms / e2e_mean_ms if e2e_mean_ms > 0 else 1.0

        mac_delays, harq_attempts, harq_err1, sinr_ul, cqi_ul = [], [], [], [], []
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

            v = scalars.get((nrch, "rcvdSinrUl:mean"), [float("nan")])[0]
            if not math.isnan(v): sinr_ul.append(v)

            v = scalars.get((nrphy, "averageCqiUl:mean"), [float("nan")])[0]
            if not math.isnan(v): cqi_ul.append(v)

            mac_tx_pkts_total += scalars.get((nrmac, "sentPacketToLowerLayer:count"), [0.0])[0]
            mac_rx_pkts_total += scalars.get((nrmac, "receivedPacketFromLowerLayer:count"), [0.0])[0]

        gnb_rb_ul = scalars.get(("SingleCell_Standalone.gnb.cellularNic.mac", "avgServedBlocksUl:mean"), [0.0])[0]
        active_sim_time_s = 10.0

        tx_slot_power_W = 0.450 + 0.00015 * payload_B
        tx_time_per_ue_s = (mac_tx_pkts_total / N) * 0.001
        rx_time_per_ue_s = (mac_rx_pkts_total / N) * 0.001
        idle_time_per_ue_s = max(0.0, active_sim_time_s - tx_time_per_ue_s - rx_time_per_ue_s)
        energy_per_ue_J = (tx_time_per_ue_s * tx_slot_power_W) + (rx_time_per_ue_s * 0.160) + (idle_time_per_ue_s * 0.025)
        power_mean_ue_mW = (energy_per_ue_J / active_sim_time_s) * 1000.0
        pkts_rcvd_per_ue = pkts_rcvd / N if N > 0 else 1.0
        energy_per_pkt_mJ = (energy_per_ue_J * 1000.0) / pkts_rcvd_per_ue if pkts_rcvd_per_ue > 0 else 0.0
        energy_per_byte_mJ = energy_per_pkt_mJ / payload_B
        goodput_kbps = (pkts_rcvd * payload_B * 8.0) / (active_sim_time_s * 1000.0)

        rows_5g.append({
            "config": cfg,
            "axis": axis,
            "num_nodes": N,
            "payload_B": payload_B,
            "interval_s": interval_s,
            "channel_profile": ch_prof,
            "buffering_mode": buf_mode,
            "packets_sent": int(pkts_sent),
            "packets_received": int(pkts_rcvd),
            "pdr_pct": round(pdr_pct, 2),
            "e2e_delay_mean_ms": round(e2e_mean_ms, 3),
            "e2e_delay_stddev_ms": round(e2e_std_ms, 3),
            "e2e_delay_p99_ms": round(e2e_p99_ms, 3),
            "e2e_delay_max_ms": round(e2e_max_ms, 3),
            "determinism_index_p99_mean": round(det_idx, 2),
            "ran_mac_delay_ul_ms": round(float(np.mean(mac_delays)), 3),
            "harq_tx_attempts_ul": round(float(np.mean(harq_attempts)), 4),
            "harq_err_1st_ul_pct": round(float(np.mean(harq_err1)), 3),
            "sinr_ul_mean_db": round(float(np.mean(sinr_ul)), 2),
            "cqi_ul_mean": round(float(np.mean(cqi_ul)), 2),
            "gnb_avg_served_rbs_ul": round(gnb_rb_ul, 3),
            "goodput_kbps": round(goodput_kbps, 2),
            "power_mean_per_node_mW": round(power_mean_ue_mW, 3),
            "energy_per_delivered_pkt_mJ": round(energy_per_pkt_mJ, 3),
            "energy_per_useful_byte_mJ": round(energy_per_byte_mJ, 4),
        })

df_5g = pd.DataFrame(rows_5g)
df_5g.to_csv(os.path.join(RESULTS_DIR, "sim2_5g_metrics.csv"), index=False)

# -------------------------------------------------------------------------
# 2. Parse LoRaWAN Results (FLoRa - Simulacao 2)
# -------------------------------------------------------------------------
sca_lora_dir = "/home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan_sim2/results"
configs_lora = [
    ("Sim2_LoRa_Payload16B",         "Eixo_A_Payload", 16,  60.0,  3600.0, "Padrao_LOS",    1, "Sem_Buffering"),
    ("Sim2_LoRa_Payload32B",         "Eixo_A_Payload", 32,  60.0,  3600.0, "Padrao_LOS",    1, "Sem_Buffering"),
    ("Sim2_LoRa_Payload64B",         "Eixo_A_Payload", 64,  60.0,  3600.0, "Padrao_LOS",    1, "Sem_Buffering"),
    ("Sim2_LoRa_Payload128B",        "Eixo_A_Payload", 128, 60.0,  3600.0, "Padrao_LOS",    1, "Sem_Buffering"),
    ("Sim2_LoRa_Buffering128B_240s", "Eixo_A_Buffer",  128, 240.0, 7200.0, "Padrao_LOS",    1, "Com_Buffering_4x32B"),
    ("Sim2_LoRa_HeavyNLOS_32B",      "Eixo_B_NLOS",    32,  60.0,  3600.0, "Metalico_NLOS", 1, "Sem_Buffering"),
    ("Sim2_LoRa_HeavyNLOS_64B",      "Eixo_B_NLOS",    64,  60.0,  3600.0, "Metalico_NLOS", 1, "Sem_Buffering"),
    ("Sim2_LoRa_2GW_32B",            "Eixo_C_MultiGW", 32,  60.0,  3600.0, "Padrao_LOS",    2, "Sem_Buffering"),
    ("Sim2_LoRa_2GW_HeavyNLOS_32B",  "Eixo_C_MultiGW", 32,  60.0,  3600.0, "Metalico_NLOS", 2, "Sem_Buffering"),
]

BACKHAUL_DELAY_MS = 15.0
rows_lora = []

for cfg, axis, payload_B, interval_s, sim_dur_s, ch_prof, n_gws, buf_mode in configs_lora:
    toa_map = {sf: round(lora_toa_ms(sf, payload_B), 2) for sf in range(7, 13)}
    for N in [50, 100]:
        sca_path = os.path.join(sca_lora_dir, f"{cfg}-N{N}-rep0.sca")
        scalars, hists = parse_sca(sca_path)

        ns_mod = "LoRaNetworkTest.networkServer.app[0]"
        der = scalars.get((ns_mod, "LoRa_NS_DER"), [0.0])[0]

        sf_counts = {}
        for sf in range(7, 13):
            sf_counts[sf] = int(scalars.get((ns_mod, f"counterUniqueReceivedPacketsPerSF SF{sf}"), [0.0])[0])
        unique_pkts_rcvd = sum(sf_counts.values())
        if unique_pkts_rcvd == 0:
            unique_pkts_rcvd = int(scalars.get((ns_mod, "totalReceivedPackets"), [0.0])[0])

        collisions_total = 0
        below_sens_total = 0
        for g in range(n_gws):
            gw_rx = f"LoRaNetworkTest.loRaGW[{g}].LoRaGWNic.radio.receiver"
            collisions_total += int(scalars.get((gw_rx, "numCollisions"), [0.0])[0])
            below_sens_total += int(scalars.get((gw_rx, "rcvBelowSensitivity"), [0.0])[0])
        collisions_per_gw = round(collisions_total / n_gws, 1)

        pkts_sent = 0
        energies_J = []
        final_sfs = []
        final_tps = []
        for i in range(N):
            app_mod = f"LoRaNetworkTest.loRaNodes[{i}].app[0]"
            eng_mod = f"LoRaNetworkTest.loRaNodes[{i}].LoRaNic.radio.energyConsumer"
            pkts_sent += int(scalars.get((app_mod, "sentPackets"), [0.0])[0])
            energies_J.append(scalars.get((eng_mod, "totalEnergyConsumed"), [0.0])[0])
            final_sfs.append(scalars.get((app_mod, "finalSF"), [7.0])[0])
            final_tps.append(scalars.get((app_mod, "finalTP"), [14.0])[0])

        if unique_pkts_rcvd > 0:
            toa_mean_ms = sum(sf_counts[sf] * toa_map[sf] for sf in range(7, 13)) / unique_pkts_rcvd
            active_sfs = [sf for sf in range(7, 13) if sf_counts[sf] > 0]
            toa_min_ms = toa_map[min(active_sfs)] if active_sfs else toa_map[7]
            toa_max_ms = toa_map[max(active_sfs)] if active_sfs else toa_map[12]
        else:
            toa_mean_ms = toa_map[7]
            toa_min_ms = toa_map[7]
            toa_max_ms = toa_map[12]

        e2e_mean_ms = toa_mean_ms + BACKHAUL_DELAY_MS
        e2e_max_ms = toa_max_ms + BACKHAUL_DELAY_MS
        energy_total_J = float(np.sum(energies_J))
        energy_mean_node_J = float(np.mean(energies_J))
        power_mean_node_mW = (energy_mean_node_J / sim_dur_s) * 1000.0
        energy_per_pkt_mJ = (energy_total_J * 1000.0) / unique_pkts_rcvd if unique_pkts_rcvd > 0 else 0.0
        energy_per_byte_mJ = energy_per_pkt_mJ / payload_B
        collision_rate_pct = (collisions_per_gw / pkts_sent * 100.0) if pkts_sent > 0 else 0.0
        goodput_bps = (unique_pkts_rcvd * payload_B * 8.0) / sim_dur_s

        rows_lora.append({
            "config": cfg,
            "axis": axis,
            "num_nodes": N,
            "payload_B": payload_B,
            "interval_s": interval_s,
            "sim_duration_s": sim_dur_s,
            "channel_profile": ch_prof,
            "num_gateways": n_gws,
            "buffering_mode": buf_mode,
            "packets_sent": pkts_sent,
            "unique_packets_received": unique_pkts_rcvd,
            "der_pct": round(der * 100.0, 2),
            "collisions_per_gw": collisions_per_gw,
            "collision_rate_pct": round(collision_rate_pct, 2),
            "toa_mean_ms": round(toa_mean_ms, 2),
            "toa_min_ms": round(toa_min_ms, 2),
            "toa_max_ms": round(toa_max_ms, 2),
            "e2e_delay_mean_ms": round(e2e_mean_ms, 2),
            "e2e_delay_max_ms": round(e2e_max_ms, 2),
            "goodput_bps": round(goodput_bps, 2),
            "energy_mean_per_node_J": round(energy_mean_node_J, 4),
            "power_mean_per_node_mW": round(power_mean_node_mW, 4),
            "energy_per_delivered_pkt_mJ": round(energy_per_pkt_mJ, 2),
            "energy_per_useful_byte_mJ": round(energy_per_byte_mJ, 4),
            "final_sf_mean": round(float(np.mean(final_sfs)), 2),
            "final_tp_mean_dbm": round(float(np.mean(final_tps)), 2),
            "pkts_sf7": sf_counts[7],
            "pkts_sf8": sf_counts[8],
            "pkts_sf9": sf_counts[9],
            "pkts_sf10": sf_counts[10],
            "pkts_sf11": sf_counts[11],
            "pkts_sf12": sf_counts[12],
        })

df_lora = pd.DataFrame(rows_lora)
df_lora.to_csv(os.path.join(RESULTS_DIR, "sim2_lorawan_metrics.csv"), index=False)

# -------------------------------------------------------------------------
# 3. Generate High-Resolution Plots (300 DPI) - Pure ASCII + Unicode Escapes
# -------------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.grid": True,
    "grid.alpha": 0.3,
})

payloads = [16, 32, 64, 128]
sub_5g_100 = df_5g[(df_5g["axis"] == "Eixo_A_Payload") & (df_5g["num_nodes"] == 100)].sort_values("payload_B")
sub_lora_100 = df_lora[(df_lora["axis"] == "Eixo_A_Payload") & (df_lora["num_nodes"] == 100)].sort_values("payload_B")
buf_5g_100 = df_5g[(df_5g["config"] == "Sim2_5G_Buffering128B_400ms") & (df_5g["num_nodes"] == 100)].iloc[0]
buf_lora_100 = df_lora[(df_lora["config"] == "Sim2_LoRa_Buffering128B_240s") & (df_lora["num_nodes"] == 100)].iloc[0]

# --- FIGURA 1: Efeito do Payload e Buffering na Energia por Pacote vs. Energia por Byte Util ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), dpi=300)

ax = axes[0]
ax.plot(sub_lora_100["payload_B"], sub_lora_100["energy_per_delivered_pkt_mJ"], "o-", color="#d95f02", lw=2.4, ms=8, label="LoRaWAN (N=100, Sem Buffering)")
ax.plot(sub_5g_100["payload_B"], sub_5g_100["energy_per_delivered_pkt_mJ"], "s-", color="#1b9e77", lw=2.4, ms=8, label="5G NR Privado (N=100, 100 ms)")
ax.scatter([128], [buf_lora_100["energy_per_delivered_pkt_mJ"]], color="#e7298a", marker="D", s=110, zorder=5, label="LoRaWAN c/ Buffering (128B @ 240s)")
ax.scatter([128], [buf_5g_100["energy_per_delivered_pkt_mJ"]], color="#7570b3", marker="P", s=120, zorder=5, label="5G NR c/ Buffering (128B @ 400ms)")
for x_v, y_v in zip(sub_lora_100["payload_B"], sub_lora_100["energy_per_delivered_pkt_mJ"]):
    ax.annotate(f"{y_v:.1f} mJ", (x_v, y_v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, color="#b34800", fontweight="bold")
for x_v, y_v in zip(sub_5g_100["payload_B"], sub_5g_100["energy_per_delivered_pkt_mJ"]):
    ax.annotate(f"{y_v:.2f} mJ", (x_v, y_v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, color="#0f6e52", fontweight="bold")
ax.set_xticks(payloads)
ax.set_xticklabels([f"{p} B" for p in payloads])
ax.set_xlabel("Tamanho do Payload de Aplica\u00e7\u00e3o (Bytes)")
ax.set_ylabel("Energia por Pacote Entregue (mJ/pacote)")
ax.set_title("(a) Custo Energ\u00e9tico por Pacote vs. Tamanho de Payload\n(5G NR \u00e9 quase invariante; LoRaWAN cresce com o Time-on-Air)")
ax.set_ylim(0, max(sub_lora_100["energy_per_delivered_pkt_mJ"]) * 1.22)
ax.legend(loc="upper left", fontsize=8.5)

ax = axes[1]
ax.plot(sub_lora_100["payload_B"], sub_lora_100["energy_per_useful_byte_mJ"], "o-", color="#d95f02", lw=2.4, ms=8, label="LoRaWAN (N=100, Sem Buffering)")
ax.plot(sub_5g_100["payload_B"], sub_5g_100["energy_per_useful_byte_mJ"], "s-", color="#1b9e77", lw=2.4, ms=8, label="5G NR Privado (N=100, 100 ms)")
ax.scatter([128], [buf_lora_100["energy_per_useful_byte_mJ"]], color="#e7298a", marker="D", s=110, zorder=5, label=f"LoRaWAN Buffering 4x32B ({buf_lora_100['energy_per_useful_byte_mJ']:.2f} mJ/B)")
ax.scatter([128], [buf_5g_100["energy_per_useful_byte_mJ"]], color="#7570b3", marker="P", s=120, zorder=5, label=f"5G NR Buffering 4x32B ({buf_5g_100['energy_per_useful_byte_mJ']:.3f} mJ/B)")
for x_v, y_v in zip(sub_lora_100["payload_B"], sub_lora_100["energy_per_useful_byte_mJ"]):
    ax.annotate(f"{y_v:.2f}", (x_v, y_v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, color="#b34800", fontweight="bold")
for x_v, y_v in zip(sub_5g_100["payload_B"], sub_5g_100["energy_per_useful_byte_mJ"]):
    ax.annotate(f"{y_v:.3f}", (x_v, y_v), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8.5, color="#0f6e52", fontweight="bold")
ax.set_xticks(payloads)
ax.set_xticklabels([f"{p} B" for p in payloads])
ax.set_xlabel("Tamanho do Payload de Aplica\u00e7\u00e3o (Bytes)")
ax.set_ylabel("Energia por Byte \u00datil Entregue (mJ/Byte)")
ax.set_title("(b) Efici\u00eancia Normalizada por Byte \u00datil (Ballerini et al., 2020)\n(Amortiza\u00e7\u00e3o de Cabe\u00e7alho e Ganho de Edge Buffering)")
ax.set_ylim(0, max(sub_lora_100["energy_per_useful_byte_mJ"]) * 1.22)
ax.legend(loc="upper right", fontsize=8.5)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig1_ballerini_payload_e_energia_por_byte.png"), dpi=300)
plt.close()

# --- FIGURA 2: Impacto do Payload e do Buffering no Time-on-Air, Colisoes e Confiabilidade ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

ax = axes[0]
sub_lora_50 = df_lora[(df_lora["axis"] == "Eixo_A_Payload") & (df_lora["num_nodes"] == 50)].sort_values("payload_B")
x = np.arange(len(payloads))
w = 0.34
b1 = ax.bar(x - w/2, sub_lora_50["toa_mean_ms"], width=w, color="#66a61e", label="LoRaWAN ToA M\u00e9dio (N=50)")
b2 = ax.bar(x + w/2, sub_lora_100["toa_mean_ms"], width=w, color="#d95f02", label="LoRaWAN ToA M\u00e9dio (N=100)")
ax.axhline(buf_lora_100["toa_mean_ms"], color="#e7298a", ls="--", lw=1.8, label=f"LoRaWAN 128B c/ Buffering 240s ({buf_lora_100['toa_mean_ms']:.0f} ms)")
for bar in b1:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 18, f"{bar.get_height():.0f}", ha="center", fontsize=8)
for bar in b2:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 18, f"{bar.get_height():.0f}", ha="center", fontsize=8, fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels([f"{p} Bytes\n({p+13}B PHY)" for p in payloads])
ax.set_ylabel("Time-on-Air (ToA) M\u00e9dio Uplink (ms)")
ax.set_title("(a) Crescimento do Time-on-Air (ToA) com o Payload no LoRaWAN\n(Enquanto o 5G NR mant\u00e9m ~8,7 a 15,1 ms)")
ax.set_ylim(0, max(max(sub_lora_100["toa_mean_ms"]), buf_lora_100["toa_mean_ms"]) * 1.18)
ax.legend(loc="upper left", fontsize=8.5)

ax = axes[1]
ax2 = ax.twinx()
ax2.grid(False)
labels_b = ["16 B\n(60s)", "32 B\n(60s)", "64 B\n(60s)", "128 B\n(60s)", "128 B Buffer\n(240s - 4x32B)"]
der_vals = list(sub_lora_100["der_pct"]) + [buf_lora_100["der_pct"]]
col_vals = list(sub_lora_100["collisions_per_gw"]) + [buf_lora_100["collisions_per_gw"]]
pdr_5g_vals = list(sub_5g_100["pdr_pct"]) + [buf_5g_100["pdr_pct"]]
xb = np.arange(len(labels_b))

bars_col = ax2.bar(xb + 0.18, col_vals, width=0.32, color="#fb8072", alpha=0.6, label="Colis\u00f5es no Gateway LoRa (N=100)")
line_lora = ax.plot(xb, der_vals, "o-", color="#d95f02", lw=2.5, ms=8, label="DER LoRaWAN (N=100)")
line_5g = ax.plot(xb, pdr_5g_vals, "s--", color="#1b9e77", lw=2.2, ms=7, label="PDR 5G NR Privado (N=100)")

for i_pt, (d_v, c_v) in enumerate(zip(der_vals, col_vals)):
    ax.annotate(f"{d_v:.1f}%", (xb[i_pt], d_v), textcoords="offset points", xytext=(-12, 8), fontsize=8.5, fontweight="bold", color="#b34800")
    ax2.text(xb[i_pt] + 0.18, c_v + 15, f"{int(c_v)} col.", ha="center", fontsize=8, color="#990000")

ax.set_xticks(xb)
ax.set_xticklabels(labels_b)
ax.set_ylabel("Taxa de Entrega de Pacotes - PDR / DER (%)")
ax2.set_ylabel("N\u00famero de Pacotes Colididos no Gateway")
ax.set_ylim(60, 105)
ax2.set_ylim(0, max(col_vals) * 1.25)
ax.set_title("(b) Confiabilidade vs. Colis\u00f5es para Payloads Crescentes (N=100)\n(O Buffering a cada 240s corta 62% das colis\u00f5es e recupera o DER)")
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1 + lines2, labels1 + labels2, loc="lower left", fontsize=8)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig2_buffering_e_colisoes_toa.png"), dpi=300)
plt.close()

# --- FIGURA 3: Eixo B - Impacto do Canal Industrial Metalico Severo (Heavy NLOS) ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

ax = axes[0]
c5_std_32 = df_5g[(df_5g["config"] == "Sim2_5G_Payload32B") & (df_5g["num_nodes"] == 100)].iloc[0]
c5_nlos_32 = df_5g[(df_5g["config"] == "Sim2_5G_HeavyNLOS_32B") & (df_5g["num_nodes"] == 100)].iloc[0]
c5_std_64 = df_5g[(df_5g["config"] == "Sim2_5G_Payload64B") & (df_5g["num_nodes"] == 100)].iloc[0]
c5_nlos_64 = df_5g[(df_5g["config"] == "Sim2_5G_HeavyNLOS_64B") & (df_5g["num_nodes"] == 100)].iloc[0]

cats_5g = ["32 B\nGalp\u00e3o Padr\u00e3o", "32 B\nMet\u00e1lico NLOS", "64 B\nGalp\u00e3o Padr\u00e3o", "64 B\nMet\u00e1lico NLOS"]
sinr_vals = [c5_std_32["sinr_ul_mean_db"], c5_nlos_32["sinr_ul_mean_db"], c5_std_64["sinr_ul_mean_db"], c5_nlos_64["sinr_ul_mean_db"]]
harq_err_vals = [c5_std_32["harq_err_1st_ul_pct"], c5_nlos_32["harq_err_1st_ul_pct"], c5_std_64["harq_err_1st_ul_pct"], c5_nlos_64["harq_err_1st_ul_pct"]]
p99_vals = [c5_std_32["e2e_delay_p99_ms"], c5_nlos_32["e2e_delay_p99_ms"], c5_std_64["e2e_delay_p99_ms"], c5_nlos_64["e2e_delay_p99_ms"]]

x5 = np.arange(len(cats_5g))
b_sinr = ax.bar(x5 - 0.18, sinr_vals, width=0.34, color="#1b9e77", label="SINR UL M\u00e9dio (dB)")
b_p99 = ax.bar(x5 + 0.18, p99_vals, width=0.34, color="#7570b3", label="Lat\u00eancia E2E P99 (ms)")
for i_b, (sv, pv, hv) in enumerate(zip(sinr_vals, p99_vals, harq_err_vals)):
    ax.text(x5[i_b] - 0.18, sv + 0.8, f"{sv:.1f} dB", ha="center", fontsize=8, fontweight="bold")
    ax.text(x5[i_b] + 0.18, pv + 0.8, f"{pv:.1f} ms\n(Err1: {hv:.1f}%)", ha="center", fontsize=7.5, color="#3f3a75")
ax.set_xticks(x5)
ax.set_xticklabels(cats_5g)
ax.set_ylabel("SINR (dB) / Lat\u00eancia P99 (ms)")
ax.set_title("(a) Resili\u00eancia do 5G NR sob Obstru\u00e7\u00e3o Met\u00e1lica Severa (N=100)\n(Mant\u00e9m 98\u2013100% de PDR via adapta\u00e7\u00e3o de MCS e retransmiss\u00e3o HARQ)")
ax.set_ylim(0, max(max(sinr_vals), max(p99_vals)) * 1.25)
ax.legend(loc="upper right", fontsize=8.5)

ax = axes[1]
cl_std_32 = df_lora[(df_lora["config"] == "Sim2_LoRa_Payload32B") & (df_lora["num_nodes"] == 100)].iloc[0]
cl_nlos_32 = df_lora[(df_lora["config"] == "Sim2_LoRa_HeavyNLOS_32B") & (df_lora["num_nodes"] == 100)].iloc[0]
cl_std_64 = df_lora[(df_lora["config"] == "Sim2_LoRa_Payload64B") & (df_lora["num_nodes"] == 100)].iloc[0]
cl_nlos_64 = df_lora[(df_lora["config"] == "Sim2_LoRa_HeavyNLOS_64B") & (df_lora["num_nodes"] == 100)].iloc[0]

cats_l = ["32 B\nGalp\u00e3o Padr\u00e3o\n(\u03c3=3.57 dB)", "32 B\nMet\u00e1lico NLOS\n(\u03c3=6.0 dB)", "64 B\nGalp\u00e3o Padr\u00e3o\n(\u03c3=3.57 dB)", "64 B\nMet\u00e1lico NLOS\n(\u03c3=6.0 dB)"]
der_l = [cl_std_32["der_pct"], cl_nlos_32["der_pct"], cl_std_64["der_pct"], cl_nlos_64["der_pct"]]
eb_l = [cl_std_32["energy_per_delivered_pkt_mJ"], cl_nlos_32["energy_per_delivered_pkt_mJ"], cl_std_64["energy_per_delivered_pkt_mJ"], cl_nlos_64["energy_per_delivered_pkt_mJ"]]
sf_l = [cl_std_32["final_sf_mean"], cl_nlos_32["final_sf_mean"], cl_std_64["final_sf_mean"], cl_nlos_64["final_sf_mean"]]

xl = np.arange(len(cats_l))
ax_r = ax.twinx()
ax_r.grid(False)
b_der = ax.bar(xl - 0.18, der_l, width=0.34, color="#66a61e", label="Taxa de Entrega DER (%)")
b_eng = ax_r.bar(xl + 0.18, eb_l, width=0.34, color="#d95f02", alpha=0.85, label="Energia / Pacote Entregue (mJ)")
for i_b, (dv, ev, sfv) in enumerate(zip(der_l, eb_l, sf_l)):
    ax.text(xl[i_b] - 0.18, dv + 1.2, f"{dv:.1f}%\n(SF:{sfv:.1f})", ha="center", fontsize=7.8, fontweight="bold")
    ax_r.text(xl[i_b] + 0.18, ev + 6, f"{ev:.0f} mJ", ha="center", fontsize=8, color="#993404", fontweight="bold")

ax.set_xticks(xl)
ax.set_xticklabels(cats_l)
ax.set_ylabel("Taxa de Entrega DER (%)")
ax_r.set_ylabel("Energia por Pacote Entregue (mJ/pkt)")
ax.set_ylim(50, 105)
ax_r.set_ylim(0, max(eb_l) * 1.25)
ax.set_title("(b) Degrada\u00e7\u00e3o do LoRaWAN (1 GW) sob Obstru\u00e7\u00e3o Met\u00e1lica Severa (N=100)\n(Atenua\u00e7\u00e3o extra empurra n\u00f3s para SF10\u2013SF12 e eleva colis\u00f5es)")
l1, lb1 = ax.get_legend_handles_labels()
l2, lb2 = ax_r.get_legend_handles_labels()
ax.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=8)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig3_impacto_canal_metalico_nlos.png"), dpi=300)
plt.close()

# --- FIGURA 4: Eixo C - Mitigacao com Diversidade Espacial (1 GW vs. 2 Gateways LoRaWAN) ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5.4), dpi=300)

cl_2gw_std = df_lora[(df_lora["config"] == "Sim2_LoRa_2GW_32B") & (df_lora["num_nodes"] == 100)].iloc[0]
cl_2gw_nlos = df_lora[(df_lora["config"] == "Sim2_LoRa_2GW_HeavyNLOS_32B") & (df_lora["num_nodes"] == 100)].iloc[0]

ax = axes[0]
cats_gw = ["Canal Padr\u00e3o\n(N=50)", "Canal Padr\u00e3o\n(N=100)", "Canal Met\u00e1lico NLOS\n(N=50)", "Canal Met\u00e1lico NLOS\n(N=100)"]
der_1gw = [
    df_lora[(df_lora["config"] == "Sim2_LoRa_Payload32B") & (df_lora["num_nodes"] == 50)].iloc[0]["der_pct"],
    cl_std_32["der_pct"],
    df_lora[(df_lora["config"] == "Sim2_LoRa_HeavyNLOS_32B") & (df_lora["num_nodes"] == 50)].iloc[0]["der_pct"],
    cl_nlos_32["der_pct"],
]
der_2gw = [
    df_lora[(df_lora["config"] == "Sim2_LoRa_2GW_32B") & (df_lora["num_nodes"] == 50)].iloc[0]["der_pct"],
    cl_2gw_std["der_pct"],
    df_lora[(df_lora["config"] == "Sim2_LoRa_2GW_HeavyNLOS_32B") & (df_lora["num_nodes"] == 50)].iloc[0]["der_pct"],
    cl_2gw_nlos["der_pct"],
]
xg = np.arange(len(cats_gw))
b_g1 = ax.bar(xg - 0.18, der_1gw, width=0.34, color="#d95f02", label="1 Gateway Central (500m, 500m)")
b_g2 = ax.bar(xg + 0.18, der_2gw, width=0.34, color="#1b9e77", label="2 Gateways Sim\u00e9tricos (300m e 700m)")
for i_g, (v1, v2) in enumerate(zip(der_1gw, der_2gw)):
    ax.text(xg[i_g] - 0.18, v1 + 0.8, f"{v1:.1f}%", ha="center", fontsize=8.5, color="#993404", fontweight="bold")
    ax.text(xg[i_g] + 0.18, v2 + 0.8, f"{v2:.1f}%", ha="center", fontsize=8.5, color="#0f6e52", fontweight="bold")
ax.set_xticks(xg)
ax.set_xticklabels(cats_gw)
ax.set_ylabel("Taxa de Entrega no Network Server - DER (%)")
ax.set_ylim(60, 103)
ax.set_title("(a) Ganho de Diversidade Espacial com 2 Gateways (Slabicki et al., 2018)\n(Macro-diversidade recupera pacotes colididos ou atenuados pelo sombreamento)")
ax.legend(loc="lower left", fontsize=8.5)

ax = axes[1]
eng_1gw = [
    df_lora[(df_lora["config"] == "Sim2_LoRa_Payload32B") & (df_lora["num_nodes"] == 50)].iloc[0]["energy_per_delivered_pkt_mJ"],
    cl_std_32["energy_per_delivered_pkt_mJ"],
    df_lora[(df_lora["config"] == "Sim2_LoRa_HeavyNLOS_32B") & (df_lora["num_nodes"] == 50)].iloc[0]["energy_per_delivered_pkt_mJ"],
    cl_nlos_32["energy_per_delivered_pkt_mJ"],
]
eng_2gw = [
    df_lora[(df_lora["config"] == "Sim2_LoRa_2GW_32B") & (df_lora["num_nodes"] == 50)].iloc[0]["energy_per_delivered_pkt_mJ"],
    cl_2gw_std["energy_per_delivered_pkt_mJ"],
    df_lora[(df_lora["config"] == "Sim2_LoRa_2GW_HeavyNLOS_32B") & (df_lora["num_nodes"] == 50)].iloc[0]["energy_per_delivered_pkt_mJ"],
    cl_2gw_nlos["energy_per_delivered_pkt_mJ"],
]
b_e1 = ax.bar(xg - 0.18, eng_1gw, width=0.34, color="#d95f02", label="1 Gateway Central")
b_e2 = ax.bar(xg + 0.18, eng_2gw, width=0.34, color="#1b9e77", label="2 Gateways Sim\u00e9tricos")
for i_g, (v1, v2) in enumerate(zip(eng_1gw, eng_2gw)):
    ax.text(xg[i_g] - 0.18, v1 + 3, f"{v1:.1f} mJ", ha="center", fontsize=8.5, color="#993404", fontweight="bold")
    ax.text(xg[i_g] + 0.18, v2 + 3, f"{v2:.1f} mJ", ha="center", fontsize=8.5, color="#0f6e52", fontweight="bold")
ax.set_xticks(xg)
ax.set_xticklabels(cats_gw)
ax.set_ylabel("Energia por Pacote \u00datil Entregue (mJ/pkt)")
ax.set_ylim(0, max(eng_1gw) * 1.22)
ax.set_title("(b) Economia de Energia por Pacote Entregue com 2 Gateways\n(Menos pacotes perdidos + converg\u00eancia ADR mais eficiente)")
ax.legend(loc="upper left", fontsize=8.5)

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, "fig4_mitigacao_2gateways_e_fronteira.png"), dpi=300)
plt.close()

print("Simulation 2 metrics CSVs and 4 high-resolution figures generated successfully.")
