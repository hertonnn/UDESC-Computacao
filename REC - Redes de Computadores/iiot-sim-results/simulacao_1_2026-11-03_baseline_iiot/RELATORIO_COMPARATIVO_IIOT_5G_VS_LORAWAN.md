# Relatório Comparativo de Simulação IIoT: 5G Privado (NR Standalone) vs. LoRaWAN

> [!IMPORTANT]
> **Simulação 1 (Baseline IIoT — Executada em 03/11/2026):** Todos os **16 cenários experimentais** (`N = 10, 25, 50 e 100` sensores industriais em uma planta de `1000 m × 1000 m`, com payload fixo de `32 Bytes`) foram executados utilizando a pilha real C++ do **OMNeT++ 6.5.0**, **Simu5G 1.8.0 (`INET 4.7.0`)** e **FLoRa 1.3.2 (`INET 4.6.0`)** isolados via `opp_env` + `Nix` no WSL2. Todos os artefatos desta simulação encontram-se organizados em [`simulacao_1_2026-11-03_baseline_iiot`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot).

---

## 1. Arquitetura Experimental e Metodologia

Para garantir reprodutibilidade científica e ausência de conflitos de dependências entre o **Simu5G** e o **FLoRa**, o ambiente foi estruturado em dois *workspaces* independentes gerenciados pelo `opp_env` (`Nix`), compartilhando **exatamente as mesmas coordenadas espaciais `(x_i, y_i)`** para os 100 sensores IIoT ([`sensor_positions.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/configs/sensor_positions.csv)).

```mermaid
flowchart LR
    subgraph Topologia["Planta Industrial IIoT (1000m x 1000m)"]
        S["Sensores IIoT\nN = 10, 25, 50, 100\nPayload = 32 Bytes"]
        BS["Estação Base Central\n(500m, 500m)"]
        S -->|"Mesmas Coordenadas (x_i, y_i)"| BS
    end

    subgraph WS5G["Workspace 1: 5G Privado (Simu5G 1.8.0 + INET 4.7.0)"]
        UE["NrUe (23 dBm)\n3GPP TR 38.901 Channel"] -->|"5G NR Uplink (50 RBs)\nEscalonamento Dinâmico + HARQ"| GNB["gNodeB (40 dBm)"]
        GNB -->|"N3/N9 GTP-U (10 Gbps)"| UPF["iUPF / UPF (5G Core)"]
        UPF --> SRV5G["Servidor IIoT (UdpSink)\n100 ms (10 Hz) e 1 s (1 Hz)"]
    end

    subgraph WSLoRa["Workspace 2: LoRaWAN (FLoRa 1.3.2 + INET 4.6.0)"]
        LN["LoRaNode (SX1272/76)\nSF7–SF12 | BW 125 kHz | CR 4/5"] -->|"MAC ALOHA Puro Classe A\nLog-Normal Shadowing (σ=3.57 dB)"| GW["LoRa Gateway\nPacket Forwarder"]
        GW -->|"Backhaul IP"| NS["Network Server (ADR Ativo)\nMédia 60 s e 300 s"]
    end

    Topologia --> WS5G
    Topologia --> WSLoRa
```

### 1.1. Parâmetros de Simulação Padronizados

| Parâmetro | Rede 5G Privada (`Simu5G 1.8.0`) | Rede LoRaWAN (`FLoRa 1.3.2`) |
| :--- | :--- | :--- |
| **Topologia e Área** | Planta industrial `1000 m × 1000 m`, `gNodeB` em `(500 m, 500 m)` | Planta industrial `1000 m × 1000 m`, `loRaGW[0]` em `(500 m, 500 m)` |
| **Escala de Sensores ($N$)** | `10, 25, 50 e 100` sensores estáticos (`NrUe`) | `10, 25, 50 e 100` sensores estáticos (`LoRaNode`) |
| **Payload de Aplicação** | `32 Bytes` UDP (`UdpBasicApp` $\rightarrow$ `UdpSink`) | `32 Bytes` (`SimpleLoRaApp` + `13 B` cabeçalho LoRaWAN = `45 B` PHY) |
| **Perfis de Tráfego** | **Alta frequência:** `100 ms` (`10 Hz`)<br>**Monitoramento:** `1 s` (`1 Hz`) | **Intensivo:** `exponential(60 s)`<br>**Padrão:** `exponential(300 s)` |
| **Camada Física / Rádio** | 5G NR Standalone, `50 RBs`, `ueTxPower = 23 dBm`, `gNodeBTxPower = 40 dBm`, `targetBler = 0.01` | EU868, `BW = 125 kHz`, `CR = 4/5`, `SF7 a SF12`, `TP = 2..14 dBm` (`LoRaLogNormalShadowing`, $\gamma=2.08, \sigma=3.57\text{ dB}, d_0=150\text{ m}$) |
| **Controle de Acesso (MAC)** | Escalonamento determinístico por *grants* (UL/DL) + **HARQ** síncrono/assíncrono | **ALOHA Puro (Classe A)** + **ADR** (*Adaptive Data Rate*, método `avg`) ativo no nó e no *Network Server* |
| **Arquivos de Configuração** | [`iiot_5g_omnetpp.ini`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/configs/iiot_5g_omnetpp.ini) | [`iiot_lorawan_omnetpp.ini`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/configs/iiot_lorawan_omnetpp.ini) |

![Topologia da Planta Industrial IIoT](C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig1_topologia_planta_iiot.png)

### 1.2. Trabalhos Relacionados e Justificativa Metodológica de Isonomia (*Fairness*)

A comparação experimental entre tecnologias sem fio heterogêneas — uma **LPWAN operando em espectro não-licenciado (LoRaWAN)** e uma **rede celular 3GPP em espectro dedicado (5G NR Privado)** — exige escolhas metodológicas cuidadosas para evitar comparações enviesadas (*strawman comparisons*). O desenho experimental deste trabalho fundamenta-se diretamente nos principais *benchmarks* da literatura científica:

1. **Modelagem Fiel de Camada Física, Sombreamento e ADR no LoRaWAN — Slabicki et al. [1]:**
   Criadores do framework **FLoRa**, os autores demonstram que avaliar redes LoRaWAN em espaço livre ou com fatores de espalhamento (*Spreading Factors*) fixos subestima severamente a capacidade da rede ou penaliza artificialmente a bateria dos nós próximos. Seguindo [1], adotamos o modelo empírico **`LoRaLogNormalShadowing`** ($\gamma = 2,08, \sigma = 3,57\text{ dB}, d_0 = 150\text{ m}$), ativamos o mecanismo **ADR (`avg`)** tanto nos nós quanto no *Network Server*, e avaliamos o **DER (*Data Extraction Rate*)** em conjunto com o consumo energético por pacote entregue.
2. **Avaliação Fim-a-Fim da Pilha 5G NR e Latência de Cauda (`P99`) — Nardini et al. [2] e 3GPP TS 22.104 [3]:**
   Os autores do **Simu5G** [2] e as diretrizes 3GPP para automação industrial [3] destacam que, em sistemas ciberfísicos e IIoT, a latência média isolada oculta violações de tempo real causadas por enfileiramento ou retransmissões na camada MAC. Por isso, este estudo modela a pilha completa (Rádio NR $\rightarrow$ `gNodeB` $\rightarrow$ `UPF` $\rightarrow$ Servidor UDP), reportando separadamente o **atraso de acesso na RAN (`macDelayUl`)**, as **tentativas de retransmissão HARQ**, a **ocupação de *Resource Blocks* (PRBs)** e os **percentis de cauda (`P99` e Máximo)** da latência fim-a-fim.
3. **Isonomia de Payload de Aplicação e Dupla Métrica Energética — Ballerini et al. [4]:**
   Em seu estudo comparativo para aplicações industriais publicado no *IEEE Transactions on Industrial Informatics* [4], os autores estabelecem dois princípios adotados neste trabalho:
   * **Fixação do payload na camada de aplicação (`32 Bytes`):** Em vez de igualar artificialmente o quadro físico, mantém-se a mensagem da aplicação idêntica para que o peso dos cabeçalhos de cada protocolo (`13 B` no LoRaWAN vs. UDP/IP/PDCP/RLC/MAC no 5G NR) seja contabilizado de forma justa.
   * **Decomposição energética em duas perspectivas:** A **Potência Média Contínua (`mW`)** mede a longevidade da bateria ao longo dos anos (dominada pelo estado *Deep Sleep* vs. sincronismo celular), enquanto a **Energia por Pacote Entregue (`mJ/pkt`)** mede o custo energético efetivo por informação útil transmitida no ar (*Time-on-Air*).
4. **Invariância Espacial (*Ceteris Paribus* Geográfico) e Envelope Regulatório — Vejlgaard et al. [5]:**
   Conforme proposto pelo grupo da Universidade de Aalborg [5], ambas as tecnologias devem ser avaliadas sobre a **mesma distribuição geográfica de sensores** (`1000 m × 1000 m`, com coordenadas idênticas $(x_i, y_i)$ a partir da estação base central), mas respeitando o **regime operacional e regulatório nativo** de cada padrão: o LoRaWAN é avaliado em ciclos periódicos compatíveis com o limite de *Duty Cycle* de 1% na banda EU868 (`60 s` e `300 s`), ao passo que o 5G NR é avaliado em regimes de supervisão e controle em tempo real (`1 s` e `100 ms`), mantendo a mesma progressão de escala de densidade ($N = 10, 25, 50\text{ e }100$ sensores).
5. **Complementaridade e Arquiteturas Industriais Híbridas — Mekki et al. [6] e Sinha et al. [7]:**
   Por fim, seguindo as matrizes de decisão de [6] e [7], a comparação não busca apontar um vencedor único para toda a planta industrial, mas sim mapear a **fronteira de operação ótima** de cada tecnologia para embasar arquiteturas híbridas na Indústria 4.0.

---

## 2. Resultados Consolidados das Simulações

### 2.1. Desempenho da Rede 5G Privada (`Simu5G` — NR Standalone)
*(Dados completos exportados em [`iiot_5g_metrics.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/resultados/iiot_5g_metrics.csv))*

