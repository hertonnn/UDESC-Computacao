# Reexecução da Simulação 1 (revisada)

Guia para refazer a simulação na máquina que tem os *workspaces* do OMNeT++ (WSL2 + `opp_env`). A configuração revisada usa 5 repetições por cenário, 30 s de medição no 5G, gravação do vetor de atraso fim-a-fim e o canal LoRa de referência (`d0 = 40 m`).

## Pré-requisitos

Mesmo ambiente usado em 03/11/2026 e na Simulação 2:

* WSL2 com a distribuição usada pelos atalhos `.bat` (`opp_env`);
* `~/iiot-sim/workspace-5g/` com `simu5g-1.8.0` e `inet-4.7.0` compilados;
* `~/iiot-sim/workspace-lorawan/` com `flora-1.3.2` e `inet-4.6.0` compilados;
* Python 3.8+ com `matplotlib` (`pip install -r scripts/requirements.txt`). O `parse_results.py` usa só a biblioteca padrão.

Se o layout for outro, ajuste as variáveis no topo de `scripts/run_sim1.sh` (ou exporte `BASE=/outro/caminho`).

## Passo a passo

**1. Copiar esta pasta para o WSL**, por exemplo para `~/iiot-sim/simulacao_1_revisada/`.

**2. Rodar tudo:**

```bash
cd ~/iiot-sim/simulacao_1_revisada/scripts
sed -i 's/\r$//' run_sim1.sh      # só se a pasta passou pelo Windows e o bash reclamar de '\r'
JOBS=4 bash run_sim1.sh
```

O script:

1. gera `configs/*.ini` e grava o `omnetpp.ini` em `simulations/nr/iiot_5g/` (Simu5G) e `simulations/iiot_lorawan/` (FLoRa);
2. confere `demo.xml`, `cloudDelays.xml` e `energyConsumptionParameters.xml` (copia dos diretórios padrão dos frameworks se faltarem);
3. executa as 40 rodadas do Simu5G e as 40 do FLoRa em `results_revisada/`, **sem sobrescrever** os resultados de 03/11, que ficam em `results/`;
4. gera os CSVs em `resultados/` e as figuras em `figuras/`.

Para refazer só a análise: `ETAPA=analise bash run_sim1.sh`.

**3. Conferir antes de usar os números:**

* **Vetor de atraso gravado:** em `iiot_5g_metrics.csv`, a coluna `percentile_source` deve ser `vetor`. Se aparecer `histograma`, o vetor não foi gravado; confira o nome do sinal no NED do `UdpSink` (`endToEndDelay`) e a linha `*.server.app[0].endToEndDelay:vector.vector-recording = true` do `.ini`.
* **`d0` aplicado:** procure no `.sca` do FLoRa a linha `param` ou `config` com `pathLoss.d0 = 40m`, ou rode uma vez no Qtenv e confira o parâmetro do módulo `LoRaMedium.pathLoss`.
* **Repetições:** `n_reps = 5` em todas as linhas dos CSVs agregados.
* **Avisos do `parse_results.py`:** PDR > 100% indica pacotes enviados antes do *warm-up* e recebidos depois; o valor não é truncado.

**4. Tempo estimado.** A rodada mais pesada é a do FLoRa com 300 s e N = 100 (7200 s simulados). Com `JOBS=4`, conte algumas horas no total. Se `opp_runall` não estiver no PATH, as rodadas são executadas em sequência.

**5. Atualizar o relatório do trabalho (`Trabalho___Redes/main.tex`).** As tabelas de resultados e os números citados no texto vêm de arquivos gerados a partir dos CSVs. Depois da reexecução, regenere-os e copie as figuras:

```bash
python3 scripts/gerar_tabelas_latex.py --out "<pasta do main.tex>/resultados"
cp figuras/*.png "<pasta do main.tex>/figuras/"
```

Em seguida, revise no `main.tex` os parágrafos marcados com `% revisar` (são afirmações qualitativas que podem mudar, sobretudo as do LoRaWAN com `d0 = 40 m`).

**6. Atualizar este relatório da simulação** com os CSVs novos:

* §2.1: incluir as colunas P95/P99 (use `e2e_delay_p99_pooled_ms`, calculado sobre as amostras das 5 repetições) e apresentar as métricas como média ± IC 95% (colunas `*_ci95`);
* §2.2 e §3: refazer a análise do LoRaWAN com `d0 = 40 m` (espera-se SF maior e mais perdas);
* §3.2 e §4: decidir, com o P99, se a afirmação de latência < 15 ms se sustenta nos cenários densos;
* remover as marcas ⟳ e o aviso do topo do relatório;
* atualizar o status em `DESCRICAO_E_METADADOS_SIMULACAO_1.md`.

## Arquivos que mudam com a reexecução

| Arquivo | Muda? |
| :--- | :--- |
| `configs/*` | Não (já estão na versão revisada) |
| `resultados/iiot_*_metrics.csv`, `iiot_comparison_summary.csv` | Sim (substituídos) |
| `resultados/iiot_*_metrics_por_repeticao.csv` | Criados |
| `resultados/execucao_2026-11-03_original/` | Não (preservado) |
| `figuras/*.png` | Sim (com barras de IC 95% e P99) |

## Parâmetros que podem ser ajustados

Todos ficam no topo de `scripts/generate_configs.py` (e os correspondentes em `scripts/parse_results.py`):

| Parâmetro | Valor | Observação |
| :--- | :--- | :--- |
| `REPEAT` | 5 | repetições por cenário |
| `SIM5G_TIME_S` / `SIM5G_WARMUP_S` | 32 / 2 | se mudar, atualize também `parse_results.py` |
| `LORA_D0_M` | 40 | use 150 para reproduzir a execução de 03/11 |
| `P_TX_MW`, `P_RX_MW`, `P_IDLE_MW` | 450 / 160 / 25 | modelo de energia do UE 5G (só em `parse_results.py`) |
| `BACKHAUL_DELAY_MS` | 15 | latência analítica do LoRa (só em `parse_results.py`) |
