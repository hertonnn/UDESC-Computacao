# Metadados e Descrição da Simulação 1 — Baseline Comparativo IIoT (5G Privado vs. LoRaWAN) — Versão Revisada

| Campo | Detalhamento |
| :--- | :--- |
| **Identificador** | Simulação 1 — Baseline IIoT (célula única, payload fixo de 32 B) — revisada |
| **Execução dos resultados** | 03/11/2026 (1 repetição por cenário) |
| **Revisão** | 25/11/2026: correções de análise, documentação e configuração (ver §4) |
| **Ambiente** | OMNeT++ 6.5.0 no WSL2 (`opp_env` + `Nix`), dois *workspaces* isolados |
| **Pilha 5G** | Simu5G 1.8.0 + INET 4.7.0 (`SingleCell_Standalone`, 50 RBs, HARQ) |
| **Pilha LoRaWAN** | FLoRa 1.3.2 + INET 4.6.0 (`LoRaNetworkTest`, Classe A, EU868, ADR `avg`) |
| **Cenários** | 16 (2 tecnologias × 2 perfis de tráfego × 4 densidades: N = 10, 25, 50, 100) |
| **Status** | **Análise corrigida; reexecução pendente** para P95/P99, intervalos de confiança e canal LoRa de referência ([`REEXECUCAO.md`](REEXECUCAO.md)) |

---

## 1. Objetivo

Estabelecer uma linha de base reprodutível entre uma rede **5G privada (NR Standalone)** e uma rede **LoRaWAN (Classe A com ADR)** numa planta industrial de `1000 m × 1000 m`, mantendo fixos:

1. as **coordenadas `(x_i, y_i)`** dos sensores (espiral áurea de 40 m a 479 m ao redor da estação base em `(500 m, 500 m)`);
2. o **payload de aplicação de 32 B**;
3. a progressão de densidade **N = 10, 25, 50 e 100**.

---

## 2. Inventário da Pasta

| Caminho | Conteúdo |
| :--- | :--- |
| [`RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md`](RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md) | Relatório técnico revisado |
| [`REEXECUCAO.md`](REEXECUCAO.md) | Passo a passo para refazer a simulação na máquina com os *workspaces* |
| [`configs/sensor_positions.csv`](configs/sensor_positions.csv) | Coordenadas, distância, SF e TP iniciais dos 100 sensores |
| [`configs/iiot_5g_omnetpp.ini`](configs/iiot_5g_omnetpp.ini) | Configuração **revisada** do Simu5G (a ser executada) |
| [`configs/iiot_lorawan_omnetpp.ini`](configs/iiot_lorawan_omnetpp.ini) | Configuração **revisada** do FLoRa (a ser executada) |
| [`resultados/iiot_5g_metrics.csv`](resultados/iiot_5g_metrics.csv) | Métricas 5G corrigidas (execução de 03/11) |
| [`resultados/iiot_lorawan_metrics.csv`](resultados/iiot_lorawan_metrics.csv) | Métricas LoRaWAN corrigidas (execução de 03/11) |
| [`resultados/iiot_comparison_summary.csv`](resultados/iiot_comparison_summary.csv) | Resumo lado a lado, com a origem (simulada/analítica) de cada métrica |
| [`resultados/execucao_2026-11-03_original/`](resultados/execucao_2026-11-03_original/) | CSVs originais de 03/11, sem alteração |
| [`figuras/`](figuras/) | 5 figuras (300 DPI) regeneradas a partir dos CSVs corrigidos |
| [`scripts/generate_configs.py`](scripts/generate_configs.py) | Gera `sensor_positions.csv` e os dois `.ini` revisados |
| [`scripts/run_sim1.sh`](scripts/run_sim1.sh) | Executa tudo no WSL: gera configs, simula, analisa e plota |
| [`scripts/parse_results.py`](scripts/parse_results.py) | `.sca`/`.vec` → CSVs (média, IC 95%, percentis a partir das amostras) |
| [`scripts/plot_figures.py`](scripts/plot_figures.py) | CSVs → figuras |
| [`scripts/corrigir_csv_execucao_2026-11-03.py`](scripts/corrigir_csv_execucao_2026-11-03.py) | Aplica as correções de análise aos CSVs de 03/11 sem reexecutar |
| [`scripts/requirements.txt`](scripts/requirements.txt) | Dependência Python das figuras (`matplotlib`) |
| `scripts/abrir_*.bat` | Atalhos para abrir Qtenv / IDE via WSLg (inalterados) |

---

## 3. Síntese dos Resultados (execução de 03/11/2026, valores corrigidos)

* **5G privado:** 100% de PDR em todos os cenários; latência média de 8,53–9,00 ms, mas máximo de até 82,7 ms com N = 100 a 10 Hz (P99 pendente de reexecução); 2,21% dos 50 RBs de dados no pior caso; potência de 26,3–37,7 mW **pelo modelo analítico** (dominada por `P_idle = 25 mW`).
* **LoRaWAN:** entrega de 96,2–99,3% no perfil de 300 s com 0,24–0,44 mW (≈ 2,3–4,1 anos com pilha AA); 92,0–97,4% no perfil de 60 s, com colisões dominando só a partir de N = 50; latência **analítica** de ~107 ms (SF7) a ~2,15 s (SF12); 73,8–161,7 mJ por pacote entregue. Os números foram obtidos com `d0 = 150 m` (canal otimista).

### Limitações que motivam a Simulação 2

