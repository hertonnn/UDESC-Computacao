# Plano e Especificação da Simulação 2 — Evolução Metodológica para IIoT Baseada em Ballerini et al. (2020)

| Campo | Detalhamento |
| :--- | :--- |
| **Identificador** | `Simulação 2 — Evolução Metodológica: Variação de Payload, Buffering, Severidade NLOS e Diversidade de Gateways` |
| **Data de Planejamento** | `04/11/2026` |
| **Artigo Norteador Principal** | **Ballerini et al. (2020)**, *"NB-IoT Versus LoRaWAN: An Experimental Evaluation for Industrial Applications"*, *IEEE Trans. Ind. Informat.*, vol. 16, no. 12, pp. 7802–7811. |
| **Artigos Complementares** | **Slabicki et al. (2018)** [FLoRa/ADR/Multi-GW], **Vejlgaard et al. (2017)** [Cobertura/Capacidade], **Nardini et al. (2020)** [Simu5G/RAN QoS] |
| **Predecessora (Baseline)** | [`simulacao_1_2026-11-03_baseline_iiot`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/DESCRICAO_E_METADADOS_SIMULACAO_1.md) |
| **Status** | **Planejada / Pronta para Implementação e Execução no OMNeT++** |

---

## 1. Motivação: A Evolução Metodológica da Simulação 1 para a Simulação 2

Na **[Simulação 1 (`03/11/2026`)](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md)**, construímos o *baseline* comparativo entre **5G Privado (`Simu5G`)** e **LoRaWAN (`FLoRa`)** em uma planta industrial de `1000 m × 1000 m` com coordenadas espaciais idênticas $(x_i, y_i)$ e um **payload fixo de `32 Bytes`**.

Embora a Simulação 1 tenha comprovado a superioridade do 5G em latência (`~8,6 ms` vs. `118–2.153 ms`) e confiabilidade (`100%` vs. `91,94%` sob estresse), e a vantagem do LoRaWAN em potência média contínua (`0,24 mW` vs. `26,25 mW`), a revisão aprofundada de **Ballerini et al. (2020)** [4] e **Slabicki et al. (2018)** [1] revelou **três fenômenos críticos da Indústria 4.0** que um cenário de payload único e canal único não consegue capturar:

```mermaid
flowchart TD
    S1["Simulação 1 (Baseline - 03/11/2026)\n• Payload fixo: 32 Bytes\n• Canal único (σ = 3.57 dB)\n• 1 Gateway LoRaWAN / 1 gNodeB\n• Métricas por pacote (mJ/pkt)"]
    
    B2020["Literatura Base: Ballerini et al. (2020) & Slabicki et al. (2018)\n1. Sensibilidade assimétrica ao tamanho do Payload e Buffering\n2. Degradação em ambientes industriais metálicos severos (Deep NLOS)\n3. Mitigação de colisões via diversidade espacial e métricas por Byte útil"]
    
    S2["Simulação 2 (Evolução Metodológica - 04/11/2026)\n• Eixo A: Variação de Payload (16 B, 32 B, 64 B, 128 B) & Caching/Buffering\n• Eixo B: Severidade do Canal Industrial (Galpão Aberto vs. Planta Metálica Densa NLOS)\n• Eixo C: Mitigação e Arquitetura Prática (Multi-Gateway LoRaWAN + Coexistência 5G)\n• Novas Métricas: Energia por Byte Útil (mJ/Byte), Goodput, Jitter e IC 95%"]

    S1 --> B2020 --> S2
```

### O Que Ballerini et al. (2020) Demonstram e que Vamos Testar na Prática:
1. **O Paradoxo do Payload e do *Buffering* Local (`mJ/Byte` vs. `mJ/pkt`):**
   Segundo Ballerini et al. (2020), em tecnologias celulares 3GPP, o consumo energético de uma transmissão é **quase independente do tamanho do payload**, pois o custo energético é dominado pelo sincronismo OFDM, sinalização de controle e manutenção do enlace. Já no **LoRaWAN**, a modulação *Chirp Spread Spectrum* (CSS) faz com que o *Time-on-Air* (ToA) cresça de forma abrupta (em degraus de símbolos) conforme o payload aumenta de `16 B` para `64 B` ou `128 B`.
   * **Consequência prática industrial:** Quando sensores industriais utilizam **agregação local (*caching/buffering*)** — acumulando várias leituras ou enviando um vetor de espectro de vibração em um único pacote maior — a eficiência por byte útil (**`mJ/Byte`**) melhora drasticamente na rede 3GPP, enquanto no LoRaWAN o aumento do quadro infla o tempo de ar, multiplica as colisões ALOHA no gateway e esbarra nos limites máximos de payload de `SF11/SF12`.
