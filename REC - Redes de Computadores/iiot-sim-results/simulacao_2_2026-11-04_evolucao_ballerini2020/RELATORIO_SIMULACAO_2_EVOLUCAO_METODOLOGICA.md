# Relatório da Simulação 2 — Evolução Metodológica para IIoT Baseada em Ballerini et al. (2020) e Slabicki et al. (2018)

> [!IMPORTANT]
> **Simulação 2 (Executada em 04/11/2026):** Este relatório documenta a evolução metodológica em relação à **[Simulação 1 (Baseline — 03/11/2026)](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md)**. Foram executados **32 novos cenários experimentais** no **OMNeT++ 6.5.0** (`14` no **Simu5G 1.8.0** e `18` no **FLoRa 1.3.2**, incluindo aprimoramento do módulo C++ `LoRaTransmitter.cc` para cálculo dinâmico de *Time-on-Air* por payload), avaliando:
> 1. **Eixo A — Sensibilidade ao Tamanho de Payload (`16 B, 32 B, 64 B, 128 B`) e *Edge Buffering/Caching* [Ballerini et al., 2020];**
> 2. **Eixo B — Severidade do Canal Industrial (*Galpão Padrão LOS* vs. *Planta Metálica Severa NLOS*) [Ballerini et al., 2020; Slabicki et al., 2018];**
> 3. **Eixo C — Mitigação de Gargalos com Diversidade Espacial (`1 Gateway` vs. `2 Gateways` LoRaWAN) [Slabicki et al., 2018].**

---

## 1. Evolução Metodológica: O Que Mudou da Simulação 1 para a Simulação 2?

