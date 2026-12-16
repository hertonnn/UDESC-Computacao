<div align="center">

# 🌐 Redes de Computadores (REC) - UDESC

![img_rec](../utils/img/img_rec.png)

[![Wireshark](https://img.shields.io/badge/Wireshark-1679A7?style=for-the-badge&logo=wireshark&logoColor=white)](https://www.wireshark.org/)
[![Cisco Packet Tracer](https://img.shields.io/badge/Packet_Tracer-1BA0D7?style=for-the-badge&logo=cisco&logoColor=white)](https://www.netacad.com/pt/courses/getting-started-cisco-packet-tracer?courseLang=pt-BR)
[![OMNeT++](https://img.shields.io/badge/OMNeT++-6.5.0-2E7D32?style=for-the-badge)](https://omnetpp.org/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

Estudo das camadas, protocolos e tecnologias que fazem a Internet funcionar, da aplicação ao meio físico. Repositório com as avaliações progressivas e o trabalho final da disciplina de Redes de Computadores (REC0003 – BCC/UDESC, 2026/2).

[O que é REC?](#-o-que-é-redes-de-computadores) •
[Roadmap](#-roadmap-da-disciplina) •
[Estrutura](#-estrutura-do-repositório) •
[Avaliações](#-avaliações-progressivas) •
[Trabalho Final](#-trabalho-final-te1-5g-privado-vs-lorawan) •
[Materiais](#-materiais-e-links-úteis)

</div>

---

## 🚀 O que é Redes de Computadores?

**Redes de Computadores** estuda como dispositivos trocam dados de forma organizada. O problema é dividido em **camadas**: cada uma resolve uma parte dele e oferece um serviço à camada de cima.

| Camada | Função | Exemplos |
| :--- | :--- | :--- |
| **Aplicação** | Serviços usados pelos programas | HTTP/HTTPS, FTP, SMTP, IMAP, POP3, Telnet, SSH, DNS, P2P |
| **Transporte** | Comunicação fim a fim entre processos | TCP, UDP, QUIC |
| **Rede** | Endereçamento e roteamento | IP, tabelas de roteamento, roteamento por rótulos |
| **Enlace** | Entrega de quadros entre nós vizinhos | Ethernet, IEEE 802.11, FDDI, Frame Relay |
| **Física** | Transmissão dos bits pelo meio | Meios guiados e sem fio |

---

## 📌 Roadmap da Disciplina

Módulos na ordem em que aparecem no Moodle (2026/2):

- [x] **Módulo 01** — Plano de ensino e método de avaliação
- [x] **Módulo 02** — Conceitos básicos
- [x] **Módulo 03** — Classificações *(LAN, MAN, WAN e topologias)*
- [x] **Módulo 04** — Internet e organização de protocolos *(encapsulamento, segmentação e fragmentação)*
- [x] **Módulo 05** — Camada de aplicação
  - 05.1 Introdução
  - 05.2 HTTP/HTTPS e FTP
  - 05.3 SMTP, IMAP, POP3, Telnet, SSH e DNS
  - 05.4 Paradigma P2P *(BitTorrent e Bitcoin)*
- [x] **Módulo 06** — Camada de transporte
- [x] **Módulo 07** — Camada de rede *(endereçamento IP, roteamento e circuitos virtuais)*
- [x] **Módulo 08** — Camada de enlace
- [x] **Módulo 09** — Camada física

---

## 📂 Estrutura do Repositório

| Diretório | Descrição |
| :--- | :--- |
| [`Avaliações Progressivas/`](./Avalia%C3%A7%C3%B5es%20Progressivas) | Enunciados, gabaritos e resoluções das questões das AP1 e AP2. |
| [`iiot-sim-results/`](./iiot-sim-results) | Trabalho final: simulações, configurações, resultados, figuras e artigo. |

> Os slides dos módulos e os *dumps* do Wireshark ficam no Moodle da disciplina e não estão neste repositório.

---

## 📝 Avaliações Progressivas

As avaliações são compostas por questões aplicadas ao longo do semestre.

### AP1 — Conceitos e camada de aplicação

| Questão | Tema | Material |
| :---: | :--- | :--- |
| **Q0** | Comparação entre LAN, MAN e WAN | [Planilha](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q/AP1Q0_LAN_MAN_WAN_v2.ods) |
| **Q1** | Topologias de rede | [Planilha](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q1/202602_AP1Q1.ods) |
| **Q2** | Encapsulamento e fragmentação de pacotes | [Enunciado](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q2/20260818_Exercicio_Fragmentacao_v5.pdf) · [Gabarito](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q2/AP1Q2_Gabarito.ods) · [Resolução](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q2/Atividade_REDES.pdf) |
| **Q3** | HTTP/3: comparação entre versões, cenários de uso e funcionamento | [Resolução](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q3/AP1Q3.%20-%20Resolu%C3%A7%C3%A3o.pdf) |
| **Q4** | Tunelamento de sessão gráfica (VNC) via SSH | [Resolução](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q4/Tunelamento_de_Sessao_Grafica_%28VNC%29_via_SSH_Mariana_Herton.pdf) · [Anotações](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q4/SSH%20e%20Tunelamento.md.txt) |
| **Q5** | P2P e sistemas híbridos: IPFS e Discord | — |

Cenário da **AP1Q4**: o cliente acessa o computador A por SSH e, através dele, a sessão gráfica do computador B.

![Cenário do tunelamento SSH](./Avalia%C3%A7%C3%B5es%20Progressivas/AP1Q4/Tunelamento_SSH.png)

### AP2 — Transporte, rede, enlace e física

| Questão | Tema | Material |
| :---: | :--- | :--- |
| **Q1** | Análise de TCP/UDP com Wireshark *(janelas, retransmissões e gráfico tempo-sequência)* | — |
| **Q2** | Política de endereçamento IP e roteamento estático | [Endereçamento](./Avalia%C3%A7%C3%B5es%20Progressivas/AP2Q2/Mariana_Herton_endere%C3%A7amento.pdf) · [Topologia `.pkt`](./Avalia%C3%A7%C3%B5es%20Progressivas/AP2Q2/Mariana_Herton_AP2Q2.pkt) |
| **Q3** | Circuitos virtuais | — |
| **Q4** | Ataque *Man-in-the-Middle* em rede IEEE 802.11, em ambiente controlado | — |
| **Q5** | Tecnologias das camadas de enlace e física | — |

---

## 📡 Trabalho Final (TE1): 5G Privado vs. LoRaWAN

**Uma Análise sobre Redes 5G Privadas para IIoT e Estudo Comparativo com a Tecnologia LoRaWAN**  
*Arthur B. Silva, André V. Trentini, Herton S. e Silva e Mariana dos Santos*

O trabalho simula, no **OMNeT++**, uma planta industrial de 1 km² com até 100 sensores e compara as duas tecnologias em entrega de pacotes, latência e consumo de energia. O 5G usa o **Simu5G** e o LoRaWAN usa o **FLoRa**.

| Conteúdo | Descrição |
| :--- | :--- |
| 📄 [Artigo (PDF)](./iiot-sim-results/Trabalho___Redes/Trabalho___Redes.pdf) | Texto no modelo SBC, com manual de instalação, manual de uso e análise. |
| 📘 [Visão geral do projeto](./iiot-sim-results/README_PROJETO_IIOT.md) | Organização das simulações. |
| 🧪 [Simulação 1 (revisada)](./iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot_revisada/RELATORIO_COMPARATIVO_IIOT_5G_VS_LORAWAN.md) | Cenário base com 10, 25, 50 e 100 sensores. Corrige a [versão original](./iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot). |
| 🧪 [Simulação 2](./iiot-sim-results/simulacao_2_2026-11-04_evolucao_ballerini2020/RELATORIO_SIMULACAO_2_EVOLUCAO_METODOLOGICA.md) | 32 cenários variando *payload*, severidade do canal e número de *gateways*. |
| 🔁 [Guia de reexecução](./iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot_revisada/REEXECUCAO.md) | Passo a passo para repetir a Simulação 1. |

### Resultados da Simulação 1

| Métrica | 5G privado | LoRaWAN |
| :--- | :---: | :---: |
| Entrega de pacotes | 100% | 92,0% a 99,3% |
| Latência média | 8,5 a 9,0 ms | 119 a 763 ms *(calculada)* |
| Potência média por nó | 26,2 a 37,7 mW *(calculada)* | 0,24 a 1,30 mW |

O 5G entregou todos os pacotes com latência baixa, enquanto o LoRaWAN consumiu muito menos energia. A escolha depende da aplicação: controle de processos favorece o 5G, e monitoramento a bateria favorece o LoRaWAN.

> ⚠️ Resultados preliminares: uma repetição por cenário, e as duas redes usam perfis de tráfego e modelos de canal diferentes. Os valores marcados como *calculados* vêm de modelo analítico, não do simulador.

![Entrega de pacotes e colisões](./iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot_revisada/figuras/fig2_pdr_e_colisoes.png)

![Consumo energético](./iiot-sim-results/simulacao_1_2026-11-03_baseline_iiot_revisada/figuras/fig4_consumo_energetico.png)

---

## 📚 Materiais e Links Úteis

### 📖 Livros indicados
* **Comer, D. E.** *Redes de Computadores e Internet*.
* *Metodologia de Pesquisa para Ciência da Computação*.

### 🔗 Ferramentas e referências
* 🎬 [**Curso sobre QUIC, HTTP/3 e TLS 1.3**](https://www.youtube.com/watch?v=8hmnzwmaJDo) — base da AP1Q3.
* 🦈 [**Wireshark**](https://www.wireshark.org/) — captura e análise de pacotes.
* 🧭 [**Cisco Packet Tracer**](https://www.netacad.com/pt/courses/getting-started-cisco-packet-tracer?courseLang=pt-BR) — curso introdutório gratuito, com certificado.
* 📦 [**A-Packets**](https://apackets.com/) — análise de arquivos `.pcap` pelo navegador.
* 🛰️ [**OMNeT++**](https://omnetpp.org/), [**Simu5G**](https://simu5g.org/) e [**FLoRa**](https://flora.aalto.fi/) — simuladores do trabalho final.
* 📚 [**Zotero**](https://www.zotero.org/) — gerenciador de referências.

---

<div align="center">
  <i>"Cada camada resolve um problema e confia na de baixo para resolver o resto."</i> 🌐✨
</div>

## Trabalhos Acadêmicos Relacionados (UDESC)

Abaixo está um trabalho acadêmico desenvolvido na UDESC que se relaciona com o conteúdo desta disciplina:

- **Análise do desempenho de protocolos para privacidade no DNS**
  - *Autor(es)/Ano:* Guilherme Roberto Utech (Orientador: Rafael Rodrigues Obelheiro) / 2022
  - *Link:* [https://repositorio.udesc.br/handle/UDESC/16653](https://repositorio.udesc.br/handle/UDESC/16653)
