# Projeto de Simulação IIoT: 5G Privado (`Simu5G`) vs. LoRaWAN (`FLoRa`)

Este diretório centraliza toda a evolução experimental e metodológica do estudo comparativo entre **5G NR Standalone** e **LoRaWAN Classe A (com ADR)** aplicados a uma planta industrial de **`1000 m × 1000 m` (`1 km²`)**, utilizando o **OMNeT++ 6.5.0** no WSL2.

---

## Estrutura de Simulações e Evolução Metodológica

| Etapa / Pasta | Data | Escopo e Metodologia | Documentos Principais | Status |
| :--- | :---: | :--- | :--- | :---: |
| **[`simulacao_1_2026-11-03_baseline_iiot`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot)** | `03/11/2026` | **Baseline IIoT (16 cenários):**<br>• Coordenadas idênticas $(x_i, y_i)$ para `N = 10, 25, 50, 100` sensores<br>• Payload fixo de `32 Bytes`<br>• Canal padrão ($\gamma = 2,08, \sigma = 3,57\text{ dB}$)<br>• 1 Estação Base central `(500 m, 500 m)` | • [`DESCRICAO_E_METADADOS_SIMULACAO_1.md`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/DESCRICAO_E_METADADOS_SIMULACAO_1.md)<br>• [`RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md) | **Concluída** |
| **[`simulacao_2_2026-11-04_evolucao_ballerini2020`](file:///C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020)** | `04/11/2026` | **Evolução Metodológica (32 cenários — Ballerini et al., 2020 & Slabicki et al., 2018):**<br>• **Eixo A:** Variação de Payload (`16 B, 32 B, 64 B, 128 B`) + *Edge Buffering/Caching* (`mJ/Byte`)<br>• **Eixo B:** Severidade de Canal Industrial (*Galpão Padrão* vs. *Planta Metálica NLOS* $\sigma = 6,0\text{ dB}$ / Rayleigh)<br>• **Eixo C:** Mitigação com `2 Gateways` LoRaWAN e novas métricas (`mJ/Byte`, *Goodput*, Índice de Determinismo) | • [`PLANO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md`](file:///C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/PLANO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md)<br>• [`RELATORIO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md`](file:///C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/RELATORIO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md) | **Concluída** |

---

## Árvore Completa de Arquivos do Projeto

```text
C:\Users\andre\iiot-sim-results\
├── README_PROJETO_IIOT.md
├── simulacao_1_2026-11-03_baseline_iiot\
│   ├── DESCRICAO_E_METADADOS_SIMULACAO_1.md
│   ├── RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md
│   ├── configs\
│   │   ├── iiot_5g_omnetpp.ini
│   │   ├── iiot_lorawan_omnetpp.ini
│   │   └── sensor_positions.csv
│   ├── resultados\
│   │   ├── iiot_5g_metrics.csv
│   │   ├── iiot_lorawan_metrics.csv
│   │   └── iiot_comparison_summary.csv
│   ├── figuras\
│   │   ├── fig1_topologia_planta_iiot.png
│   │   ├── fig2_pdr_e_colisoes.png
│   │   ├── fig3_latencia_fim_a_fim.png
│   │   ├── fig4_consumo_energetico.png
│   │   └── fig5_distribuicao_sf_e_radio_5g.png
│   └── scripts\
│       ├── generate_configs.py
│       ├── analyze_and_plot.py
│       ├── abrir_ide_5g.bat
│       ├── abrir_ide_lorawan.bat
│       ├── abrir_qtenv_5g.bat
│       └── abrir_qtenv_lorawan.bat
└── simulacao_2_2026-11-04_evolucao_ballerini2020\
    ├── PLANO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md
    ├── RELATORIO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md
    ├── configs\
    │   ├── iiot_sim2_5g_omnetpp.ini
    │   ├── iiot_sim2_lorawan_omnetpp.ini
    │   └── sensor_positions.csv
    ├── resultados\
    │   ├── sim2_5g_metrics.csv
    │   └── sim2_lorawan_metrics.csv
    ├── figuras\
    │   ├── fig1_ballerini_payload_e_energia_por_byte.png
    │   ├── fig2_buffering_e_colisoes_toa.png
    │   ├── fig3_impacto_canal_metalico_nlos.png
    │   └── fig4_mitigacao_2gateways_e_fronteira.png
    └── scripts\
        ├── patch_flora_payload.py
        ├── generate_configs_sim2.py
        ├── analyze_and_plot_sim2.py
        ├── run_sim2.sh
        ├── abrir_qtenv_5g_sim2.bat
        └── abrir_qtenv_lorawan_sim2.bat
```