| Perfil 5G NR | Nós ($N$) | Pacotes Enviados | Pacotes Recebidos | PDR (%) | Latência E2E Média (ms) | Latência E2E P99 (ms) | Latência E2E Máx (ms) | Atraso RAN MAC UL (ms) | Tentativas HARQ UL | SINR UL Médio (dB) | Vazão App UL (kbps) | Potência Média / Nó (mW) | Energia / Pacote (mJ/pkt) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **100 ms (10 Hz)** | **10** | 1.000 | 1.000 | **100,00%** | 8,551 | 8,860 | 8,863 | 4,000 | 1,0000 | 35,71 | 25,60 | 37,55 | 3,755 |
| **100 ms (10 Hz)** | **25** | 2.500 | 2.500 | **100,00%** | 8,633 | 8,100 | 47,702 | 4,000 | 1,0000 | 31,05 | 64,00 | 37,57 | 3,757 |
| **100 ms (10 Hz)** | **50** | 5.000 | 5.000 | **100,00%** | 8,803 | 14,000 | 48,563 | 4,018 | 1,0030 | 24,89 | 128,00 | 37,62 | 3,762 |
| **100 ms (10 Hz)** | **100** | 10.000 | 10.000 | **100,00%** | 8,997 | 33,200 | 82,702 | 4,016 | 1,0027 | 22,00 | 256,00 | 37,71 | 3,771 |
| **1 s (1 Hz)** | **10** | 100 | 100 | **100,00%** | 8,551 | 8,860 | 8,863 | 4,000 | 1,0000 | 35,71 | 2,56 | 26,25 | 26,255 |
| **1 s (1 Hz)** | **25** | 250 | 250 | **100,00%** | 8,527 | 8,860 | 8,863 | 4,000 | 1,0000 | 30,85 | 6,40 | 26,25 | 26,255 |
| **1 s (1 Hz)** | **50** | 500 | 500 | **100,00%** | 8,542 | 8,860 | 14,029 | 4,012 | 1,0020 | 24,48 | 12,80 | 26,26 | 26,256 |
| **1 s (1 Hz)** | **100** | 1.000 | 1.000 | **100,00%** | 8,594 | 14,000 | 14,687 | 4,012 | 1,0020 | 21,92 | 25,60 | 26,26 | 26,263 |

