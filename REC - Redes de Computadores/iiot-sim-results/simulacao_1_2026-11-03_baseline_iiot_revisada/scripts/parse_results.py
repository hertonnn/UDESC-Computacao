"""
Etapa 1 da analise: le os .sca/.vec do OMNeT++ e gera os CSVs de resultados.

  resultados/iiot_5g_metrics_por_repeticao.csv
  resultados/iiot_lorawan_metrics_por_repeticao.csv
  resultados/iiot_5g_metrics.csv           (media das repeticoes + coluna <metrica>_ci95)
  resultados/iiot_lorawan_metrics.csv
  resultados/iiot_comparison_summary.csv

Depois rode plot_figures.py para gerar as figuras.

Uso:
  python3 parse_results.py \
      --sca-5g   ~/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g/results \
      --sca-lora ~/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan/results

Somente biblioteca padrao do Python (3.8+).

O que e SIMULADO e o que e MODELO ANALITICO (importante para o relatorio):
  * 5G  - PDR, atraso fim-a-fim (media, P95, P99, max), atraso MAC, HARQ, SINR, CQI, RBs: simulados.
  * 5G  - potencia/energia por no: MODELO ANALITICO (constantes P_TX/P_RX/P_IDLE abaixo aplicadas
          a contagem de PDUs MAC). O Simu5G nao tem modelo de energia de UE nesta configuracao.
  * LoRa - entregas, colisoes, perdas por sensibilidade, SF/TP finais, energia: simulados (FLoRa).
  * LoRa - latencia: MODELO ANALITICO (ToA da Semtech + atraso de backhaul fixo). O FLoRa nao
          registra o atraso fim-a-fim por pacote.
"""
import argparse
import csv
import glob
import math
import os
import re
import statistics
import sys

# ---------------------------------------------------------------------------
# Parametros (devem coincidir com generate_configs.py)
# ---------------------------------------------------------------------------
DENSIDADES = [10, 25, 50, 100]
CFG_5G = [("IIoT_5G_100ms", 0.1), ("IIoT_5G_1s", 1.0)]
CFG_LORA = [("IIoT_LoRa_60s", 60.0, 3600.0), ("IIoT_LoRa_300s", 300.0, 7200.0)]
SIM5G_TIME_S = 32.0
SIM5G_WARMUP_S = 2.0
NUM_RBS = 50

# Modelo analitico de energia do UE 5G (valores de referencia, NAO medidos).
# Ordem de grandeza compativel com a literatura de economia de energia de UE NR
# (3GPP TR 38.840); o relatorio deve apresentar a sensibilidade a P_IDLE.
P_TX_MW = 450.0      # transmissao em slot UL (PA a 23 dBm + banda base)
P_RX_MW = 160.0      # recepcao de controle/dados DL
P_IDLE_MW = 25.0     # RRC_CONNECTED com C-DRX entre grants
SLOT_S = 0.001       # tempo ativo contabilizado por PDU MAC

# LoRaWAN
LORA_HEADER_B = 13           # MHDR(1) + FHDR(7) + FPort(1) + MIC(4)
PAYLOAD_B = 32
BACKHAUL_DELAY_MS = 15.0     # gateway -> network server (valor assumido, ver cloudDelays.xml)
DUTY_CYCLE_LIMIT_PCT = 1.0   # sub-banda EU868 g/g1
BATERIA_AA_J = 2.4 * 3.6 * 3600.0   # Li-SOCl2 2400 mAh / 3,6 V = 31.104 J

# t de Student bicaudal 95% para gl = 1..30
T95 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228,
       2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086,
       2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]

NAN = float("nan")


