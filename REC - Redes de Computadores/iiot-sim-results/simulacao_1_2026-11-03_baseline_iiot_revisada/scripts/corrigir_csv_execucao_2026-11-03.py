"""
Corrige os CSVs da execucao de 03/11/2026 SEM reexecutar a simulacao (os .sca nao estao disponiveis).

Entrada : resultados/execucao_2026-11-03_original/*.csv  (copia intacta dos CSVs originais)
Saida   : resultados/iiot_5g_metrics.csv, iiot_lorawan_metrics.csv, iiot_comparison_summary.csv
          no mesmo formato gerado por parse_results.py, para que plot_figures.py funcione igual.

Correcoes aplicadas:
  5G
    * P95/P99 apagados: o script original devolvia a borda inferior da faixa do histograma e
      descartava a faixa de underflow, gerando valores abaixo do minimo medido. So podem ser
      recalculados com os .sca/.vec (ou reexecutando com generate_configs.py revisado).
    * Colunas de potencia/energia renomeadas para *_model_* (sao modelo analitico, nao simulacao).
    * Acrescentada a ocupacao de RBs em %.
  LoRaWAN
    * delivery_ratio_pct = recebidos / enviados (o DER do network server fica em der_ns_pct).
    * Latencia renomeada para *_analytic_* e acrescentado o maximo analitico (ToA max + backhaul).
    * Acrescentados: perdas nao explicadas por colisao/sensibilidade, duty cycle maximo e
      autonomia estimada de bateria AA.
  Resumo
    * Colunas separadas para colisoes LoRa (contagem) e retransmissoes HARQ (por pacote),
      e indicacao da origem de cada metrica (simulada x analitica).
"""
import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse_results as pr  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, "..", "resultados")
ORIG = os.path.join(RES, "execucao_2026-11-03_original")
NAN = float("nan")


def ler(nome):
    with open(os.path.join(ORIG, nome), newline="", encoding="utf-8") as f:
        return [{k: (float(v) if k != "config" else v) for k, v in r.items()} for r in csv.DictReader(f)]


def corrigir_5g():
    out = []
    for r in ler("iiot_5g_metrics.csv"):
        out.append({
            "config": r["config"], "interval_s": r["interval_s"], "num_nodes": int(r["num_nodes"]), "n_reps": 1,
            "packets_sent": r["packets_sent"], "packets_received": r["packets_received"], "pdr_pct": r["pdr_pct"],
            "e2e_delay_mean_ms": r["e2e_delay_mean_ms"], "e2e_delay_stddev_ms": r["e2e_delay_stddev_ms"],
            "e2e_delay_min_ms": r["e2e_delay_min_ms"],
            "e2e_delay_p95_ms": NAN, "e2e_delay_p99_ms": NAN,
            "e2e_delay_max_ms": r["e2e_delay_max_ms"],
            "ran_mac_delay_ul_ms": r["ran_mac_delay_ul_ms"], "harq_tx_attempts_ul": r["harq_tx_attempts_ul"],
            "harq_err_1st_ul_pct": r["harq_err_1st_ul_pct"], "mac_pkt_loss_ul_pct": r["mac_pkt_loss_ul_pct"],
            "sinr_ul_mean_db": r["sinr_ul_mean_db"], "cqi_ul_mean": r["cqi_ul_mean"],
            "gnb_avg_served_rbs_ul": r["gnb_avg_served_rbs_ul"],
            "gnb_rb_occupancy_pct": r["gnb_avg_served_rbs_ul"] / pr.NUM_RBS * 100.0,
            "app_throughput_kbps": r["app_throughput_kbps"],
            "power_model_mean_per_node_mW": r["power_mean_per_node_mW"],
            "energy_model_per_delivered_pkt_mJ": r["energy_per_delivered_pkt_mJ"],
            "percentile_source": "invalido (recalcular a partir dos .sca/.vec)",
        })
    return out


def corrigir_lora():
    out = []
    for r in ler("iiot_lorawan_metrics.csv"):
        env, rec = r["packets_sent"], r["packets_received"]
        p = r["power_mean_per_node_mW"]
        linha = {
            "config": r["config"], "interval_s": r["interval_s"], "sim_duration_s": r["sim_duration_s"],
            "num_nodes": int(r["num_nodes"]), "n_reps": 1,
            "packets_sent": env, "packets_received": rec,
            "delivery_ratio_pct": rec / env * 100.0, "der_ns_pct": r["der_pct"],
            "collisions_gw": r["collisions_gw"], "below_sensitivity_gw": r["below_sensitivity_gw"],
            "losses_other": env - rec - r["collisions_gw"] - r["below_sensitivity_gw"],
            "collision_rate_pct": r["collision_rate_pct"],
            "toa_mean_delivered_ms": r["toa_mean_ms"], "toa_min_ms": r["toa_min_ms"], "toa_max_ms": r["toa_max_ms"],
            "e2e_delay_analytic_mean_ms": r["e2e_delay_mean_ms"],
            "e2e_delay_analytic_max_ms": r["toa_max_ms"] + pr.BACKHAUL_DELAY_MS,
            "max_duty_cycle_pct": r["toa_max_ms"] / (r["interval_s"] * 1000.0) * 100.0,
            "energy_total_J": r["energy_total_J"], "energy_mean_per_node_J": r["energy_mean_per_node_J"],
            "power_mean_per_node_mW": p,
            "battery_life_years_aa": pr.BATERIA_AA_J / (p / 1e3) / (365.25 * 86400),
            "energy_per_delivered_pkt_mJ": r["energy_per_delivered_pkt_mJ"],
            "final_sf_mean": r["final_sf_mean"], "final_tp_mean_dbm": r["final_tp_mean_dbm"],
            "adr_commands_received": r["adr_commands_received"],
        }
        for sf in range(7, 13):
            linha[f"pkts_sf{sf}"] = r[f"pkts_sf{sf}"]
        out.append(linha)
    return out


def main():
    if not os.path.isdir(ORIG):
        sys.exit(f"Pasta com os CSVs originais nao encontrada: {ORIG}")
    a5, al = corrigir_5g(), corrigir_lora()
    pr.escrever_csv(os.path.join(RES, "iiot_5g_metrics.csv"), a5)
    pr.escrever_csv(os.path.join(RES, "iiot_lorawan_metrics.csv"), al)
    pr.escrever_csv(os.path.join(RES, "iiot_comparison_summary.csv"), pr.resumo(a5, al))


if __name__ == "__main__":
    main()