2. **Impacto da Obstrução Industrial Severa (*Deep Indoor / Heavy Metallic NLOS*):**
   Fábricas reais possuem zonas com tubulações densas, caldeiras, fornos e estruturas metálicas que elevam o expoente de perda de percurso ($\gamma$) e o desvio padrão do sombreamento ($\sigma$). No LoRaWAN, essa atenuação extra força o algoritmo **ADR** a empurrar os sensores para `SF11` e `SF12`, elevando o consumo energético em até `10x` e saturando o canal de rádio. No **5G Privado**, a atenuação reduz o SINR de Uplink e aciona retransmissões **HARQ** e esquemas de modulação mais robustos, sem colapso por colisão.
3. **Mitigação Prática de Colisões e Rigor Estatístico:**
   Conforme **Slabicki et al. (2018)**, quando o LoRaWAN atinge seu limite de colisões em alta densidade (como as 219 colisões para $N=100$ vistas na Simulação 1), a solução arquitetural prática é a **diversidade espacial com múltiplos Gateways** ou a **migração seletiva dos nós de maior payload para a rede 5G Privada**.

---

## 2. Contexto Prático Industrial da Simulação 2 (Cenário Aplicado)

Para ancorar a Simulação 2 em um problema real de engenharia de automação, modelamos uma **Planta Industrial Petroquímica e de Manufatura Inteligente (`1000 m × 1000 m`)** dividida em **três perfis práticos de ativos industriais**:

| Zona / Caso Prático na Planta | Tipo de Dado Industrial | Comportamento de Tráfego e Payload | Desafio de Rede Associado |
| :--- | :--- | :--- | :--- |
| **Caso 1: Sensores de Processo Simples (Sem *Buffering*)** | Temperatura de mancais, pressão de linha e nível de tanques (`ID + Timestamp + 2 floats`) | **Payload Compacto (`16 Bytes`)** enviado periodicamente | Avaliar se a redução de `32 B → 16 B` diminui o *Time-on-Air* e reduz a taxa de colisões no LoRaWAN em alta densidade (`N = 100`). |
| **Caso 2: Manutenção Preditiva com Agregação (*Edge Buffering / Caching*)** | Amostras acumuladas em *buffer* local (ex.: 4 ou 8 leituras empacotadas ou assinatura espectral FFT de vibração) | **Payloads Agregados (`64 Bytes` e `128 Bytes`)** enviados em janelas espaçadas | Testar a tese de **Ballerini et al. (2020)**: medir o ganho de eficiência em **`mJ/Byte útil`** no 5G NR vs. a penalidade de *airtime* e colisões no LoRaWAN. |
| **Caso 3: Subestação / Galpão Metálico Pesado (*Heavy NLOS*)** | Sensores instalados no interior de estruturas metálicas densas, caldeiras e subsolo técnico | **Canal Severo** ($\gamma = 2,70, \sigma = 6,0\text{ dB}$ vs. $\gamma = 2,08, \sigma = 3,57\text{ dB}$ do galpão padrão) | Avaliar a resiliência do ADR (LoRaWAN) vs. HARQ + Controle de Potência/Escalonamento (5G NR) sob sombreamento industrial severo, e o efeito de **2 Gateways LoRaWAN**. |

---

## 3. Matriz Experimental da Simulação 2