# ---------------------------------------------------------------------------
# Leitura de arquivos OMNeT++
# ---------------------------------------------------------------------------
def parse_sca(path):
    """Retorna (scalars, histograms). scalars[(modulo, nome)] = valor;
    histograms[(modulo, nome)] = {"fields": {...}, "bins": [(borda_inferior, contagem), ...]}"""
    scalars, hists, cur = {}, {}, None
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("scalar "):
                cur = None
                m = re.match(r'^scalar\s+(\S+)\s+(".*?"|\S+)\s+(\S+)$', line)
                if m:
                    try:
                        v = float(m.group(3))
                    except ValueError:
                        v = NAN
                    scalars[(m.group(1), m.group(2).strip('"'))] = v
            elif line.startswith("statistic "):
                m = re.match(r'^statistic\s+(\S+)\s+(".*?"|\S+)$', line)
                cur = (m.group(1), m.group(2).strip('"')) if m else None
                if cur:
                    hists[cur] = {"fields": {}, "bins": []}
            elif cur is not None:
                parts = line.split()
                if parts[0] == "field" and len(parts) >= 3:
                    try:
                        hists[cur]["fields"][parts[1]] = float(parts[2])
                    except ValueError:
                        pass
                elif parts[0] == "bin" and len(parts) >= 3:
                    try:
                        hists[cur]["bins"].append((float(parts[1]), float(parts[2])))
                    except ValueError:
                        pass
                elif parts[0] != "attr":
                    cur = None
    return scalars, hists


def parse_vec(path, modulo, nome, t_min=0.0):
    """Le os valores de um vetor especifico de um .vec (formato texto do OMNeT++ 6)."""
    if not os.path.exists(path):
        return None
    ids, cols, vals = set(), {}, []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for raw in f:
            if raw.startswith("vector "):
                p = raw.split()
                # vector <id> <modulo> <nome> [<colunas>]
                if len(p) >= 4 and p[2] == modulo and p[3].strip('"') == nome:
                    ids.add(p[1])
                    cols[p[1]] = p[4] if len(p) >= 5 else "TV"
                continue
            if not ids or not raw[:1].isdigit():
                continue
            p = raw.split()
            if p[0] not in ids:
                continue
            c = cols[p[0]]
            try:
                t = float(p[1 + c.index("T")])
                v = float(p[1 + c.index("V")])
            except (ValueError, IndexError):
                continue
            if t >= t_min:
                vals.append(v)
    return vals


def percentil_amostras(vals, q):
    """Percentil com interpolacao linear (mesmo metodo do numpy 'linear')."""
    if not vals:
        return NAN
    s = sorted(vals)
    pos = (len(s) - 1) * q / 100.0
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def percentil_histograma(h, q):
    """Percentil aproximado a partir do histograma do .sca, com interpolacao dentro da faixa.
    Considera a faixa de underflow (-inf) e limita o resultado a [min, max]."""
    bins, fl = h.get("bins", []), h.get("fields", {})
    vmin, vmax = fl.get("min", NAN), fl.get("max", NAN)
    if not bins or math.isnan(vmin) or math.isnan(vmax):
        return NAN
    faixas = []
    for k, (borda, cnt) in enumerate(bins):
        lo = vmin if math.isinf(borda) else borda
        hi = bins[k + 1][0] if k + 1 < len(bins) else vmax
        lo, hi = max(lo, vmin), min(hi, vmax)
        if cnt > 0:
            faixas.append((lo, max(hi, lo), cnt))
    total = sum(c for _, _, c in faixas)
    if total <= 0:
        return NAN
    alvo, acc = total * q / 100.0, 0.0
    for lo, hi, cnt in faixas:
        if acc + cnt >= alvo:
            return lo + (hi - lo) * (alvo - acc) / cnt
        acc += cnt
    return vmax


# ---------------------------------------------------------------------------
# Utilitarios
# ---------------------------------------------------------------------------
def media(xs):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return statistics.fmean(xs) if xs else NAN


def ic95(xs):
    xs = [x for x in xs if not (isinstance(x, float) and math.isnan(x))]
    if len(xs) < 2:
        return NAN
    return T95[min(len(xs) - 1, 30) - 1] * statistics.stdev(xs) / math.sqrt(len(xs))


def arquivos_rep(diretorio, cfg, n):
    pad = os.path.join(diretorio, f"{cfg}-N{n}-rep*.sca")
    def rep(p):
        m = re.search(r"-rep(\d+)\.sca$", p)
        return int(m.group(1)) if m else -1
    return sorted(glob.glob(pad), key=rep)


