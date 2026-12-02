# Metadados e Descrição da Simulação 1 — Baseline Comparativo IIoT (5G Privado vs. LoRaWAN)

| Campo | Detalhamento |
| :--- | :--- |
| **Identificador** | `Simulação 1 — Baseline IIoT (Single-Cell, Payload Fixo 32 B)` |
| **Data de Execução** | `03/11/2026` (Documentação metodológica expandida em `04/11/2026`) |
| **Ambiente de Simulação** | `OMNeT++ 6.5.0` no WSL2 (`opp_env` + `Nix`) em dois *workspaces* isolados |
| **Pilha 5G Privado** | `Simu5G 1.8.0` + `INET 4.7.0` (`SingleCell_Standalone`, 50 RBs, HARQ ativo) |
| **Pilha LoRaWAN** | `FLoRa 1.3.2` + `INET 4.6.0` (`LoRaNetworkTest`, Classe A, EU868, ADR `avg` ativo) |
| **Cenários Executados** | **16 cenários** (`2 tecnologias × 2 perfis de tráfego × 4 densidades: N = 10, 25, 50, 100`) |
| **Status** | **Concluída e Validada** |

---

## 1. Objetivo da Simulação 1

Estabelecer uma **linha de base (*baseline*) justa e reprodutível** entre uma rede **5G Privada (NR Standalone)** e uma rede **LoRaWAN (Classe A com ADR)** em uma planta industrial de **`1000 m × 1000 m` (`1 km²`)**, mantendo fixos:
1. As **coordenadas espaciais `(x_i, y_i)`** de todos os sensores (distribuídos em espiral áurea de `40 m` a `480 m` ao redor da estação base central em `(500 m, 500 m)`).
2. O **payload de aplicação em `32 Bytes`**.
3. A progressão de densidade da planta em **`N = 10, 25, 50 e 100` sensores**.

---

## 2. Inventário de Arquivos Organizados nesta Pasta

* **Relatório Técnico Completo:**
  * [`RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md) — Análise detalhada dos 16 cenários, tabelas consolidadas, discussão por dimensão crítica e referências bibliográficas.
* **Configurações do OMNeT++ e Topologia (`configs/`):**
  * [`sensor_positions.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/configs/sensor_positions.csv) — Coordenadas exatas `(x, y)`, distância radial ao centro e `SF/TP` iniciais dos 100 sensores.
  * [`iiot_5g_omnetpp.ini`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/configs/iiot_5g_omnetpp.ini) — Configuração dos 8 cenários do Simu5G (`100 ms` e `1 s` para `N = 10, 25, 50, 100`).
  * [`iiot_lorawan_omnetpp.ini`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/configs/iiot_lorawan_omnetpp.ini) — Configuração dos 8 cenários do FLoRa (`exponential(60s)` e `exponential(300s)` para `N = 10, 25, 50, 100`).
* **Resultados Tabulares Consolidados (`resultados/`):**
  * [`iiot_5g_metrics.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/resultados/iiot_5g_metrics.csv) — Métricas extraídas dos arquivos `.sca` do 5G NR (PDR, latência média/P99/máx, atraso RAN MAC, tentativas HARQ, SINR, PRBs, potência e energia/pacote).
  * [`iiot_lorawan_metrics.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/resultados/iiot_lorawan_metrics.csv) — Métricas extraídas dos arquivos `.sca` do LoRaWAN (DER/PDR, colisões no gateway, ToA, latência E2E, energia total, potência média, energia/pacote e distribuição final de `SF` e `TP`).
  * [`iiot_comparison_summary.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/resultados/iiot_comparison_summary.csv) — Tabela unificada comparando todos os 16 cenários lado a lado.
* **Gráficos em Alta Resolução 300 DPI (`figuras/`):**
  * [`fig1_topologia_planta_iiot.png`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig1_topologia_planta_iiot.png) — Mapa espacial dos 100 sensores e zonas de *Spreading Factor* inicial.
  * [`fig2_pdr_e_colisoes.png`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig2_pdr_e_colisoes.png) — Taxa de entrega (PDR/DER) vs. colisões no gateway e retransmissões HARQ.
  * [`fig3_latencia_fim_a_fim.png`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig3_latencia_fim_a_fim.png) — Latência fim-a-fim média e P99 (escala logarítmica e decomposição RAN).
  * [`fig4_consumo_energetico.png`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig4_consumo_energetico.png) — Potência média contínua (`mW`) vs. Energia por pacote entregue (`mJ/pkt`).
  * [`fig5_distribuicao_sf_e_radio_5g.png`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig5_distribuicao_sf_e_radio_5g.png) — Distribuição de SFs pós-ADR no LoRaWAN e ocupação de RBs/SINR no 5G NR.
* **Scripts Geradores e Atalhos Gráficos (`scripts/`):**
  * [`generate_configs.py`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/scripts/generate_configs.py) — Gerador reprodutível da topologia e dos arquivos `.ini`.
  * [`analyze_and_plot.py`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/scripts/analyze_and_plot.py) — Parser dos arquivos `.sca` do OMNeT++ e gerador dos CSVs e gráficos.
  * [`abrir_qtenv_5g.bat`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/scripts/abrir_qtenv_5g.bat), [`abrir_qtenv_lorawan.bat`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/scripts/abrir_qtenv_lorawan.bat), [`abrir_ide_5g.bat`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/scripts/abrir_ide_5g.bat) e [`abrir_ide_lorawan.bat`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/scripts/abrir_ide_lorawan.bat) — Atalhos para abrir a interface gráfica `Qtenv` e a IDE Eclipse diretamente via WSLg.

---

## 3. Síntese dos Resultados e Limitações que Motivam a Simulação 2

### Principais Achados da Simulação 1:
* **5G Privado:** `100,00%` de PDR em todas as densidades (`N = 10..100`), latência média de `8,55 a 8,99 ms` (`P99 <= 33,2 ms`), ocupando apenas `2,21%` dos `50 RBs` no pior caso, com potência contínua de `26,25 a 37,71 mW` e custo por pacote de `3,76 mJ/pkt` a `10 Hz`.
* **LoRaWAN:** `99,12% a 96,23%` de DER no ciclo de `300 s` com potência ultrabaixa de `0,24 a 0,44 mW` (`3–4 anos` de bateria AA), mas degradação para `91,94%` de DER (219 colisões) no ciclo de `60 s` com `100 nós`, latência de até `2,15 s` em `SF12` e custo por pacote de `73,76 a 161,72 mJ/pkt`.

### Limitações Identificadas para Evolução na Simulação 2:
1. **Payload Fixo (`32 B`):** Não permitiu avaliar o fenômeno demonstrado por **Ballerini et al. (2020)** sobre o **impacto da variação do tamanho do payload (`16 B` a `128 B+`) e técnicas de agregação/buffering local**, onde redes 3GPP amortizam seu *overhead* energético por byte útil (`mJ/Byte`), enquanto o LoRaWAN sofre saltos no *Time-on-Air* e aumento de colisões.
2. **Único Perfil de Canal Industrial ($\sigma = 3,57\text{ dB}$):** Não contrastou um ambiente industrial leve (*Line-of-Sight* / galpão aberto) com um **ambiente industrial severo (*Heavy Metallic NLOS / Deep Indoor*)** com forte sombreamento e obstrução metálica.
3. **Gateway Único no LoRaWAN:** Mostrou o gargalo de 219 colisões com 100 nós, abrindo a questão prática de quanto a **diversidade espacial com múltiplos gateways** (proposta por **Slabicki et al., 2018**) recupera a confiabilidade sem sacrificar a bateria.