Mantendo a mesma planta de `1000 m × 1000 m` e as coordenadas base de [`sensor_positions.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/configs/sensor_positions.csv) para rastreabilidade direta com a Simulação 1, a Simulação 2 organiza-se em **3 Experimentos Estruturados**:

### Experimento A — Sensibilidade ao Tamanho do Payload e *Edge Buffering* (Ballerini et al., 2020)
* **Densidade Fixada de Alta Carga:** `N = 50` e `N = 100` sensores.
* **Variação do Payload de Aplicação ($L_{\text{app}}$):**
  * **`16 Bytes`** (telemetria mínima instantânea);
  * **`32 Bytes`** (*baseline* importado da Simulação 1);
  * **`64 Bytes`** (*buffer* de 2 leituras / pacote de diagnóstico intermediário);
  * **`128 Bytes`** (*buffer* de 4 leituras / lote de manutenção preditiva).
* **Regime de Equivalência de Taxa de Dados (*Buffering Trade-off*):**
  * Além de testar a mesma frequência de pacotes, avaliaremos o **cenário de conservação de volume de dados**: enviar `1 pacote de 32 B a cada 60 s` vs. acumular no sensor (*caching*) e enviar **`1 pacote de 128 B a cada 240 s`** (mesma taxa média de bytes/minuto na aplicação!).

### Experimento B — Severidade do Ambiente de Propagação Industrial (*Light LOS* vs. *Heavy Metallic NLOS*)
* **Comparação de 2 Ambientes Físicos para `N = 25, 50, 100` sensores (`Payload = 32 B` e `64 B`):**
  1. **Ambiente 1 — Industrial Padrão (*Baseline Simulação 1*):** $\gamma = 2,08$, sombreamento log-normal $\sigma = 3,57\text{ dB}$ (LoRaWAN) e potência/canal padrão no 5G NR.
  2. **Ambiente 2 — Industrial Metálico Severo (*Heavy NLOS / Deep Indoor*):** Aumento da atenuação e dispersão de sombreamento ($\sigma = 6,0\text{ dB}$ e perda adicional por obstrução metálica) em ambas as pilhas (`FLoRa` e `Simu5G`).

### Experimento C — Mitigação de Gargalos: Diversidade de Gateways LoRaWAN e Coexistência 5G
* **Cenário de Estresse (`N = 100` nós, tráfego intensivo `60 s` e canal severo):**
  * Comparar **1 Gateway Central `(500 m, 500 m)`** vs. **2 Gateways Simétricos `(300 m, 500 m)` e `(700 m, 500 m)`** no LoRaWAN para quantificar a redução de colisões, a queda de `SF` médio pelo ADR e a economia de bateria nos nós de borda.

---

## 4. Evolução nas Métricas de Avaliação (O Que Será Medido a Mais)

Para refletir o rigor metodológico de **Ballerini et al. (2020)**, **Slabicki et al. (2018)** e **Nardini et al. (2020)**, a Simulação 2 introduz **5 novas métricas analíticas** além daquelas já presentes na Simulação 1:

| Nova Métrica na Simulação 2 | Fórmula / Definição | Por que torna a comparação mais justa e enriquecedora? |
| :--- | :--- | :--- |
| **1. Energia por Byte Útil Entregue (`mJ/Byte`)** | $$E_{\text{byte}} = \frac{E_{\text{total consumida}}}{N_{\text{pkts entregues}} \times L_{\text{app (Bytes)}}}$$ | Métrica central de **Ballerini et al. (2020)**. Isola o efeito do *overhead* de protocolo e revela o ponto exato de cruzamento (*break-even*) em que o *buffering* torna uma tecnologia mais eficiente por bit de informação útil. |
| **2. Eficiência de Agregação (*Buffering Gain Factor*)** | $$\eta_{\text{buf}} = \frac{E_{\text{byte}}(16\text{ B ou }32\text{ B})}{E_{\text{byte}}(128\text{ B com caching})}$$ | Quantifica quanto de bateria um sensor industrial economiza ao acumular 4 leituras antes de transmitir no 5G NR vs. no LoRaWAN. |
| **3. *Goodput* Efetivo da Planta (`kbps` úteis no Servidor)** | $$\text{Goodput} = \frac{\sum \text{Bytes de Aplicação Únicos Recebidos}}{T_{\text{simulação}}}$$ | Desconta pacotes duplicados, colididos e cabeçalhos de rede, medindo a vazão líquida real de dados industriais entregue ao sistema supervisório (SCADA/MES). |
| **4. *Jitter* e Razão Cauda/Média de Latência ($L_{P99} / L_{\text{média}}$)** | $$\text{Índice de Determinismo} = \frac{\text{Latência } P99}{\text{Latência Média}}$$ | Quanto mais próximo de `1,0`, mais determinística é a rede para controle em malha fechada (requisitos **3GPP TS 22.104**). |
| **5. Intervalo de Confiança de 95% (`IC 95%` com Múltiplas Sementes)** | $$\bar{x} \pm t_{0,975} \cdot \frac{s}{\sqrt{R}}$$ | Execução com múltiplas sementes de números aleatórios (`seed-set = ${repetition}`) para barras de erro estatisticamente significativas nos gráficos. |

---

## 5. Estrutura de Diretórios Preparada para a Simulação 2

A pasta [`simulacao_2_2026-11-04_evolucao_ballerini2020`](file:///C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020) já está criada com a mesma organização modular para receber os artefatos da execução:

* `configs/` — Receberá `iiot_sim2_5g_omnetpp.ini` (com variações de `messageLength = 16B, 32B, 64B, 128B` e perfis de canal) e `iiot_sim2_lorawan_omnetpp.ini` (com variações de `dataSize`, *caching*, $\sigma = 3,57\text{ dB vs. }6,0\text{ dB}$ e `1 vs. 2 Gateways`).
* `scripts/` — Receberá `generate_configs_sim2.py` e `analyze_and_plot_sim2.py`.
* `resultados/` — Receberá os CSVs comparativos entre Simulação 1 e Simulação 2 (`sim2_payload_buffering_metrics.csv`, `sim2_nlos_channel_metrics.csv`, `sim2_multigw_metrics.csv`).
* `figuras/` — Receberá os novos gráficos em 300 DPI (`fig1_energia_por_byte_vs_payload.png`, `fig2_ganho_buffering_ballerini.png`, `fig3_impacto_nlos_severo.png`, `fig4_mitigacao_multigateway.png`).

---

## 6. Próximos Passos para Execução Prática

Quando desejar iniciar a execução da **Simulação 2**:
1. Geraremos automaticamente os arquivos `.ini` da Simulação 2 em `configs/` usando `generate_configs_sim2.py`.
2. Executaremos a bateria de simulações C++ no WSL2 (`Simu5G 1.8.0` e `FLoRa 1.3.2`).
3. Extrairemos os novos CSVs e gráficos comparando diretamente os resultados com as curvas teóricas/experimentais de **Ballerini et al. (2020)** e **Slabicki et al. (2018)**, gerando o relatório final `RELATORIO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md`.