def lora_toa_ms(sf, payload_bytes=PAYLOAD_B + LORA_HEADER_B, bw_hz=125000, cr=1, n_preamble=8, ih=0, crc=1):
    """Time-on-Air (Semtech AN1200.13). LDRO obrigatorio para SF11/SF12 a 125 kHz."""
    tsym = (2 ** sf) / (bw_hz / 1000.0)
    de = 1 if sf >= 11 else 0
    num = 8 * payload_bytes - 4 * sf + 28 + 16 * crc - 20 * ih
    n_payload = 8 + max(math.ceil(num / (4 * (sf - 2 * de))) * (cr + 4), 0)
    return (n_preamble + 4.25) * tsym + n_payload * tsym


TOA_MS = {sf: lora_toa_ms(sf) for sf in range(7, 13)}


def _fmt(v):
    if not isinstance(v, float):
        return v
    if math.isnan(v):
        return ""
    if v.is_integer() and abs(v) < 1e12:
        return int(v)
    return round(v, 6)


def escrever_csv(path, linhas):
    if not linhas:
        return
    cols = list(linhas[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in linhas:
            w.writerow({k: _fmt(v) for k, v in r.items()})
    print(f"  gravado: {path}")


def agregar(reps, chaves_id, extra=None):
    """Media das repeticoes para cada coluna numerica + coluna _ci95."""
    out = {k: reps[0][k] for k in chaves_id}
    out["n_reps"] = len(reps)
    for k, v in reps[0].items():
        if k in chaves_id or k == "rep" or not isinstance(v, (int, float)):
            continue
        xs = [float(r[k]) for r in reps]
        out[k] = media(xs)
        out[k + "_ci95"] = ic95(xs)
    if extra:
        out.update(extra)
    return out


# ---------------------------------------------------------------------------
# 5G (Simu5G)
# ---------------------------------------------------------------------------
def processar_5g(diretorio):
    net = "SingleCell_Standalone"
    srv = f"{net}.server.app[0]"
    t_ativo = SIM5G_TIME_S - SIM5G_WARMUP_S
    por_rep, agregados = [], []

    for cfg, intervalo in CFG_5G:
        for n in DENSIDADES:
            arqs = arquivos_rep(diretorio, cfg, n)
            if not arqs:
                print(f"  AVISO: nenhum .sca para {cfg} N={n} em {diretorio}", file=sys.stderr)
                continue
            reps, amostras_pool, fonte_pct = [], [], set()
            for sca in arqs:
                rep = int(re.search(r"-rep(\d+)\.sca$", sca).group(1))
                sc, hs = parse_sca(sca)
                enviados = sum(sc.get((f"{net}.ue[{i}].app[0]", "packetSent:count"), 0.0) for i in range(n))
                recebidos = sc.get((srv, "packetReceived:count"), 0.0)
                bytes_rx = sc.get((srv, "packetReceived:sum(packetBytes)"), 0.0)
                pdr = recebidos / enviados * 100.0 if enviados else NAN
                if pdr > 100.0:
                    print(f"  AVISO: {cfg} N={n} rep{rep}: PDR {pdr:.3f}% > 100% (pacotes enviados antes do "
                          f"warm-up e recebidos depois). Valor mantido sem truncar.", file=sys.stderr)

                h = hs.get((srv, "endToEndDelay:histogram"), {"fields": {}, "bins": []})
                fl = h["fields"]
                amostras = parse_vec(sca[:-4] + ".vec", srv, "endToEndDelay:vector", SIM5G_WARMUP_S)
                if amostras:
                    p95, p99 = percentil_amostras(amostras, 95), percentil_amostras(amostras, 99)
                    amostras_pool.extend(amostras)
                    fonte_pct.add("vetor")
                else:
                    p95, p99 = percentil_histograma(h, 95), percentil_histograma(h, 99)
                    fonte_pct.add("histograma")

                def media_ues(mod_fmt, nome, escala=1.0):
                    xs = [sc.get((mod_fmt.format(i), nome), NAN) for i in range(n)]
                    return media(xs) * escala

                mac = net + ".ue[{}].cellularNic.nrMac"
                phy = net + ".ue[{}].cellularNic.nrPhy"
                chm = net + ".ue[{}].cellularNic.nrChannelModel[0]"
                pdus_tx = sum(sc.get((mac.format(i), "sentPacketToLowerLayer:count"), 0.0) for i in range(n))
                pdus_rx = sum(sc.get((mac.format(i), "receivedPacketFromLowerLayer:count"), 0.0) for i in range(n))
                rbs_ul = sc.get((f"{net}.gnb.cellularNic.mac", "avgServedBlocksUl:mean"), NAN)

                # Modelo analitico de energia (ver cabecalho)
                f_tx = min(1.0, (pdus_tx / n) * SLOT_S / t_ativo)
                f_rx = min(1.0 - f_tx, (pdus_rx / n) * SLOT_S / t_ativo)
                p_mw = P_TX_MW * f_tx + P_RX_MW * f_rx + P_IDLE_MW * (1.0 - f_tx - f_rx)
                rx_por_ue = recebidos / n
                e_pkt_mj = p_mw * t_ativo / rx_por_ue if rx_por_ue else NAN

                linha = {
                    "config": cfg, "interval_s": intervalo, "num_nodes": n, "rep": rep,
                    "packets_sent": enviados, "packets_received": recebidos, "pdr_pct": pdr,
                    "e2e_delay_mean_ms": fl.get("mean", NAN) * 1e3,
                    "e2e_delay_stddev_ms": fl.get("stddev", NAN) * 1e3,
                    "e2e_delay_min_ms": fl.get("min", NAN) * 1e3,
                    "e2e_delay_p95_ms": p95 * 1e3,
                    "e2e_delay_p99_ms": p99 * 1e3,
                    "e2e_delay_max_ms": fl.get("max", NAN) * 1e3,
                    "ran_mac_delay_ul_ms": media_ues(mac, "macDelayUl:mean", 1e3),
                    "harq_tx_attempts_ul": media_ues(mac, "harqTxAttemptsUl:mean"),
                    "harq_err_1st_ul_pct": media_ues(mac, "harqErrorRate_1st_Ul:mean", 100.0),
                    "mac_pkt_loss_ul_pct": media_ues(mac, "macPacketLossUl:mean", 100.0),
                    "sinr_ul_mean_db": media_ues(chm, "rcvdSinrUl:mean"),
                    "cqi_ul_mean": media_ues(phy, "averageCqiUl:mean"),
                    "gnb_avg_served_rbs_ul": rbs_ul,
                    "gnb_rb_occupancy_pct": rbs_ul / NUM_RBS * 100.0,
                    "app_throughput_kbps": bytes_rx * 8.0 / (t_ativo * 1000.0),
                    "ue_tx_active_frac": f_tx,
                    "ue_rx_active_frac": f_rx,
                    "power_model_mean_per_node_mW": p_mw,
                    "energy_model_per_delivered_pkt_mJ": e_pkt_mj,
                }
                reps.append(linha)
                por_rep.append(linha)

            extra = {"percentile_source": "+".join(sorted(fonte_pct))}
            ag = agregar(reps, ["config", "interval_s", "num_nodes"], extra)
            if amostras_pool and fonte_pct == {"vetor"}:
                # percentis sobre todas as amostras de todas as repeticoes (mais robusto que media de P99)
                ag["e2e_delay_p95_pooled_ms"] = percentil_amostras(amostras_pool, 95) * 1e3
                ag["e2e_delay_p99_pooled_ms"] = percentil_amostras(amostras_pool, 99) * 1e3
                ag["e2e_delay_max_pooled_ms"] = max(amostras_pool) * 1e3
            agregados.append(ag)
    return por_rep, agregados


# ---------------------------------------------------------------------------
# LoRaWAN (FLoRa)
# ---------------------------------------------------------------------------
def processar_lora(diretorio):
    net = "LoRaNetworkTest"
    ns = f"{net}.networkServer.app[0]"
    gw_rx = f"{net}.loRaGW[0].LoRaGWNic.radio.receiver"
    por_rep, agregados = [], []

    for cfg, intervalo, dur in CFG_LORA:
        for n in DENSIDADES:
            arqs = arquivos_rep(diretorio, cfg, n)
            if not arqs:
                print(f"  AVISO: nenhum .sca para {cfg} N={n} em {diretorio}", file=sys.stderr)
                continue
            reps = []
            for sca in arqs:
                rep = int(re.search(r"-rep(\d+)\.sca$", sca).group(1))
                sc, _ = parse_sca(sca)
                recebidos = sc.get((ns, "totalReceivedPackets"), 0.0)
                der_ns = sc.get((ns, "LoRa_NS_DER"), NAN)
                colisoes = sc.get((gw_rx, "numCollisions"), 0.0)
                abaixo_sens = sc.get((gw_rx, "rcvBelowSensitivity"), 0.0)

                enviados, energias, sfs, tps, adr = 0.0, [], [], [], 0.0
                for i in range(n):
                    app = f"{net}.loRaNodes[{i}].app[0]"
                    eng = f"{net}.loRaNodes[{i}].LoRaNic.radio.energyConsumer"
                    enviados += sc.get((app, "sentPackets"), 0.0)
                    energias.append(sc.get((eng, "totalEnergyConsumed"), NAN))
                    sfs.append(sc.get((app, "finalSF"), NAN))
                    tps.append(sc.get((app, "finalTP"), NAN))
                    adr += sc.get((app, "receivedADRCommands"), 0.0)

                por_sf = {sf: sc.get((ns, f"counterUniqueReceivedPacketsPerSF SF{sf}"), 0.0) for sf in range(7, 13)}
                tot_sf = sum(por_sf.values())
                ativos = [sf for sf in range(7, 13) if por_sf[sf] > 0]
                toa_med = sum(por_sf[sf] * TOA_MS[sf] for sf in ativos) / tot_sf if tot_sf else NAN
                toa_min = TOA_MS[min(ativos)] if ativos else NAN
                toa_max = TOA_MS[max(ativos)] if ativos else NAN

                e_tot = sum(e for e in energias if not math.isnan(e))
                e_no = media(energias)
                p_no_mw = e_no / dur * 1e3
                linha = {
                    "config": cfg, "interval_s": intervalo, "sim_duration_s": dur, "num_nodes": n, "rep": rep,
                    "packets_sent": enviados, "packets_received": recebidos,
                    "delivery_ratio_pct": recebidos / enviados * 100.0 if enviados else NAN,
                    "der_ns_pct": der_ns * 100.0,
                    "collisions_gw": colisoes, "below_sensitivity_gw": abaixo_sens,
                    "losses_other": enviados - recebidos - colisoes - abaixo_sens,
                    "collision_rate_pct": colisoes / enviados * 100.0 if enviados else NAN,
                    "toa_mean_delivered_ms": toa_med, "toa_min_ms": toa_min, "toa_max_ms": toa_max,
                    "e2e_delay_analytic_mean_ms": toa_med + BACKHAUL_DELAY_MS,
                    "e2e_delay_analytic_max_ms": toa_max + BACKHAUL_DELAY_MS,
                    "max_duty_cycle_pct": toa_max / (intervalo * 1000.0) * 100.0,
                    "energy_total_J": e_tot, "energy_mean_per_node_J": e_no,
                    "power_mean_per_node_mW": p_no_mw,
                    "battery_life_years_aa": BATERIA_AA_J / (p_no_mw / 1e3) / (365.25 * 86400) if p_no_mw > 0 else NAN,
                    "energy_per_delivered_pkt_mJ": e_tot * 1e3 / recebidos if recebidos else NAN,
                    "final_sf_mean": media(sfs), "final_tp_mean_dbm": media(tps),
                    "adr_commands_received": adr,
                }
                for sf in range(7, 13):
                    linha[f"pkts_sf{sf}"] = por_sf[sf]
                reps.append(linha)
                por_rep.append(linha)
            agregados.append(agregar(reps, ["config", "interval_s", "sim_duration_s", "num_nodes"]))
    return por_rep, agregados


def resumo(ag5, agl):
    linhas = []
    for r in ag5:
        p99 = r.get("e2e_delay_p99_pooled_ms", r["e2e_delay_p99_ms"])
        mx = r.get("e2e_delay_max_pooled_ms", r["e2e_delay_max_ms"])
        linhas.append({
            "technology": "5G NR Privado (Standalone)",
            "profile": "5G (100 ms)" if r["interval_s"] < 1 else "5G (1 s)",
            "num_nodes": r["num_nodes"], "n_reps": r["n_reps"],
            "packets_sent": r["packets_sent"], "packets_received": r["packets_received"],
            "delivery_ratio_pct": r["pdr_pct"],
            "e2e_latency_mean_ms": r["e2e_delay_mean_ms"],
            "e2e_latency_p99_ms": p99, "e2e_latency_max_ms": mx,
            "latency_source": "simulada (Simu5G)",
            "power_per_node_mW": r["power_model_mean_per_node_mW"],
            "energy_per_pkt_mJ": r["energy_model_per_delivered_pkt_mJ"],
            "energy_source": "modelo analitico (P_TX/P_RX/P_IDLE)",
            "lora_collisions_gw": "",
            "nr_harq_retx_per_pkt": r["harq_tx_attempts_ul"] - 1.0,
        })
    for r in agl:
        linhas.append({
            "technology": "LoRaWAN (Classe A + ADR)",
            "profile": f"LoRaWAN ({int(r['interval_s'])} s)",
            "num_nodes": r["num_nodes"], "n_reps": r["n_reps"],
            "packets_sent": r["packets_sent"], "packets_received": r["packets_received"],
            "delivery_ratio_pct": r["delivery_ratio_pct"],
            "e2e_latency_mean_ms": r["e2e_delay_analytic_mean_ms"],
            "e2e_latency_p99_ms": "",
            "e2e_latency_max_ms": r["e2e_delay_analytic_max_ms"],
            "latency_source": f"analitica (ToA + {BACKHAUL_DELAY_MS:.0f} ms)",
            "power_per_node_mW": r["power_mean_per_node_mW"],
            "energy_per_pkt_mJ": r["energy_per_delivered_pkt_mJ"],
            "energy_source": "simulada (FLoRa LoRaEnergyConsumer)",
            "lora_collisions_gw": r["collisions_gw"],
            "nr_harq_retx_per_pkt": "",
        })
    return linhas


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sca-5g", default="~/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g/results")
    ap.add_argument("--sca-lora", default="~/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan/results")
    ap.add_argument("--out", default=os.path.join(aqui, "..", "resultados"))
    a = ap.parse_args()
    out = os.path.abspath(os.path.expanduser(a.out))
    os.makedirs(out, exist_ok=True)

    print("ToA (ms) para 45 B, BW 125 kHz, CR 4/5:",
          ", ".join(f"SF{sf}={TOA_MS[sf]:.2f}" for sf in range(7, 13)))
    r5, a5 = processar_5g(os.path.expanduser(a.sca_5g))
    rl, al = processar_lora(os.path.expanduser(a.sca_lora))
    if not a5 and not al:
        sys.exit("Nenhum resultado encontrado. Confira --sca-5g e --sca-lora.")

    escrever_csv(os.path.join(out, "iiot_5g_metrics_por_repeticao.csv"), r5)
    escrever_csv(os.path.join(out, "iiot_lorawan_metrics_por_repeticao.csv"), rl)
    escrever_csv(os.path.join(out, "iiot_5g_metrics.csv"), a5)
    escrever_csv(os.path.join(out, "iiot_lorawan_metrics.csv"), al)
    escrever_csv(os.path.join(out, "iiot_comparison_summary.csv"), resumo(a5, al))


if __name__ == "__main__":
    main()
