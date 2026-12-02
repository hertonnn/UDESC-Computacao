# Relatório Comparativo de Simulação IIoT: 5G Privado (NR Standalone) vs. LoRaWAN

> [!IMPORTANT]
> **Versão revisada (25/11/2026).** Este relatório substitui o de 03/11/2026. Os números vêm da **execução de 03/11/2026** (1 repetição por cenário), com as correções de análise descritas em [`DESCRICAO_E_METADADOS_SIMULACAO_1.md`](DESCRICAO_E_METADADOS_SIMULACAO_1.md#4-registro-de-revisão-25112026).
> Os itens marcados com **⟳** dependem de uma **nova execução** com as configurações revisadas (ver [`REEXECUCAO.md`](REEXECUCAO.md)): percentis P95/P99 do 5G, intervalos de confiança e os resultados do LoRaWAN com o canal de referência (`d0 = 40 m`).

---

## 1. Arquitetura Experimental e Metodologia

Os dois simuladores rodam em *workspaces* independentes do `opp_env` (`Nix`) no WSL2, com **OMNeT++ 6.5.0**, **Simu5G 1.8.0 (INET 4.7.0)** e **FLoRa 1.3.2 (INET 4.6.0)**. Ambos usam **as mesmas coordenadas `(x_i, y_i)`** para os 100 sensores ([`configs/sensor_positions.csv`](configs/sensor_positions.csv)): espiral áurea de 40 m a 479 m ao redor da estação base em `(500 m, 500 m)`. Para `N` sensores são usados os `N` primeiros da espiral, portanto o raio máximo cresce com `N`: **176 m (N=10), 258 m (N=25), 350 m (N=50) e 479 m (N=100)**.

```mermaid
flowchart LR
    subgraph Topologia["Planta industrial IIoT (1000 m x 1000 m)"]
        S["Sensores IIoT\nN = 10, 25, 50, 100\nPayload = 32 B"]
        BS["Estação base central\n(500 m, 500 m)"]
        S -->|"Mesmas coordenadas (x_i, y_i)"| BS
    end

    subgraph WS5G["Workspace 1: 5G privado (Simu5G 1.8.0 + INET 4.7.0)"]
        UE["NrUe (23 dBm)\nCanal padrão do Simu5G"] -->|"NR uplink (50 RBs)\nEscalonamento dinâmico + HARQ"| GNB["gNodeB (40 dBm)"]
        GNB -->|"GTP-U"| UPF["UPF"]
        UPF --> SRV5G["Servidor (UdpSink)\n100 ms e 1 s"]
    end

    subgraph WSLoRa["Workspace 2: LoRaWAN (FLoRa 1.3.2 + INET 4.6.0)"]
        LN["LoRaNode\nSF7–SF12 | BW 125 kHz | CR 4/5"] -->|"ALOHA (Classe A)\nLog-normal shadowing σ = 3,57 dB"| GW["Gateway LoRa"]
        GW -->|"Backhaul IP"| NS["Network Server (ADR avg)\nmédia 60 s e 300 s"]
    end

    Topologia --> WS5G
    Topologia --> WSLoRa
```

### 1.1. Parâmetros de Simulação

| Parâmetro | Rede 5G privada (`Simu5G 1.8.0`) | Rede LoRaWAN (`FLoRa 1.3.2`) |
| :--- | :--- | :--- |
| **Topologia** | `1000 m × 1000 m`, gNodeB em `(500 m, 500 m)` | `1000 m × 1000 m`, `loRaGW[0]` em `(500 m, 500 m)` |
| **Sensores (N)** | 10, 25, 50, 100 (`NrUe`, estáticos) | 10, 25, 50, 100 (`LoRaNode`, estáticos) |
| **Payload de aplicação** | 32 B UDP (`UdpBasicApp` → `UdpSink`) | 32 B (`SimpleLoRaApp`) + 13 B de cabeçalho LoRaWAN = 45 B |
| **Perfis de tráfego** | Periódico: `100 ms` (10 Hz) e `1 s` (1 Hz) | Exponencial: média `60 s` e média `300 s` |
| **Rádio** | NR SA, 50 RBs, `ueTxPower = 23 dBm`, `gNodeBTxPower = 40 dBm`, `targetBler = 0,01` | EU868, BW 125 kHz, CR 4/5, SF7–SF12, TP inicial 14 dBm (ADR ajusta de 2 a 14 dBm) |
| **Canal** | **Modelo padrão do Simu5G** (não é o InF / *Indoor Factory* do 3GPP TR 38.901) | `LoRaLogNormalShadowing`, `γ = 2,08`, `σ = 3,57 dB`. **Execução de 03/11: `d0 = 150 m`** (ver §5). Configuração revisada: `d0 = 40 m` ⟳ |
| **Acesso ao meio** | Escalonamento dinâmico por *grants* (SR/BSR) + HARQ | ALOHA (Classe A) + ADR (método `avg`) no nó e no *Network Server* |
| **Duração** | 12 s simulados, 2 s de *warm-up* → **10 s de medição** (revisado: 30 s ⟳) | 3600 s (perfil 60 s) e 7200 s (perfil 300 s) |
| **Repetições** | **1** (revisado: 5 ⟳) | **1** (revisado: 5 ⟳) |
| **Configurações** | [`configs/iiot_5g_omnetpp.ini`](configs/iiot_5g_omnetpp.ini) | [`configs/iiot_lorawan_omnetpp.ini`](configs/iiot_lorawan_omnetpp.ini) |

> Os arquivos em `configs/` são os **revisados** (os que devem ser executados na próxima rodada). Os parâmetros da execução de 03/11/2026 estão na pasta original `simulacao_1_2026-11-03_baseline_iiot/configs/`.

![Topologia da planta industrial IIoT](figuras/fig1_topologia_planta_iiot.png)

### 1.2. Origem de cada métrica (simulada vs. analítica)

Nem todas as grandezas comparadas saem do simulador. Isso precisa ser levado em conta ao ler as comparações entre tecnologias.

| Métrica | 5G NR | LoRaWAN |
| :--- | :--- | :--- |
| Entrega de pacotes | **Simulada** | **Simulada** |
| Latência média / máxima | **Simulada** (histograma do `UdpSink`) | **Analítica**: ToA da Semtech (AN1200.13) + 15 ms de *backhaul* assumidos. O FLoRa não registra atraso por pacote. |
| Latência P95/P99 | **Simulada** ⟳ (os valores de 03/11 eram inválidos e foram removidos) | Não disponível |
| Potência e energia por pacote | **Modelo analítico**: `P_TX = 450 mW`, `P_RX = 160 mW`, `P_idle = 25 mW`, 1 ms ativo por PDU MAC. O Simu5G não modela energia de UE nesta configuração. | **Simulada** (`LoRaEnergyConsumer` do FLoRa) |
| Colisões / perdas por sensibilidade | — | **Simuladas** |
| HARQ, SINR, CQI, ocupação de RBs | **Simulados** | — |

### 1.3. Trabalhos Relacionados e Justificativa Metodológica

1. **Modelagem de camada física, sombreamento e ADR no LoRaWAN — Slabicki et al. [1].** Os criadores do FLoRa mostram que avaliar LoRaWAN em espaço livre ou com SF fixo distorce capacidade e consumo. Adotamos o modelo `LoRaLogNormalShadowing` com `γ = 2,08` e `σ = 3,57 dB` e o ADR (`avg`) no nó e no servidor. **Correção:** os parâmetros de referência de [1] usam `d0 = 40 m` (com `PL(d0) = 127,41 dB`). A execução de 03/11 usou `d0 = 150 m` com o mesmo `PL(d0)`, o que reduz a perda de percurso em cerca de 10·2,08·log₁₀(150/40) ≈ **11,9 dB** e torna o canal LoRa mais favorável do que o de [1]. A configuração revisada volta a `d0 = 40 m`.
2. **Avaliação fim-a-fim do 5G NR e latência de cauda — Nardini et al. [2] e 3GPP TS 22.104 [3].** Em IIoT a latência média esconde violações de tempo real causadas por fila e retransmissões. Por isso o estudo modela a pilha completa (rádio NR → gNodeB → UPF → servidor) e reporta atraso de acesso MAC, tentativas HARQ, ocupação de RBs e os valores máximos e de cauda da latência.
3. **Payload igual na camada de aplicação e dupla métrica de energia — Ballerini et al. [4].** O payload de aplicação é o mesmo (32 B), de modo que o peso dos cabeçalhos de cada pilha fica contabilizado. A energia é vista em duas perspectivas: potência média contínua (autonomia de bateria) e energia por pacote entregue.
4. **Mesma geografia, regime operacional nativo — Vejlgaard et al. [5].** As duas tecnologias usam a mesma distribuição de sensores, mas cada uma com o perfil de tráfego típico do seu uso: o LoRaWAN em telemetria periódica e o 5G em supervisão e controle. **Correção:** só o perfil de 300 s respeita o limite de *duty cycle* de 1% da sub-banda EU868 em todas as densidades. No perfil de 60 s, nós em SF11 (ToA ≈ 1,15 s → 1,9%) e SF12 (ToA ≈ 2,14 s → 3,6%) ultrapassam o limite, e o `SimpleLoRaApp` não o impõe. Na prática isso só ocorre em **N = 100**, o único cenário com nós em SF11/SF12; o perfil de 60 s com N = 100 deve ser lido como **cenário de estresse fora do envelope regulatório**.
5. **Complementaridade e arquiteturas híbridas — Mekki et al. [6] e Sinha et al. [7].** O objetivo não é eleger um vencedor único, e sim mapear a faixa de operação adequada a cada tecnologia.

---

## 2. Resultados Consolidados (execução de 03/11/2026, 1 repetição)

### 2.1. Rede 5G Privada (`Simu5G`)

*Dados em [`resultados/iiot_5g_metrics.csv`](resultados/iiot_5g_metrics.csv). Potência e energia: modelo analítico (§1.2).*

| Perfil | N | Enviados | Recebidos | PDR | Lat. média (ms) | Lat. máx. (ms) | Atraso MAC UL (ms) | Tent. HARQ UL | Erro HARQ 1ª tx (%) | SINR UL (dB) | RBs UL ocupados (%) | Vazão app (kbps) | Potência* (mW) | Energia* (mJ/pkt) |
| :--- | :---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 ms | 10 | 1.000 | 1.000 | 100% | 8,551 | 8,863 | 4,000 | 1,0000 | 0,00 | 35,71 | 0,20 | 25,6 | 37,55 | 3,755 |
| 100 ms | 25 | 2.500 | 2.500 | 100% | 8,633 | 47,702 | 4,000 | 1,0000 | 0,00 | 31,05 | 0,50 | 64,0 | 37,57 | 3,757 |
| 100 ms | 50 | 5.000 | 5.000 | 100% | 8,803 | 48,563 | 4,018 | 1,0030 | 0,30 | 24,89 | 1,00 | 128,0 | 37,62 | 3,762 |
| 100 ms | 100 | 10.000 | 10.000 | 100% | 8,997 | **82,702** | 4,016 | 1,0027 | 0,27 | 22,00 | 2,21 | 256,0 | 37,71 | 3,771 |
| 1 s | 10 | 100 | 100 | 100% | 8,551 | 8,863 | 4,000 | 1,0000 | 0,00 | 35,71 | 0,02 | 2,56 | 26,25 | 26,255 |
| 1 s | 25 | 250 | 250 | 100% | 8,527 | 8,863 | 4,000 | 1,0000 | 0,00 | 30,85 | 0,05 | 6,40 | 26,25 | 26,255 |
| 1 s | 50 | 500 | 500 | 100% | 8,542 | 14,029 | 4,012 | 1,0020 | 0,20 | 24,48 | 0,10 | 12,80 | 26,26 | 26,256 |
| 1 s | 100 | 1.000 | 1.000 | 100% | 8,594 | 14,687 | 4,012 | 1,0020 | 0,20 | 21,92 | 0,22 | 25,60 | 26,26 | 26,263 |

\* Modelo analítico. P95/P99 removidos: ver §5, item 1. ⟳

### 2.2. Rede LoRaWAN (`FLoRa`)

*Dados em [`resultados/iiot_lorawan_metrics.csv`](resultados/iiot_lorawan_metrics.csv). Canal com `d0 = 150 m` (ver §5). Latência: modelo analítico (§1.2).*

| Perfil | N | Enviados | Entregues | Entregues / enviados | DER do NS | Colisões | Abaixo da sensib. | Outras perdas | ToA médio (ms) | Lat. média† (ms) | Lat. máx.† (ms) | DC máx. (%) | Potência (mW) | Bateria AA (anos) | Energia (mJ/pkt) | SF final médio |
| :--- | :---: | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 s | 10 | 531 | 517 | 97,36% | 97,18% | 4 | 10 | 0 | 103,6 | 118,6 | 179,4 (SF8) | 0,27 | 1,059 | 0,93 | 73,76 | 7,00 |
| 60 s | 25 | 1.285 | 1.215 | 94,55% | 94,47% | 24 | 44 | 2 | 129,2 | 144,2 | 323,2 (SF9) | 0,51 | 1,084 | 0,91 | 80,27 | 7,00 |
| 60 s | 50 | 2.317 | 2.133 | 92,06% | 92,06% | 109 | 69 | 6 | 205,5 | 220,5 | 590,5 (SF10) | 0,96 | 1,121 | 0,88 | 94,63 | 7,36 |
| 60 s | 100 | 3.497 | 3.218 | 92,02% | 91,94% | 219 | 30 | 30 | 529,3 | 544,3 | 2.153,1 (SF12) | **3,56** | 1,297 | 0,76 | 145,07 | 9,27 |
| 300 s | 10 | 226 | 224 | 99,12% | 99,12% | 1 | 1 | 0 | 118,1 | 133,1 | 179,4 (SF8) | 0,05 | 0,238 | 4,14 | 76,59 | 7,00 |
| 300 s | 25 | 543 | 539 | 99,26% | 99,26% | 2 | 2 | 0 | 160,5 | 175,5 | 323,2 (SF9) | 0,10 | 0,246 | 4,01 | 82,01 | 7,36 |
| 300 s | 50 | 1.183 | 1.148 | 97,04% | 97,04% | 8 | 26 | 1 | 270,3 | 285,3 | 590,5 (SF10) | 0,19 | 0,312 | 3,16 | 97,82 | 7,62 |
| 300 s | 100 | 2.018 | 1.942 | 96,23% | 96,23% | 47 | 20 | 9 | 747,6 | 762,6 | 2.153,1 (SF12) | 0,71 | 0,436 | 2,26 | 161,72 | 9,20 |

† Latência analítica = ToA + 15 ms. "Lat. máx." = ToA do maior SF com pacotes entregues, não um valor medido. "DC máx." = ToA do maior SF em uso ÷ intervalo médio. "Bateria AA" = 31.104 J (2400 mAh, 3,6 V) ÷ potência média. "DER do NS" é o escalar `LoRa_NS_DER` do *Network Server*; no perfil de 60 s ele difere levemente da razão entregues/enviados.

---

## 3. Análise por Dimensão

### 3.1. Entrega de pacotes e causas de perda

![Taxa de entrega e causas de perda](figuras/fig2_pdr_e_colisoes.png)

* **5G privado: 100% de PDR em todos os cenários.** O acesso é escalonado pelo gNodeB (sem disputa pelo canal de dados) e o HARQ recupera os erros de primeira transmissão, que ficaram entre 0,20% e 0,30% nos cenários com N ≥ 50 (`harqTxAttemptsUl ≈ 1,002–1,003`).
* **LoRaWAN, perfil de 300 s:** 99,1–99,3% para N ≤ 25 e 96,2–97,0% para N = 50–100.
* **LoRaWAN, perfil de 60 s:** a entrega cai de 97,4% (N = 10) para 92,1% (N = 50) e **estabiliza** em 92,0% com N = 100. As causas de perda mudam com a densidade:
  * com **N = 10 e N = 25, a maior parte das perdas é por sensibilidade** (10 de 14 e 44 de 70 perdas), não por colisão;
  * com **N = 50 as duas causas se equilibram** (109 colisões e 69 abaixo da sensibilidade);
  * com **N = 100 a colisão domina** (219 de 279 perdas), agravada pelo ToA longo dos nós em SF10–SF12.
* Há perdas não explicadas por colisão nem por sensibilidade (até 30 pacotes em N = 100, perfil de 60 s). Hipóteses a confirmar: gateway *half-duplex* ocupado com *downlink* de ADR, ou pacotes ainda no ar ao fim da simulação.
* Todas as conclusões vêm de **uma única repetição**: diferenças de 1–2 pontos percentuais (por exemplo, 92,06% vs. 92,02%) não são distinguíveis sem intervalo de confiança. ⟳

### 3.2. Latência fim-a-fim

![Latência fim-a-fim](figuras/fig3_latencia_fim_a_fim.png)

* **5G privado.** O atraso de acesso MAC ficou em 4,00–4,02 ms (SR + *grant* + transmissão) e a **latência média** fim-a-fim em **8,53–9,00 ms**. A **latência máxima**, porém, cresce com a carga: 8,86 ms com N = 10, 47,7–48,6 ms com N = 25–50 e **82,7 ms com N = 100 a 100 ms**. No perfil de 1 s, o máximo fica em 8,9–14,7 ms. Portanto, a média atende requisitos de controle da ordem de 10–15 ms, mas **a cauda não foi caracterizada**: sem o P99 válido ⟳ não é possível afirmar determinismo abaixo de 15 ms nos cenários densos.
* **LoRaWAN (valores analíticos).** A latência é dominada pelo ToA de 45 B a 125 kHz: SF7 = 92,4 ms (~107 ms com *backhaul*), SF9 = 308,2 ms, SF10 = 575,5 ms, SF11 = 1.151,0 ms e SF12 = 2.138,1 ms (~2,15 s). Pacote a pacote, isso é **cerca de 12× (SF7) a 250× (SF12)** a latência média do 5G. O modelo não inclui fila nem espera por *duty cycle*, então os valores reais tendem a ser iguais ou maiores.

### 3.3. Consumo energético e autonomia

![Consumo energético](figuras/fig4_consumo_energetico.png)

* **LoRaWAN (simulado).** Potência média de **0,24–0,44 mW** no perfil de 300 s, o que dá **~2,3 a 4,1 anos** com uma pilha AA de Li-SOCl₂ (31.104 J), sem contar autodescarga. No perfil de 60 s, 1,06–1,30 mW, ou **< 1 ano**.
* **5G privado (modelo analítico).** **26,25 mW** (1 s) e **37,6–37,7 mW** (100 ms). A razão para o LoRaWAN varia de **~20×** (5G a 1 s vs. LoRa a 60 s com N = 100) a **~158×** (5G a 100 ms vs. LoRa a 300 s com N = 10). **Esse resultado é dominado pela constante `P_idle = 25 mW`**, assumida para o estado RRC_CONNECTED com C-DRX. Análise de sensibilidade: com `P_idle = 5 mW` (DRX mais agressivo), a potência cairia para ≈ 6,4 mW (1 s) e ≈ 18–20 mW (100 ms). Mesmo assim, ela continuaria uma ordem de grandeza acima do LoRaWAN, então a conclusão qualitativa se mantém; os fatores numéricos, não.
* **Energia por pacote entregue.** 5G: 3,76 mJ/pkt a 100 ms e 26,3 mJ/pkt a 1 s (modelo). LoRaWAN: 73,8–161,7 mJ/pkt (simulado). Os dados indicam que **o custo por pacote do LoRaWAN não é dominado pelo tempo de transmissão**: comparando os perfis de 60 s e 300 s com N = 10, cada ciclo de transmissão custa ≈ 70 mJ, ao passo que a transmissão em SF7 a ≤ 14 dBm consome da ordem de 10–15 mJ. A parcela restante corresponde provavelmente às janelas de recepção RX1/RX2 da Classe A conforme modeladas no `energyConsumptionParameters.xml` do FLoRa (a confirmar). O crescimento com N reflete o aumento do SF médio e as perdas.

### 3.4. ADR no LoRaWAN e uso de recursos no 5G NR

![Distribuição de SF e uso de RBs](figuras/fig5_distribuicao_sf_e_radio_5g.png)

* **ADR.** Todos os nós partem de 14 dBm, com SF inicial definido pela zona de distância (6 nós em SF7, 15 em SF8, 17 em SF9, 22 em SF10, 19 em SF11 e 21 em SF12; SF médio inicial de 9,96 para N = 100). Para N = 10 (até 176 m) e N = 25 (até 258 m), o ADR levou o SF médio final para **7,00–7,36** e a potência média final para **9,8–11,6 dBm**. Para N = 100, o SF médio final foi 9,2–9,3, e no perfil de 60 s os pacotes recebidos se distribuíram em SF7 (27%), SF8 (18%), SF9 (17%), SF10 (16%), SF11 (12%) e SF12 (9%).
* **5G NR.** Com 100 sensores a cada 100 ms (1.000 pacotes/s, 256 kbps de aplicação), a ocupação média de RBs de dados no uplink foi de **1,10 RB (2,21% de 50 RBs)**. Isso mostra folga de capacidade **de dados** na faixa testada. Não autoriza, sozinho, extrapolar para "milhares de sensores": capacidade de controle (PUCCH/SR, PDCCH), acesso aleatório e número de UEs conectados por célula não foram avaliados.

---

## 4. Diretrizes de Decisão Arquitetural

| Caso de uso industrial | Tecnologia indicada | Justificativa (com o grau de evidência desta simulação) |
| :--- | :---: | :--- |
| **Controle em malha fechada, robótica, AGVs, intertravamento** | **5G privado** | Latência média de 8,5–9,0 ms e 100% de entrega. **Ressalva:** máximos de até 82,7 ms em N = 100 a 10 Hz; o atendimento de requisitos de cauda (P99) precisa ser confirmado ⟳. |
| **Monitoramento contínuo (≥ 1 Hz, vibração, acústica)** | **5G privado** | No LoRaWAN, um nó em SF12 precisa de ~2,14 s de ToA e ~212 s de silêncio por transmissão para respeitar 1% de *duty cycle*, o que inviabiliza taxas de 1 Hz ou mais. No 5G, 100 nós a 10 Hz usaram 2,2% dos RBs de dados. |
| **Sensores ambientais, temperatura, pressão, nível (1–15 min)** | **LoRaWAN (Classe A + ADR)** | Entrega de 96,2–99,3% no perfil de 300 s até 100 nós, um gateway para a planta e 0,24–0,44 mW (≈ 2,3–4,1 anos com AA). Resultados obtidos com canal otimista (`d0 = 150 m`) ⟳. |
| **Arquitetura híbrida** | **5G + LoRaWAN** | LoRaWAN para a camada massiva de sensores a bateria e baixa taxa; 5G para tempo real, atuadores, vídeo de inspeção e AGVs (podendo também servir de *backhaul* para os gateways LoRaWAN). |

---

## 5. Limitações e Ameaças à Validade

1. **P95/P99 do 5G inválidos na execução de 03/11.** O script original pegava a borda inferior da faixa do histograma e descartava a faixa de *underflow*, produzindo percentis menores que o mínimo medido (por exemplo, P99 = 8,1 ms com mínimo de 8,25 ms em N = 25). Os valores foram removidos. A configuração revisada grava o vetor `endToEndDelay` do servidor, e o `parse_results.py` calcula os percentis a partir das amostras. ⟳
2. **Canal LoRa com `d0 = 150 m`.** O canal ficou ~11,9 dB mais favorável que a referência [1]. Com `d0 = 40 m`, espera-se SF médio maior, mais perdas por sensibilidade e mais colisões; os números do LoRaWAN na §2.2 são, portanto, **otimistas**. ⟳
3. **Canais diferentes entre as tecnologias.** O 5G usa o modelo padrão do Simu5G, não um modelo de fábrica (InF); o LoRa usa log-normal. A comparação de cobertura e robustez entre tecnologias fica limitada por isso.
4. **Energia do 5G e latência do LoRa são analíticas** (§1.2). As comparações de energia e latência entre tecnologias misturam um resultado simulado com um modelo.
5. **Estatística.** Uma repetição por cenário e 10 s de medição no 5G (100 pacotes no perfil de 1 s com N = 10). A configuração revisada usa 5 repetições e 30 s de medição. ⟳
6. **Cargas oferecidas diferentes.** Os perfis 5G (0,1–1 s) e LoRaWAN (60–300 s) não oferecem a mesma carga; as taxas de entrega das duas tecnologias não são diretamente comparáveis, só a tendência de cada uma com N.
7. **Perfil de 60 s com N = 100** ultrapassa o *duty cycle* de 1% (até 3,6%), o que superestima a carga permitida na prática.

---

## 6. Referências Bibliográficas

1. **M. Slabicki, G. Premsankar, and M. Di Francesco**, "Adaptive configuration of LoRa networks for dense IoT deployments," in *Proc. IEEE/IFIP Network Operations and Management Symposium (NOMS)*, Taipei, Taiwan, 2018, pp. 1–9, doi: `10.1109/NOMS.2018.8406255`.
2. **G. Nardini, D. Sabella, G. Stea, P. Thakkar, and A. Virdis**, "Simu5G–An OMNeT++ Library for End-to-End Performance Evaluation of 5G Networks," *IEEE Access*, vol. 8, pp. 181176–181191, 2020, doi: `10.1109/ACCESS.2020.3028550`.
3. **3GPP**, "Service requirements for cyber-physical control applications in vertical domains," Technical Specification TS 22.104.
4. **M. Ballerini, T. Polonelli, D. Brunelli, M. Magno, and L. Benini**, "NB-IoT Versus LoRaWAN: An Experimental Evaluation for Industrial Applications," *IEEE Transactions on Industrial Informatics*, vol. 16, no. 12, pp. 7802–7811, Dec. 2020, doi: `10.1109/TII.2020.2987423`.
5. **B. Vejlgaard, M. Lauridsen, H. Nguyen, I. Z. Kovács, P. Mogensen, and M. Sorensen**, "Coverage and Capacity Analysis of Sigfox, LoRa, GPRS, and NB-IoT," in *Proc. IEEE 85th Vehicular Technology Conference (VTC Spring)*, Sydney, Australia, 2017, pp. 1–5, doi: `10.1109/VTCSpring.2017.8108666`.
6. **K. Mekki, E. Bajic, F. Chaxel, and F. Meyer**, "A comparative study of LPWAN technologies for large-scale IoT deployment," *ICT Express*, vol. 5, no. 1, pp. 1–7, Mar. 2019, doi: `10.1016/j.icte.2017.12.005`.
7. **R. S. Sinha, Y. Wei, and S.-H. Hwang**, "A survey on LPWA technology: LoRa and NB-IoT," *ICT Express*, vol. 3, no. 1, pp. 14–21, Mar. 2017, doi: `10.1016/j.icte.2017.03.004`.
8. **Semtech**, "LoRa Modem Designer's Guide," Application Note AN1200.13, 2013. *(Fórmula de Time-on-Air.)*