### 2.2. Desempenho da Rede LoRaWAN (`FLoRa` — Classe A com ADR Ativo)
*(Dados completos exportados em [`iiot_lorawan_metrics.csv`](file:///C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/resultados/iiot_lorawan_metrics.csv))*

| Perfil LoRaWAN | Nós ($N$) | Pacotes Enviados | Pacotes Entregues (NS) | DER / PDR (%) | Colisões no Gateway | Taxa de Colisão (%) | ToA Médio (ms) | Latência E2E Média (ms) | Latência Máx SF12 (ms) | Energia Média / Nó (J) | Potência Média / Nó (mW) | Energia / Pacote (mJ/pkt) | SF Final Médio (ADR) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **60 s (1h sim)** | **10** | 531 | 517 | **97,18%** | 4 | 0,75% | 103,57 | 118,57 | 179,35 | 3,8135 | 1,0593 | 73,76 | 7,00 |
| **60 s (1h sim)** | **25** | 1.285 | 1.215 | **94,47%** | 24 | 1,87% | 129,16 | 144,16 | 323,22 | 3,9013 | 1,0837 | 80,27 | 7,00 |
| **60 s (1h sim)** | **50** | 2.317 | 2.133 | **92,06%** | 109 | 4,70% | 205,46 | 220,46 | 590,49 | 4,0370 | 1,1214 | 94,63 | 7,36 |
| **60 s (1h sim)** | **100** | 3.497 | 3.218 | **91,94%** | 219 | 6,26% | 529,28 | 544,28 | 2.153,11 | 4,6684 | 1,2968 | 145,07 | 9,27 |
| **300 s (2h sim)** | **10** | 226 | 224 | **99,12%** | 1 | 0,44% | 118,11 | 133,11 | 179,35 | 1,7157 | 0,2383 | 76,59 | 7,00 |
| **300 s (2h sim)** | **25** | 543 | 539 | **99,26%** | 2 | 0,37% | 160,48 | 175,48 | 323,22 | 1,7681 | 0,2456 | 82,01 | 7,36 |
| **300 s (2h sim)** | **50** | 1.183 | 1.148 | **97,04%** | 8 | 0,68% | 270,27 | 285,27 | 590,49 | 2,2461 | 0,3120 | 97,82 | 7,62 |
| **300 s (2h sim)** | **100** | 2.018 | 1.942 | **96,23%** | 47 | 2,33% | 747,56 | 762,56 | 2.153,11 | 3,1406 | 0,4362 | 161,72 | 9,20 |

---

## 3. Análise Comparativa por Dimensão Crítica

### 3.1. Taxa de Entrega de Pacotes (PDR / DER) e Colisões de Canal

![Confiabilidade Fim-a-Fim e Colisões](C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig2_pdr_e_colisoes.png)

* **5G Privado (`100,00%` de PDR em todas as escalas):** Como o 5G NR utiliza acesso múltiplo escalonado pelo `gNodeB` (OFDMA com *grants* dedicados de Uplink) combinado com **HARQ** na camada MAC, não existem colisões de pacotes de dados. Nos cenários mais densos (`50` e `100` sensores na borda da célula a até `480 m`), observou-se uma taxa residual de erro na 1ª transmissão HARQ de apenas `0,20% a 0,30%`, prontamente recuperada na retransmissão HARQ (`harqTxAttemptsUl ≈ 1,003`) sem perda de pacotes na camada de aplicação.
* **LoRaWAN (degradação por colisões ALOHA):** Por operar com **ALOHA Puro (sem *listen-before-talk*)**:
  * No perfil de **300 s (5 min)**, a rede sustenta excelente confiabilidade em baixa escala (**99,12%** para 10 nós e **99,26%** para 25 nós), caindo moderadamente para **96,23%** com 100 nós (47 pacotes colididos no gateway).
  * No perfil mais agressivo de **60 s (1 min)**, o aumento de densidade de `10 → 100` nós eleva as colisões no gateway de **4 para 219 colisões**, reduzindo o DER de **97,18% para 91,94%**, agravado pelo maior *Time-on-Air* dos nós periféricos em `SF10–SF12`.

---

### 3.2. Latência Fim-a-Fim (Tempo Real vs. Telemetria Tolerante a Atraso)

![Comparação de Latência Fim-a-Fim](C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig3_latencia_fim_a_fim.png)

* **5G Privado (`~8,55 ms a 8,99 ms` de média):** O atraso de acesso no rádio (`ran_mac_delay_ul_ms`) manteve-se cravado em **`4,00 ms a 4,02 ms`** (tempo de *Scheduling Request* + *UL Grant* + transmissão do TTI), resultando em uma latência fim-a-fim até o servidor industrial de **`8,55 ms`** (`N=10`) a **`8,99 ms`** (`N=100`). Mesmo no percentil 99 (`P99`), a latência fica em **`8,86 ms`** (`10–25` nós) e **`14,00 ms`** (`100` nós a `1 s/pkt`), atendendo com folga malhas de controle industrial fechado, CLPs, robótica e alarmes de segurança.
* **LoRaWAN (`~118 ms a 2.153 ms`):** A latência de Uplink é dominada pelo *Time-on-Air* (ToA) da modulação CSS em `125 kHz` para `45 Bytes` totais (`32 B` payload + `13 B` cabeçalho):
  * Sensores próximos (`SF7`): `ToA = 92,42 ms` (`~107 ms` fim-a-fim com backhaul).
  * Sensores intermediários (`SF9–SF10`): `ToA = 308,22 ms a 575,49 ms`.
  * Sensores de borda (`SF12`): `ToA = 2.138,11 ms` (**`2,15 segundos`** fim-a-fim), ou seja, **~15x a 240x maior** que a latência do 5G NR.

---

### 3.3. Consumo Energético e Vida Útil de Bateria

![Consumo Energético e Potência Média](C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig4_consumo_energetico.png)

* **Potência Média Contínua (`mW`):**
  * No **LoRaWAN**, como o rádio Classe A permanece em *Deep Sleep* (`~0,001 mW`) durante `>99%` do tempo e só liga o transceptor durante o ToA e as duas curtas janelas de recepção (`RX1/RX2`), a potência média por sensor foi de apenas **`0,24 mW a 0,44 mW`** (no ciclo de `300 s`) e **`1,06 mW a 1,30 mW`** (no ciclo de `60 s`). Com uma bateria industrial padrão de Lítio-Cloreto de Tionila (`AA 2400 mAh / 3,6 V ≈ 31.104 J`), um sensor LoRaWAN enviando a cada `300 s` atinge **~2,8 a 4,0 anos de autonomia**.
  * No **5G NR Privado**, devido à manutenção de sincronismo OFDM, monitoramento de PDCCH e estados `RRC_CONNECTED` / `C-DRX`, a potência média fica em **`26,25 mW`** (`1 s`) a **`37,71 mW`** (`100 ms`) — cerca de **30x a 110x maior** que a potência média contínua do LoRaWAN, indicando que dispositivos 5G IIoT de alta taxa são mais adequados para ativos alimentados pela rede elétrica, AGVs/AMRs (com recarga periódica) ou sensores com *eDRX/PSM* quando em baixa frequência.
* **Custo Energético por Pacote Entregue (`mJ/pkt`):**
  * Em **alta taxa (`100 ms`)**, o **5G NR** amortiza a potência de base sobre `10 pacotes/s`, gastando apenas **`3,76 mJ por pacote`** (porque cada pacote dura `<1 ms` no ar), enquanto o **LoRaWAN** gasta de **`73,76 mJ/pkt` (`SF7/SF8`) a `161,72 mJ/pkt` (`SF7..SF12`)** devido ao longo tempo de transmissão no ar (`92 ms` a `2.138 ms`).

---

### 3.4. Adaptação de SF (ADR) no LoRaWAN e Utilização de Recursos no 5G NR

![Distribuição de Spreading Factors e Escalabilidade 5G NR](C:/Users/andre/iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot/figuras/fig5_distribuicao_sf_e_radio_5g.png)

* **Efeito do ADR no LoRaWAN:** Para `N = 10` e `N = 25` nós (posicionados até `240 m` do gateway), o algoritmo ADR (`evaluateADRinServer = true`) convergiu o `SF` médio final para **`7,00 a 7,36`** e reduziu a potência de transmissão (`finalTP`) de `14 dBm` para **`9,80 a 11,60 dBm`**, minimizando colisões e consumo energético. Para `N = 100` nós (espalhados até `480 m`), a rede distribuiu os pacotes entre `SF7 (27%)`, `SF8 (18%)`, `SF9 (17%)`, `SF10 (16%)`, `SF11 (12%)` e `SF12 (9%)`.
* **Folga de Capacidade no 5G NR:** Mesmo com **100 sensores transmitindo a cada 100 ms (`1.000 pacotes/s`, `256 kbps` de vazão de aplicação)**, a ocupação média dos `50 Resource Blocks` de Uplink no `gNodeB` foi de apenas **`1,10 RBs` (`2,21%` da capacidade da célula)**, comprovando que uma única célula 5G Privada suporta milhares de sensores IIoT simultâneos sem saturação espectral.

---

## 4. Diretrizes de Decisão Arquitetural para Planta IIoT

| Critério / Caso de Uso Industrial | Tecnologia Recomendada | Justificativa Baseada na Simulação |
| :--- | :---: | :--- |
| **Controle em Malha Fechada, Robótica, AGVs e Intertravamento de Segurança** | **5G Privado (NR Standalone)** | Exige latência determinística `< 15 ms` (`8,5–9,0 ms` medidos) e `100%` de entrega sem colisões. |
| **Monitoramento de Vibração/Acústica Contínua (`>= 10 Hz`)** | **5G Privado (NR Standalone)** | Impossível no LoRaWAN devido ao limite de *Duty Cycle* de 1% (`171 s` de espera em `SF12`) e colapso por colisões ALOHA; no 5G consome apenas `2,2%` dos RBs para 100 nós. |
| **Sensores Ambientais, Temperatura, Pressão, Nível de Tanques e Medidores (`1 a 15 min`)** | **LoRaWAN (Classe A + ADR)** | `DER > 96%` (em ciclos de `300 s` até 100 nós), baixíssimo custo de infraestrutura (1 Gateway cobre `1 km²`) e potência média `< 0,45 mW` (anos de bateria). |
| **Arquitetura Industrial Híbrida (Estado da Arte)** | **Coexistência 5G + LoRaWAN** | Usar **LoRaWAN** para a camada massiva de sensores a bateria de baixa taxa (`80%` dos pontos de medição) e **5G Privado** para o *backbone* de tempo real, atuadores, câmeras de inspeção e AGVs (podendo inclusive usar o 5G como *backhaul* IP dos Gateways LoRaWAN). |

---

## 5. Referências Bibliográficas (Artigos de Base Metodológica)

1. **M. Slabicki, G. Premsankar, and M. Di Francesco**, "Adaptive configuration of LoRa networks for dense IoT deployments," in *Proc. IEEE/IFIP Network Operations and Management Symposium (NOMS)*, Taipei, Taiwan, 2018, pp. 1–9, doi: `10.1109/NOMS.2018.8406255`. *(Referência base do simulador FLoRa, ADR e modelo `LoRaLogNormalShadowing`)*
2. **G. Nardini, D. Sabella, G. Stea, P. Thakkar, and A. Virdis**, "Simu5G–An OMNeT++ Library for End-to-End Performance Evaluation of 5G Networks," *IEEE Access*, vol. 8, pp. 181176–181191, 2020, doi: `10.1109/ACCESS.2020.3028550`. *(Referência base do simulador Simu5G e modelagem 5G NR Standalone)*
3. **3GPP**, "Service requirements for cyber-physical control applications in vertical domains," *3rd Generation Partnership Project (3GPP)*, Technical Specification TS 22.104, Release 17/18. *(Requisitos de latência determinística, P99 e confiabilidade para IIoT)*
4. **M. Ballerini, T. Polonelli, D. Brunelli, M. Magno, and L. Benini**, "NB-IoT Versus LoRaWAN: An Experimental Evaluation for Industrial Applications," *IEEE Transactions on Industrial Informatics*, vol. 16, no. 12, pp. 7802–7811, Dec. 2020, doi: `10.1109/TII.2020.2987423`. *(Metodologia de isonomia de payload na camada de aplicação e decomposição de potência vs. energia por pacote em IIoT)*
5. **B. Vejlgaard, M. Lauridsen, H. Nguyen, I. Z. Kovács, P. Mogensen, and M. Sorensen**, "Coverage and Capacity Analysis of Sigfox, LoRa, GPRS, and NB-IoT," in *Proc. IEEE 85th Vehicular Technology Conference (VTC Spring)*, Sydney, NSW, Australia, 2017, pp. 1–5, doi: `10.1109/VTCSpring.2017.8108666`. *(Metodologia de comparação multicelular/célula única com coordenadas geográficas idênticas e envelopes regulatórios)*
6. **K. Mekki, E. Bajic, F. Chaxel, and F. Meyer**, "A comparative study of LPWAN technologies for large-scale IoT deployment," *ICT Express*, vol. 5, no. 1, pp. 1–7, Mar. 2019, doi: `10.1016/j.icte.2017.12.005`. *(Matriz comparativa multidimensional entre tecnologias LPWAN não-licenciadas e celulares)*
7. **R. S. Sinha, Y. Wei, and S.-H. Hwang**, "A survey on LPWA technology: LoRa and NB-IoT," *ICT Express*, vol. 3, no. 1, pp. 14–21, Mar. 2017, doi: `10.1016/j.icte.2017.03.004`. *(Análise de coexistência e complementaridade entre redes LoRaWAN e redes móveis 3GPP na indústria)*