1. **Payload fixo (32 B):** não avalia o efeito do tamanho do payload e da agregação local descrito por Ballerini et al. (2020).
2. **Um único perfil de canal:** não contrasta ambiente industrial leve com ambiente metálico severo (NLOS).
3. **Gateway único no LoRaWAN:** deixa aberta a questão de quanto a diversidade espacial com vários gateways (Slabicki et al., 2018) recupera a confiabilidade.

> A Simulação 2 herdou da Simulação 1 o `d0 = 150 m` e o mesmo método de cálculo de percentis; as correções do §4 também se aplicam a ela.

---

## 4. Registro de Revisão (25/11/2026)

### 4.1. Correções na análise e nos resultados (aplicadas sobre a execução de 03/11)

| # | Problema | Correção |
| :---: | :--- | :--- |
| 1 | P95/P99 do 5G calculados pela borda inferior da faixa do histograma, ignorando o *underflow*: valores abaixo do mínimo medido (ex.: P99 = 8,1 ms com mínimo 8,254 ms). | Valores removidos dos CSVs, tabelas e figuras. Novo cálculo a partir do vetor de amostras (ou, na falta dele, por interpolação no histograma limitada a [mín, máx]). |
| 2 | Energia do 5G apresentada como resultado de simulação. | Rotulada como modelo analítico; constantes documentadas em `parse_results.py`; análise de sensibilidade a `P_idle` no relatório. |
| 3 | Latência do LoRaWAN apresentada como medida. | Rotulada como analítica (ToA + 15 ms); colunas renomeadas para `*_analytic_*`. |
| 4 | "Latência determinística < 15 ms" e "P99 ≤ 33,2 ms". | Afirmações retiradas; o relatório reporta média e máximo (até 82,7 ms). |
| 5 | Perfil de 60 s declarado compatível com o *duty cycle* de 1%. | Corrigido: ultrapassa em N = 100 (SF11/SF12, até 3,6%); coluna `max_duty_cycle_pct` adicionada. |
| 6 | `d0 = 150 m` atribuído a Slabicki et al. | Corrigido: a referência usa 40 m; impacto (~11,9 dB) documentado. |
| 7 | Canal "padrão" apresentado como comum às duas tecnologias. | Explicitado que o 5G usa o modelo padrão do Simu5G e o LoRa o log-normal. |
| 8 | Autonomia de bateria de 2,8–4,0 anos. | 2,3–4,1 anos (31.104 J ÷ 0,4362 e ÷ 0,2383 mW). |
| 9 | Potência 5G "30× a 110×" a do LoRaWAN. | ~20× a ~158× (com a ressalva do modelo). |
| 10 | "171 s de espera em SF12". | ~212 s (2,138 s × 99). |
| 11 | "N = 10 e 25 até 240 m". | Até 176 m e 258 m. |
| 12 | Razão de latência "15× a 240×". | ~12× (SF7) a ~250× (SF12). |
| 13 | DER do NS usado como taxa de entrega. | Taxa de entrega = entregues ÷ enviados; DER do NS mantido em coluna separada. |
| 14 | Queda no perfil de 60 s atribuída só a colisões. | Perdas por sensibilidade dominam em N ≤ 25; colunas de perdas por causa adicionadas e nova fig. 2. |
| 15 | Custo por pacote do LoRa atribuído ao ToA. | Os dados indicam ≈ 70 mJ por ciclo vs. ~10–15 mJ de transmissão; atribuição corrigida. |
| 16 | "Uma célula suporta milhares de sensores". | Restrito a folga de RBs de dados na faixa testada. |
| 17 | Coluna `collisions_or_harq_retx` misturando contagem e fração. | Separada em `lora_collisions_gw` e `nr_harq_retx_per_pkt`. |
| 18 | PDR do 5G truncado em 100% (`min(100, …)`). | Valor não é mais truncado; o script emite aviso se passar de 100%. |

### 4.2. Correções de reprodutibilidade

| # | Problema | Correção |
| :---: | :--- | :--- |
| 1 | `generate_configs.py` não gerava o `.ini` arquivado (`pathLossType` sem `d0`; TP 8/11/14 dBm vs. 14 dBm usado). | O script agora gera exatamente os `.ini` de `configs/`; coordenadas verificadas idênticas às originais. |
| 2 | `sensor_positions.csv` com TP inicial 8/11 dBm, diferente do usado na simulação. | TP inicial = 14 dBm para todos (o que foi efetivamente simulado). |
| 3 | Figuras arquivadas não correspondiam ao script arquivado; acentos quebrados no script. | Análise dividida em `parse_results.py` + `plot_figures.py`; figuras regeneradas a partir dos CSVs. |
| 4 | Caminhos absolutos de outra máquina nos `.md` e nos scripts. | Links relativos; caminhos dos scripts por argumento. |
| 5 | 1 repetição e 10 s de medição no 5G. | `.ini` revisados com 5 repetições e 30 s de medição no 5G. |
| 6 | Sem amostras para percentis. | Gravação do vetor `endToEndDelay` do servidor 5G. |
| 7 | Canal LoRa com `d0 = 150 m`. | `.ini` revisado com `d0 = 40 m`, `gamma` e `sigma` explícitos em `pathLoss`. |

### 4.3. O que só a reexecução resolve

* P95/P99 do 5G e intervalos de confiança de todas as métricas.
* Resultados do LoRaWAN com o canal de referência (`d0 = 40 m`).
* Depois de reexecutar, os números das §§2–4 do relatório devem ser atualizados com os novos CSVs, e as marcas ⟳ removidas.
