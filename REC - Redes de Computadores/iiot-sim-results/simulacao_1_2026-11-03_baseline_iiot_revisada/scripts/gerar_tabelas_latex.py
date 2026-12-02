"""
Gera, a partir dos CSVs de resultados/, os arquivos LaTeX usados no relatorio do trabalho:

  macros_resultados.tex   numeros citados no texto (\newcommand)
  tab_resultados_5g.tex   tabela de resultados do 5G NR
  tab_resultados_lora.tex tabela de resultados do LoRaWAN

Uso:
  python3 gerar_tabelas_latex.py --out "<pasta do main.tex>/resultados"

Com 1 repeticao (execucao de 03/11/2026) os valores aparecem sem intervalo; com varias
repeticoes (nova execucao) aparecem como media +- IC 95%, e o P99 do 5G e preenchido.
"""
import argparse
import csv
import math
import os


def ler(path):
    with open(path, newline="", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        for k, v in list(r.items()):
            try:
                r[k] = float(v) if v != "" else float("nan")
            except ValueError:
                pass
    return linhas


def vazio(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def num(x, casas=2):
    if vazio(x):
        return "--"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def comic(r, col, casas=2):
    """valor ou valor $\\pm$ ic95"""
    v, ic = r.get(col), r.get(col + "_ci95")
    if vazio(ic) or ic == 0:
        return num(v, casas)
    return f"{num(v, casas)}~$\\pm$~{num(ic, casas)}"


def faixa(vals, casas=2):
    vals = [v for v in vals if not vazio(v)]
    return num(min(vals), casas), num(max(vals), casas)


def tabela_5g(g5):
    tem_p99 = any(not vazio(r.get("e2e_delay_p99_pooled_ms", r.get("e2e_delay_p99_ms"))) for r in g5)
    L = [r"\begin{tabular}{|l|r|r|r|r|r|r|r|r|}", r"\hline",
         r"\textbf{Perfil} & \textbf{N} & \textbf{PDR (\%)} & \textbf{Lat. média} & \textbf{Lat. P99} & "
         r"\textbf{Lat. máx.} & \textbf{RBs (\%)} & \textbf{Pot.* (mW)} & \textbf{En.* (mJ/pkt)} \\ \hline"]
    for r in sorted(g5, key=lambda r: (r["interval_s"], r["num_nodes"])):
        perfil = "100 ms" if r["interval_s"] < 1 else "1 s"
        p99 = r.get("e2e_delay_p99_pooled_ms")
        if vazio(p99):
            p99 = r.get("e2e_delay_p99_ms")
        mx = r.get("e2e_delay_max_pooled_ms")
        if vazio(mx):
            mx = r.get("e2e_delay_max_ms")
        L.append(f"{perfil} & {int(r['num_nodes'])} & {comic(r, 'pdr_pct', 2)} & {comic(r, 'e2e_delay_mean_ms', 2)} & "
                 f"{num(p99, 2)} & {num(mx, 1)} & {num(r['gnb_rb_occupancy_pct'], 2)} & "
                 f"{comic(r, 'power_model_mean_per_node_mW', 1)} & {comic(r, 'energy_model_per_delivered_pkt_mJ', 2)} \\\\ \\hline")
    L.append(r"\end{tabular}")
    return "\n".join(L) + "\n", tem_p99


def tabela_lora(gl):
    L = [r"\begin{tabular}{|l|r|r|r|r|r|r|r|r|r|}", r"\hline",
         r"\textbf{Perfil} & \textbf{N} & \textbf{Entrega (\%)} & \textbf{Colis.} & \textbf{Sensib.} & "
         r"\textbf{Lat.$^\dagger$ (ms)} & \textbf{DC máx. (\%)} & \textbf{Pot. (mW)} & \textbf{Bat. (anos)} & "
         r"\textbf{En. (mJ/pkt)} \\ \hline"]
    for r in sorted(gl, key=lambda r: (r["interval_s"], r["num_nodes"])):
        L.append(f"{int(r['interval_s'])} s & {int(r['num_nodes'])} & {comic(r, 'delivery_ratio_pct', 2)} & "
                 f"{num(r['collisions_gw'], 0)} & {num(r['below_sensitivity_gw'], 0)} & "
                 f"{num(r['e2e_delay_analytic_mean_ms'], 0)} & {num(r['max_duty_cycle_pct'], 2)} & "
                 f"{comic(r, 'power_mean_per_node_mW', 3)} & {num(r['battery_life_years_aa'], 2)} & "
                 f"{comic(r, 'energy_per_delivered_pkt_mJ', 1)} \\\\ \\hline")
    L.append(r"\end{tabular}")
    return "\n".join(L) + "\n"


def macros(g5, gl, tem_p99):
    def sel(d, cfg, n=None):
        return [r for r in d if r["config"] == cfg and (n is None or int(r["num_nodes"]) == n)]

    n_reps = int(max(r.get("n_reps", 1) for r in g5 + gl))
    m = {}
    m["nRepeticoes"] = str(n_reps)
    if n_reps > 1:
        m["notaResultados"] = (f"Valores médios de {n_reps} repetições independentes; quando indicado, "
                               r"$\pm$ corresponde ao intervalo de confiança de 95\%.")
    else:
        m["notaResultados"] = (r"Resultados preliminares (execução de 03/11/2026): uma repetição por cenário, "
                               r"10~s de medição no 5G e canal LoRa com $d_0 = 150$~m. Os demais parâmetros "
                               r"seguem a Tabela~\ref{tab:parametros}.")

    m["nrLatMediaMin"], m["nrLatMediaMax"] = faixa([r["e2e_delay_mean_ms"] for r in g5])
    c100 = sel(g5, "IIoT_5G_100ms", 100)[0]
    mx = c100.get("e2e_delay_max_pooled_ms")
    m["nrLatMaxCem"] = num(c100["e2e_delay_max_ms"] if vazio(mx) else mx, 1)
    p99 = c100.get("e2e_delay_p99_pooled_ms")
    if vazio(p99):
        p99 = c100.get("e2e_delay_p99_ms")
    m["nrPNoventaNoveTexto"] = (f"o percentil 99 foi de {num(p99, 1)}~ms" if tem_p99 and not vazio(p99)
                                else "o percentil 99 não pôde ser determinado nesta execução")
    m["nrRBMax"] = num(max(r["gnb_rb_occupancy_pct"] for r in g5), 2)
    m["nrPotUmSeg"] = num(sum(r["power_model_mean_per_node_mW"] for r in sel(g5, "IIoT_5G_1s")) / 4, 1)
    m["nrPotCemMs"] = num(sum(r["power_model_mean_per_node_mW"] for r in sel(g5, "IIoT_5G_100ms")) / 4, 1)
    m["nrEnergiaCemMs"] = num(sum(r["energy_model_per_delivered_pkt_mJ"] for r in sel(g5, "IIoT_5G_100ms")) / 4, 2)
    m["nrPdrMin"] = num(min(r["pdr_pct"] for r in g5), 2)

    l300, l60 = sel(gl, "IIoT_LoRa_300s"), sel(gl, "IIoT_LoRa_60s")
    m["loraEntregaTrezentosMin"], m["loraEntregaTrezentosMax"] = faixa([r["delivery_ratio_pct"] for r in l300], 1)
    m["loraEntregaSessentaMin"], m["loraEntregaSessentaMax"] = faixa([r["delivery_ratio_pct"] for r in l60], 1)
    m["loraPotTrezentosMin"], m["loraPotTrezentosMax"] = faixa([r["power_mean_per_node_mW"] for r in l300], 2)
    m["loraPotSessentaMin"], m["loraPotSessentaMax"] = faixa([r["power_mean_per_node_mW"] for r in l60], 2)
    m["loraBateriaMin"], m["loraBateriaMax"] = faixa([r["battery_life_years_aa"] for r in l300], 1)
    m["loraEnergiaMin"], m["loraEnergiaMax"] = faixa([r["energy_per_delivered_pkt_mJ"] for r in gl], 1)
    s100 = sel(gl, "IIoT_LoRa_60s", 100)[0]
    m["loraColisoesSessentaCem"] = num(s100["collisions_gw"], 0)
    m["loraPerdasSessentaCem"] = num(s100["packets_sent"] - s100["packets_received"], 0)
    m["loraDCMaxSessenta"] = num(s100["max_duty_cycle_pct"], 2)
    s10, s25 = sel(gl, "IIoT_LoRa_60s", 10)[0], sel(gl, "IIoT_LoRa_60s", 25)[0]
    m["loraSensibSessentaVinteCinco"] = num(s25["below_sensitivity_gw"], 0)
    m["loraColisoesSessentaVinteCinco"] = num(s25["collisions_gw"], 0)
    m["loraSensibSessentaDez"] = num(s10["below_sensitivity_gw"], 0)
    m["loraColisoesSessentaDez"] = num(s10["collisions_gw"], 0)
    m["loraSFFinalCemMin"], m["loraSFFinalCemMax"] = faixa([r["final_sf_mean"] for r in gl if int(r["num_nodes"]) == 100], 2)

    p_lora = [r["power_mean_per_node_mW"] for r in gl]
    p_nr = [r["power_model_mean_per_node_mW"] for r in g5]
    m["razaoPotMin"] = num(min(p_nr) / max(p_lora), 0)
    m["razaoPotMax"] = num(max(p_nr) / min(p_lora), 0)

    linhas = ["% Arquivo gerado por gerar_tabelas_latex.py a partir dos CSVs de resultados. Nao editar a mao."]
    for k, v in m.items():
        linhas.append(f"\\newcommand{{\\{k}}}{{{v}}}")
    return "\n".join(linhas) + "\n"


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--res", default=os.path.join(aqui, "..", "resultados"))
    ap.add_argument("--out", required=True, help="pasta de saida (ex.: <pasta do main.tex>/resultados)")
    a = ap.parse_args()
    g5 = ler(os.path.join(a.res, "iiot_5g_metrics.csv"))
    gl = ler(os.path.join(a.res, "iiot_lorawan_metrics.csv"))
    os.makedirs(a.out, exist_ok=True)
    t5, tem_p99 = tabela_5g(g5)
    arquivos = {"tab_resultados_5g.tex": t5, "tab_resultados_lora.tex": tabela_lora(gl),
                "macros_resultados.tex": macros(g5, gl, tem_p99)}
    for nome, txt in arquivos.items():
        p = os.path.join(a.out, nome)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        print(f"  gravado: {p}")


if __name__ == "__main__":
    main()