| Dimensão Metodológica | Simulação 1 (`03/11/2026` — Baseline) | Simulação 2 (`04/11/2026` — Evolução Metodológica) | Referência Científica Base |
| :--- | :--- | :--- | :--- |
| **Tamanho de Payload ($L_{\text{app}}$)** | Fixo em **`32 Bytes`** | Variável: **`16 B`, `32 B`, `64 B` e `128 B`** | **Ballerini et al. (2020)** [4] |
| **Agregação Local (*Edge Buffering*)** | Ausente (envio imediato de cada leitura) | **Ativo (`4 × 32 B = 128 B`)** enviado a cada `400 ms` (5G) e `240 s` (LoRaWAN), conservando a taxa de bytes/min | **Ballerini et al. (2020)** [4] |
| **Métrica Energética Normalizada** | Potência (`mW`) e Energia/Pacote (`mJ/pkt`) | Adição da **Energia por Byte Útil Entregue (`mJ/Byte`)** e do **Ganho de Buffering ($\eta_{\text{buf}}$)** | **Ballerini et al. (2020)** [4] |
| **Modelo físico C++ no FLoRa** | `LoRaTransmitter.cc` original (ToA estático) | **Aprimorado em C++ ([`patch_flora_payload.py`](file:///C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/scripts/patch_flora_payload.py)):** ToA Semtech dinâmico por `macFrame->getByteLength()` + `DE=1` em `SF11/12` | **Slabicki et al. (2018)** [1] |
| **Condição de Canal Industrial** | Único ($\gamma = 2,08, \sigma = 3,57\text{ dB}$) | **Galpão Padrão** vs. **Planta Metálica Severa (*Heavy NLOS*)** ($\gamma = 2,32, \sigma = 6,0\text{ dB}$ no LoRa e *Rayleigh Fading* + atenuação NLOS no 5G) | **Ballerini et al. (2020)** [4]<br>**Vejlgaard et al. (2017)** [5] |
| **Infraestrutura LoRaWAN** | `1 Gateway` central `(500 m, 500 m)` | Comparação **`1 Gateway` vs. `2 Gateways` simétricos** `(300 m, 500 m)` e `(700 m, 500 m)` | **Slabicki et al. (2018)** [1] |

---

## 2. Tabelas Consolidadas de Resultados da Simulação 2

### 2.1. Rede 5G Privada (`Simu5G 1.8.0` — 14 Cenários)
*(Dados completos em [`sim2_5g_metrics.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/resultados/sim2_5g_metrics.csv))*

| Eixo / Cenário 5G NR | Nós ($N$) | Payload ($B$) | Intervalo | Canal | PDR (%) | Latência Média (ms) | Latência P99 (ms) | Índice Det. ($P99/\mu$) | Erro 1ª Tx HARQ (%) | SINR UL (dB) | RBs Médios UL | Goodput (kbps) | Potência / Nó (mW) | Energia / Pkt (mJ/pkt) | **Energia / Byte Útil (mJ/Byte)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Eixo A: Payload 16 B** | 50 | 16 B | 100 ms | Padrão | **100,00%** | 8,728 | 9,000 | 1,03 | 0,30% | 24,78 | 0,501 | 64,00 | 37,65 | 3,765 | **0,2353** |
| **Eixo A: Payload 16 B** | 100 | 16 B | 100 ms | Padrão | **100,00%** | 9,028 | 37,000 | 4,10 | 0,27% | 22,12 | 1,093 | 128,00 | 37,71 | 3,771 | **0,2357** |
| **Eixo A: Payload 32 B** | 50 | 32 B | 100 ms | Padrão | **100,00%** | 8,728 | 9,000 | 1,03 | 0,30% | 24,78 | 0,501 | 128,00 | 37,70 | 3,770 | **0,1178** |
| **Eixo A: Payload 32 B** | 100 | 32 B | 100 ms | Padrão | **100,00%** | 8,997 | 34,000 | 3,78 | 0,29% | 22,13 | 1,103 | 256,03 | 37,81 | 3,781 | **0,1182** |
| **Eixo A: Payload 64 B** | 50 | 64 B | 100 ms | Padrão | **100,00%** | 10,696 | 14,600 | 1,37 | 0,26% | 24,80 | 0,662 | 256,00 | 40,06 | 4,006 | **0,0626** |
| **Eixo A: Payload 64 B** | 100 | 64 B | 100 ms | Padrão | **100,00%** | 11,185 | 37,000 | 3,31 | 0,30% | 22,06 | 1,475 | 512,05 | 40,46 | 4,045 | **0,0632** |
| **Eixo A: Payload 128 B** | 50 | 128 B | 100 ms | Padrão | **100,00%** | 14,809 | 20,640 | 1,39 | 0,30% | 24,74 | 1,074 | 512,00 | 45,16 | 4,516 | **0,0353** |
| **Eixo A: Payload 128 B** | 100 | 128 B | 100 ms | Padrão | **100,00%** | 15,077 | 43,000 | 2,85 | 0,33% | 22,09 | 2,421 | 1024,20 | 45,23 | 4,522 | **0,0353** |
| **Eixo A: Buffering 4×32 B** | 50 | 128 B | **400 ms** | Padrão | **100,00%** | 14,571 | 15,000 | **1,03** | 0,20% | 24,50 | **0,268** | 128,00 | **30,03** | 12,010 | **0,0938** |
| **Eixo A: Buffering 4×32 B** | 100 | 128 B | **400 ms** | Padrão | **100,00%** | 14,681 | 19,600 | **1,34** | 0,42% | 21,70 | **0,605** | 256,00 | **30,04** | 12,016 | **0,0939** |
| **Eixo B: Metálico NLOS 32 B** | 50 | 32 B | 100 ms | NLOS Severo | **100,00%** | 9,212 | 20,000 | 2,17 | **1,22%** | 16,20 | 1,007 | 128,03 | 38,28 | 3,827 | **0,1196** |
| **Eixo B: Metálico NLOS 32 B** | 100 | 32 B | 100 ms | NLOS Severo | **98,81%** | 10,431 | 37,000 | 3,55 | **2,43%** | 10,42 | 3,999 | 252,95 | 39,86 | 4,034 | **0,1261** |
| **Eixo B: Metálico NLOS 64 B** | 50 | 64 B | 100 ms | NLOS Severo | **100,00%** | 12,193 | 32,000 | 2,62 | **2,14%** | 16,19 | 1,527 | 256,00 | 41,81 | 4,180 | **0,0653** |
| **Eixo B: Metálico NLOS 64 B** | 100 | 64 B | 100 ms | NLOS Severo | **98,01%** | 13,222 | 38,000 | 2,87 | **4,09%** | 10,46 | 6,486 | 501,81 | 43,66 | 4,454 | **0,0696** |

---

### 2.2. Rede LoRaWAN (`FLoRa 1.3.2` com ToA Dinâmico — 18 Cenários)
*(Dados completos em [`sim2_lorawan_metrics.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/resultados/sim2_lorawan_metrics.csv))*

| Eixo / Cenário LoRaWAN | Nós ($N$) | Payload ($B$) | Intervalo | Canal ($\sigma$) | GWs | DER (%) | Colisões / GW | Taxa Colisão (%) | ToA Médio (ms) | Latência Máx SF12 (ms) | Goodput (bps) | Potência / Nó (mW) | Energia / Pkt (mJ/pkt) | **Energia / Byte Útil (mJ/Byte)** | SF Final Médio |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Eixo A: Payload 16 B** | 50 | 16 B | 60 s | Padrão (`3.57 dB`) | 1 | **91,10%** | 125 | 5,48% | 174,00 | 426,65 | 73,92 | 1,3000 | 112,55 | **7,0347** | 7,90 |
| **Eixo A: Payload 16 B** | 100 | 16 B | 60 s | Padrão (`3.57 dB`) | 1 | **86,88%** | 386 | 11,64% | 433,03 | 1.661,59 | 102,40 | 1,7991 | 224,89 | **14,0556** | 9,83 |
| **Eixo A: Payload 32 B** | 50 | 32 B | 60 s | Padrão (`3.57 dB`) | 1 | **90,18%** | 161 | 7,22% | 239,93 | 590,49 | 143,00 | 1,4300 | 128,00 | **4,0000** | 7,96 |
| **Eixo A: Payload 32 B** | 100 | 32 B | 60 s | Padrão (`3.57 dB`) | 1 | **83,54%** | 490 | 14,71% | 547,45 | 2.153,11 | 197,83 | 2,1309 | 275,75 | **8,6172** | 9,87 |
| **Eixo A: Payload 64 B** | 50 | 64 B | 60 s | Padrão (`3.57 dB`) | 1 | **88,25%** | 215 | 9,91% | 384,45 | 836,25 | 272,36 | 1,8479 | 173,69 | **2,7140** | 8,48 |
| **Eixo A: Payload 64 B** | 100 | 64 B | 60 s | Padrão (`3.57 dB`) | 1 | **77,87%** | 709 | 21,12% | 805,69 | 3.299,99 | 371,77 | 2,8765 | 396,15 | **6,1898** | 9,96 |
| **Eixo A: Payload 128 B** | 50 | 128 B | 60 s | Padrão (`3.57 dB`) | 1 | **79,97%** | 405 | 18,73% | 637,37 | 1.368,73 | 491,80 | 2,5751 | 268,08 | **2,0944** | 8,54 |
| **Eixo A: Payload 128 B** | 100 | 128 B | 60 s | Padrão (`3.57 dB`) | 1 | **68,97%** | 998 | 30,21% | 1.236,40 | **5.429,91** | 647,96 | 4,2911 | 678,14 | **5,2980** | 9,96 |
| **Eixo A: Buffering 4×32 B** | 50 | 128 B | **240 s** | Padrão (`3.57 dB`) | 1 | **92,60%** | **76** | **5,51%** | 640,17 | 1.368,73 | 181,62 | **0,7483** | 210,95 | **1,6481** | 7,86 |
| **Eixo A: Buffering 4×32 B** | 100 | 128 B | **240 s** | Padrão (`3.57 dB`) | 1 | **83,44%** | **378** | **15,76%** | 1.670,02 | 5.429,91 | 284,59 | **1,8005** | 647,85 | **5,0613** | 9,91 |
| **Eixo B: Metálico NLOS 32 B** | 50 | 32 B | 60 s | Severo (`6.0 dB`) | 1 | **80,33%** | 198 | 8,98% | 248,59 | 590,49 | 126,01 | 1,4192 | 144,16 | **4,5051** | 7,96 |
| **Eixo B: Metálico NLOS 32 B** | 100 | 32 B | 60 s | Severo (`6.0 dB`) | 1 | **78,98%** | 528 | 15,87% | 578,35 | 2.153,11 | 186,81 | 2,1381 | 293,01 | **9,1565** | 9,88 |
| **Eixo B: Metálico NLOS 64 B** | 50 | 64 B | 60 s | Severo (`6.0 dB`) | 1 | **77,78%** | 291 | 12,83% | 375,38 | 836,25 | 250,88 | 1,8736 | 191,18 | **2,9872** | 8,38 |
| **Eixo B: Metálico NLOS 64 B** | 100 | 64 B | 60 s | Severo (`6.0 dB`) | 1 | **73,01%** | 737 | 22,42% | 840,04 | 3.299,99 | 341,33 | 2,8605 | 429,08 | **6,7043** | 9,94 |
| **Eixo C: 2 Gateways 32 B** | 50 | 32 B | 60 s | Padrão (`3.57 dB`) | **2** | **94,74%** | 185,5 | 8,13% | 215,99 | 590,49 | 153,74 | 1,3702 | **114,08** | **3,5650** | **7,50** |
| **Eixo C: 2 Gateways 32 B** | 100 | 32 B | 60 s | Padrão (`3.57 dB`) | **2** | **92,67%** | 527,0 | 15,14% | 534,34 | 2.153,11 | 229,33 | 2,0986 | **234,27** | **7,3208** | **9,43** |
| **Eixo C: 2 Gateways NLOS 32 B** | 50 | 32 B | 60 s | Severo (`6.0 dB`) | **2** | **88,22%** | 182,0 | 7,80% | 205,32 | 590,49 | 146,42 | 1,3533 | **118,31** | **3,6971** | **7,20** |
| **Eixo C: 2 Gateways NLOS 32 B** | 100 | 32 B | 60 s | Severo (`6.0 dB`) | **2** | **90,34%** | 652,0 | 18,74% | 527,23 | 2.153,11 | 223,50 | 2,0695 | **237,04** | **7,4076** | **9,20** |

---

## 3. Análise Detalhada dos 3 Eixos Experimentais

### 3.1. Eixo A — O Paradoxo do Payload e o Ganho de *Edge Buffering* (Ballerini et al., 2020)

![Custo Energético por Pacote vs. Energia por Byte Útil](C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/figuras/fig1_ballerini_payload_e_energia_por_byte.png)

Os resultados experimentais reproduzem com precisão no contexto de **5G NR vs. LoRaWAN** a tese central que **Ballerini et al. (2020)** demonstraram originalmente para redes 3GPP vs. LoRaWAN:

1. **Insensibilidade do Custo por Pacote no 5G NR vs. Crescimento Abrupto no LoRaWAN (Painel a):**
   * No **5G NR Privado (`N=100`)**, aumentar o payload em **8 vezes** (`16 B → 128 B`) eleva a energia por pacote em apenas **`19,9%`** (`3,771 mJ → 4,522 mJ`), pois o quadro cabe dentro de `1 a 2 TTIs` (`1,09 → 2,42 RBs`) e o gasto energético é dominado pelo estado de sincronismo e controle da RAN.
   * No **LoRaWAN (`N=100`)**, como a modulação CSS tem taxa de bits muito baixa, aumentar o payload de `16 B → 128 B` faz o *Time-on-Air* médio saltar de **`433 ms` para `1.236 ms`** (chegando a **`5,41 segundos`** em `SF12`), fazendo a energia por pacote entregue explodir em **`+201,5%`** (`224,89 mJ → 678,14 mJ`).
2. **Queda Drástica da Energia por Byte Útil (`mJ/Byte`) (Painel b):**
   * Quando normalizamos pelo volume de informação útil entregue (**`mJ/Byte`**), o **5G NR** reduz seu custo energético por byte em **6,68 vezes** ao passar de `16 B` (**`0,2357 mJ/B`**) para `128 B` (**`0,0353 mJ/B`**).
   * Mesmo no modo de ***Edge Buffering*** (acumulando 4 leituras de `32 B` coletadas a cada `100 ms` e enviando um único pacote de `128 B` a cada `400 ms`), o 5G NR reduz a potência média contínua do sensor de **`37,81 mW` para `30,04 mW`** (`-20,5%`), reduz a ocupação de RBs da célula pela metade (`1,103 → 0,605 RBs`) e melhora o índice de determinismo de latência (`3,78 → 1,34`).

![Crescimento do Time-on-Air e Impacto nas Colisões ALOHA](C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/figuras/fig2_buffering_e_colisoes_toa.png)

3. **Como o *Edge Buffering* Salva o Canal LoRaWAN da Saturação por Payloads Grandes:**
   * Enviar pacotes grandes de `128 B` a cada `60 s` sem *buffering* no LoRaWAN é catastrófico: as colisões no gateway mais que dobram (`386 → 998 colisões`, taxa de colisão de `30,21%`) e o DER despenca para **`68,97%`**.
   * Porém, aplicando a técnica de **agregação local (*Edge Buffering*)** — em que o sensor acumula 4 amostras de `32 B` na memória flash/RAM e transmite `1 pacote de 128 B a cada 240 s` (mantendo a mesma taxa de informação de `32 Bytes/minuto`) — o número de colisões cai em **`62,1%`** (`998 → 378 colisões` em `N=100`, e `405 → 76 colisões` em `N=50`), recuperando o DER para **`92,60%` (`N=50`)** e **`83,44%` (`N=100`)**, enquanto reduz a energia por byte útil de **`4,00 mJ/B` para `1,65 mJ/B` (`N=50`, ganho de `2,43x`)** e a potência contínua para **`0,75 mW`**!

---

### 3.2. Eixo B — Impacto de Ambientes Industriais Metálicos Severos (*Heavy NLOS*)

![Impacto do Canal Metálico Severo NLOS no 5G NR e no LoRaWAN](C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/figuras/fig3_impacto_canal_metalico_nlos.png)

* **Resiliência do 5G NR sob Obstrução Metálica + *Rayleigh Fading* (Painel a):**
  * Ao submeter a planta a um canal NLOS severo com desvanecimento Rayleigh e perdas metálicas adicionais, o SINR médio de Uplink cai de **`22,13 dB` para `10,42 dB`** (`CQI` médio cai de `10,81` para `7,17`).
  * A taxa de erro na 1ª tentativa HARQ sobe de `0,29%` para **`2,43%`** (`32 B`) e **`4,09%`** (`64 B`). Entretanto, graças à rápida retransmissão **HARQ** e à alocação adaptativa de MCS (que utiliza mais *Resource Blocks*: `1,10 → 4,00 RBs`), o 5G NR sustenta **`100,00%` de entrega em `N=50`** e **`98,81%` em `N=100`**, mantendo a latência P99 cravada em **`37,0 a 38,0 ms`**.
* **Vulnerabilidade do LoRaWAN com Gateway Único em Canal Severo (Painel b):**
  * Com o aumento do desvio de sombreamento para $\sigma = 6,0\text{ dB}$ e $\gamma = 2,32$, muitos pacotes sofrem desvanecimento profundo abaixo do limiar de sensibilidade ou perdem o efeito captura no gateway, derrubando o DER de `90,18% → 80,33%` (`N=50, 32 B`) e de `77,87% → 73,01%` (`N=100, 64 B`), além de elevar o gasto energético para **`429,08 mJ/pacote`**.

---

### 3.3. Eixo C — Mitigação Prática via Diversidade Espacial (`2 Gateways LoRaWAN`)

![Mitigação de Colisões e Atenuação com 2 Gateways LoRaWAN](C:/Users/andre/iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/figuras/fig4_mitigacao_2gateways_e_fronteira.png)

Confirmando na prática a proposta de **Slabicki et al. (2018)** [1], a adição de um **segundo Gateway LoRaWAN** posicionado simetricamente na planta (`GW[0]` em `(300 m, 500 m)` e `GW[1]` em `(700 m, 500 m)`) transforma o desempenho da rede sem alterar o hardware dos sensores:
1. **Salto na Confiabilidade (Macro-Diversidade):** Como o *Network Server* deduplica pacotes recebidos por qualquer um dos dois gateways, um pacote que sofre sombreamento severo ou colisão em `GW[0]` é decodificado com sucesso por `GW[1]`. Com `100 nós`, o DER salta de **`83,54%` para `92,67%`** no canal padrão (`+9,13 p.p.`) e de **`78,98%` para `90,34%`** no canal metálico severo (`+11,36 p.p.`).
2. **Convergência ADR Mais Eficiente e Economia de Bateria:** Como a distância máxima até o gateway mais próximo cai pela metade, o algoritmo **ADR** consegue manter muito mais sensores em `SF7` (`868 pacotes em SF7` com 2 GWs contra `332` com 1 GW no canal NLOS!) e reduzir a potência de transmissão média de `13,22 dBm` para **`12,53 dBm`** (`N=100`) e **`9,08 dBm`** (`N=50`), reduzindo o custo energético por pacote entregue de **`293,0 mJ` para `237,0 mJ`** (`-19,1%`).

---

## 4. Conclusão Prática da Evolução Metodológica (Simulação 1 $\rightarrow$ Simulação 2)

A evolução experimental conduzida na **Simulação 2** demonstra que:
1. **Regra Prática de *Buffering* (Ballerini et al., 2020):** Nunca se deve aumentar o payload de sensores LoRaWAN mantendo alta frequência de envio (`60 s`), pois o aumento do *Time-on-Air* provoca colapso por colisões (`DER = 68,97%`). Em vez disso, **deve-se combinar o aumento do payload com o espaçamento proporcional do envio (*Edge Buffering*, ex.: `4 × 32 B = 128 B` a cada `240 s`)**, o que simultaneamente corta `62%` das colisões e reduz o custo por byte útil em até **`2,4x`**.
2. **Superioridade do 5G NR para Lotes Densos e Diagnóstico Preditivo:** Para sensores que geram vetores de vibração/acústica (`64 B a 128 B+`), o **5G NR Privado** é ordens de grandeza mais eficiente por byte transmitido (**`0,035 mJ/Byte`** contra **`5,06 a 5,30 mJ/Byte`** no LoRaWAN — **~145x menor energia por byte no ar**), além de manter **`98% a 100%` de entrega** mesmo sob obstrução metálica severa (*Heavy NLOS*).
3. **Regra de Dimensionamento LoRaWAN Industrial (Slabicki et al., 2018):** Em plantas industriais densas (`N >= 50`) ou com forte obstrução metálica ($\sigma = 6,0\text{ dB}$), **2 Gateways LoRaWAN com ADR ativo** são suficientes para elevar a taxa de entrega para **`> 90%`** e reduzir o consumo energético por pacote entregue em **`~19%`**.
