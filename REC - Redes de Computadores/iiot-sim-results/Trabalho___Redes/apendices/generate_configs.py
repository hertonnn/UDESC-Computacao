"""
Gera a topologia (sensor_positions.csv) e os dois omnetpp.ini da Simulacao 1 (revisada).

Os arquivos gerados por este script sao EXATAMENTE os que devem ser executados:
  configs/sensor_positions.csv
  configs/iiot_5g_omnetpp.ini
  configs/iiot_lorawan_omnetpp.ini

Uso:
  python3 generate_configs.py                       # grava apenas em ../configs
  python3 generate_configs.py \
      --simu5g-dir ~/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g \
      --flora-dir  ~/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan
                                                    # grava tambem nas pastas de simulacao

Alteracoes em relacao a versao de 03/11/2026 (ver DESCRICAO_E_METADADOS_SIMULACAO_1.md, secao 4):
  * o .ini do LoRaWAN agora e gerado com os mesmos parametros de canal que foram declarados
    (pathLoss.typename, d0, gamma, sigma explicitos);
  * d0 volta ao valor de referencia do FLoRa / Slabicki et al. (40 m) em vez de 150 m;
  * potencia inicial de 14 dBm para todos os nos (era o que o .ini executado usava; o CSV
    antigo listava 8/11/14 dBm por engano);
  * REPEAT repeticoes independentes (sementes distintas) para permitir intervalo de confianca;
  * tempo de medicao do 5G ampliado e gravacao do vetor endToEndDelay do servidor, para que
    P95/P99 sejam calculados a partir das amostras reais e nao do histograma.
"""
import argparse
import math
import os
import random

# ---------------------------------------------------------------------------
# Parametros do experimento (altere aqui, e somente aqui)
# ---------------------------------------------------------------------------
SEED_TOPOLOGIA = 42
N_SENSORES = 100
DENSIDADES = [10, 25, 50, 100]
REPEAT = 5                      # repeticoes independentes por cenario

GW_X, GW_Y = 500.0, 500.0       # gNodeB / gateway no centro da planta

# 5G (Simu5G)
SIM5G_TIME_S = 32               # tempo total simulado
SIM5G_WARMUP_S = 2              # descartado das estatisticas -> 30 s de medicao
PAYLOAD_B = 32

# LoRaWAN (FLoRa) - canal LoRaLogNormalShadowing
# Valores de referencia do FLoRa / Slabicki et al. (2018): d0 = 40 m, PL(d0) = 127,41 dB,
# gamma = 2,08, sigma = 3,57 dB. PL(d0) nao e redefinido aqui (fica o default do modulo).
LORA_D0_M = 40
LORA_GAMMA = 2.08
LORA_SIGMA_DB = 3.57
LORA_TP_INICIAL_DBM = 14
LORA_SIM_60S = 3600
LORA_SIM_300S = 7200


def gerar_sensores():
    """Espiral aurea de 40 m a 480 m em torno do centro. Mesma sequencia da versao original,
    portanto as coordenadas sao identicas as de 03/11/2026."""
    random.seed(SEED_TOPOLOGIA)
    sensores = []
    for i in range(N_SENSORES):
        r = 40.0 + 440.0 * math.sqrt((i + 0.5) / N_SENSORES)
        theta = (i * 2.399963229728653) + random.uniform(-0.1, 0.1)
        x = round(GW_X + r * math.cos(theta), 2)
        y = round(GW_Y + r * math.sin(theta), 2)
        dist = round(math.hypot(x - GW_X, y - GW_Y), 2)
        # SF inicial por zona de distancia (antes do ADR)
        if dist < 150:
            sf = 7
        elif dist < 240:
            sf = 8
        elif dist < 310:
            sf = 9
        elif dist < 380:
            sf = 10
        elif dist < 430:
            sf = 11
        else:
            sf = 12
        sensores.append((i, x, y, dist, sf, LORA_TP_INICIAL_DBM))
    return sensores


def csv_posicoes(sensores):
    linhas = ["sensor_id,x_m,y_m,distance_m,initial_sf,initial_tp_dbm"]
    for s in sensores:
        linhas.append(",".join(str(v) for v in s))
    return "\n".join(linhas) + "\n"


def ini_5g(sensores):
    dens = ", ".join(str(n) for n in DENSIDADES)
    txt = f"""[General]
abstract = true
network = simu5g.simulations.nr.networks.SingleCell_Standalone
sim-time-limit = {SIM5G_TIME_S}s
warmup-period = {SIM5G_WARMUP_S}s
**.routingRecorder.enabled = false
seed-set = ${{repetition}}
repeat = {REPEAT}

output-scalar-file = ${{resultdir}}/${{configname}}-N${{numUEs}}-rep${{repetition}}.sca
output-vector-file = ${{resultdir}}/${{configname}}-N${{numUEs}}-rep${{repetition}}.vec

# Somente o vetor de atraso fim-a-fim do servidor e gravado (necessario para P95/P99 exatos).
# A primeira regra que casa vence, por isso ela vem antes da regra geral.
*.server.app[0].endToEndDelay:vector.vector-recording = true
**.vector-recording = false

# Planta industrial (1000 m x 1000 m)
**.mobility.constraintAreaMinX = 0m
**.mobility.constraintAreaMinY = 0m
**.mobility.constraintAreaMinZ = 0m
**.mobility.constraintAreaMaxX = 1000m
**.mobility.constraintAreaMaxY = 1000m
**.mobility.constraintAreaMaxZ = 0m
**.mobility.initFromDisplayString = false
**.mobility.typename = "StationaryMobility"

# Radio 5G NR Standalone (50 RBs)
**.numBands = 50
**.ueTxPower = 23dBm
**.eNodeBTxPower = 40dBm
**.targetBler = 0.01
**.blerShift = 5
# Canal: modelo padrao do Simu5G (nao e o InF/Indoor Factory do 3GPP TR 38.901).
# Isso e uma limitacao declarada no relatorio; nao foi alterado para manter a
# comparabilidade com a execucao de 03/11/2026.

*.configurator.config = xmldoc("./demo.xml")

# gNodeB no centro da planta (500 m, 500 m)
*.gnb.mobility.initialX = {GW_X:.0f}m
*.gnb.mobility.initialY = {GW_Y:.0f}m

*.numUe = ${{numUEs={dens}}}
*.ue[*].servingNodeId = 0
*.ue[*].nrServingNodeId = 1

# Aplicacao: UdpBasicApp (sensor) -> UdpSink (servidor apos o UPF)
*.ue[*].numApps = 1
*.ue[*].app[0].typename = "UdpBasicApp"
*.ue[*].app[0].destAddresses = "server"
*.ue[*].app[0].destPort = 5000
*.ue[*].app[0].messageLength = {PAYLOAD_B}B
*.ue[*].app[0].startTime = uniform(0.1s, 1.0s)

*.server.numApps = 1
*.server.app[0].typename = "UdpSink"
*.server.app[0].localPort = 5000

# Coordenadas reprodutiveis dos sensores
"""
    for idx, x, y, _, _, _ in sensores:
        txt += f"*.ue[{idx}].mobility.initialX = {x}m\n"
        txt += f"*.ue[{idx}].mobility.initialY = {y}m\n"
    txt += f"""
[Config IIoT_5G_100ms]
description = "5G NR Private IIoT - High Frequency Telemetry ({PAYLOAD_B}B every 100ms)"
*.ue[*].app[0].sendInterval = 0.1s

[Config IIoT_5G_1s]
description = "5G NR Private IIoT - Periodic Telemetry ({PAYLOAD_B}B every 1s)"
*.ue[*].app[0].sendInterval = 1.0s
"""
    return txt


def ini_lorawan(sensores):
    dens = ", ".join(str(n) for n in DENSIDADES)
    txt = f"""[General]
network = flora.simulations.LoRaNetworkTest
sim-time-limit = {LORA_SIM_60S}s
simtime-resolution = -11
seed-set = ${{repetition}}
repeat = {REPEAT}
**.vector-recording = false

output-scalar-file = ${{resultdir}}/${{configname}}-N${{numNodes}}-rep${{repetition}}.sca
output-vector-file = ${{resultdir}}/${{configname}}-N${{numNodes}}-rep${{repetition}}.vec

**.maxTransmissionDuration = 4s
**.energyDetection = -110dBm
rng-class = "cMersenneTwister"

# Gateway e Network Server (ADR ativo)
**.numberOfGateways = 1
**.loRaGW[0].**.initialX = {GW_X:.2f}m
**.loRaGW[0].**.initialY = {GW_Y:.2f}m
**.LoRaGWNic.radio.iAmGateway = true
**.loRaGW[*].**.initFromDisplayString = false
**.loRaGW[*].numUdpApps = 1
**.loRaGW[0].packetForwarder.localPort = 2000
**.loRaGW[0].packetForwarder.destPort = 1000
**.loRaGW[0].packetForwarder.destAddresses = "networkServer"
**.loRaGW[0].packetForwarder.indexNumber = 0

**.networkServer.numApps = 1
**.networkServer.**.evaluateADRinServer = true
**.networkServer.app[0].typename = "NetworkServerApp"
**.networkServer.app[0].destAddresses = "loRaGW[0]"
**.networkServer.app[0].destPort = 2000
**.networkServer.app[0].localPort = 1000
**.networkServer.app[0].adrMethod = "avg"

# Planta industrial (1000 m x 1000 m)
**.constraintAreaMinX = 0m
**.constraintAreaMinY = 0m
**.constraintAreaMinZ = 0m
**.constraintAreaMaxX = 1000m
**.constraintAreaMaxY = 1000m
**.constraintAreaMaxZ = 0m
**.alohaChannelModel = false
LoRaNetworkTest.**.radio.separateTransmissionParts = false
LoRaNetworkTest.**.radio.separateReceptionParts = false
**.ipv4Delayer.config = xmldoc("cloudDelays.xml")
**.radio.radioMediumModule = "LoRaMedium"
**.minInterferenceTime = 0s
**.displayAddresses = false

# Canal LoRaLogNormalShadowing com os parametros de referencia de Slabicki et al. (2018)
**.LoRaMedium.pathLoss.typename = "LoRaLogNormalShadowing"
**.LoRaMedium.pathLoss.d0 = {LORA_D0_M}m
**.LoRaMedium.pathLoss.gamma = {LORA_GAMMA}
**.LoRaMedium.pathLoss.sigma = {LORA_SIGMA_DB}

# Sensores IIoT (payload de {PAYLOAD_B} B, ADR ativo, consumidor de energia configurado)
**.numberOfNodes = ${{numNodes={dens}}}
**.numberOfPacketsToSend = 0
**.loRaNodes[*].**.initFromDisplayString = false
**.loRaNodes[*].**.evaluateADRinNode = true
**.loRaNodes[*].**initialLoRaBW = 125 kHz
**.loRaNodes[*].**initialLoRaCR = 4
**.loRaNodes[*].**initialLoRaTP = {LORA_TP_INICIAL_DBM}dBm
**.loRaNodes[*].numApps = 1
**.loRaNodes[*].app[0].typename = "SimpleLoRaApp"
**.loRaNodes[*].app[0].dataSize = {PAYLOAD_B}B

**.loRaNodes[*].LoRaNic.radio.energyConsumer.typename = "LoRaEnergyConsumer"
**.loRaNodes[*].**.energySourceModule = "^.IdealEpEnergyStorage"
**.loRaNodes[*].LoRaNic.radio.energyConsumer.configFile = xmldoc("energyConsumptionParameters.xml")

# Coordenadas reprodutiveis e SF inicial por zona de distancia
"""
    for idx, x, y, _, sf, _ in sensores:
        txt += f"**.loRaNodes[{idx}].**.initialX = {x}m\n"
        txt += f"**.loRaNodes[{idx}].**.initialY = {y}m\n"
        txt += f"**.loRaNodes[{idx}].**initialLoRaSF = {sf}\n"
    txt += f"""
# ATENCAO: com intervalo medio de 60 s, nos em SF11 (ToA ~1,15 s) e SF12 (ToA ~2,14 s)
# ultrapassam o duty cycle de 1% da sub-banda EU868; o SimpleLoRaApp nao impoe esse limite.
# Este perfil e tratado no relatorio como cenario de estresse fora do envelope regulatorio.
[Config IIoT_LoRa_60s]
description = "LoRaWAN IIoT - Intensive Telemetry ({PAYLOAD_B}B, mean interval 60s) - stress, exceeds 1% DC for SF11/12"
sim-time-limit = {LORA_SIM_60S}s
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config IIoT_LoRa_300s]
description = "LoRaWAN IIoT - Standard Telemetry ({PAYLOAD_B}B, mean interval 300s)"
sim-time-limit = {LORA_SIM_300S}s
**.timeToFirstPacket = exponential(300s)
**.timeToNextPacket = exponential(300s)
"""
    return txt


def gravar(caminho, conteudo):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(conteudo)
    print(f"  gravado: {caminho}")


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", default=os.path.join(aqui, "..", "configs"),
                    help="pasta onde gravar CSV e .ini (padrao: ../configs)")
    ap.add_argument("--simu5g-dir", help="pasta da simulacao no Simu5G (recebe omnetpp.ini)")
    ap.add_argument("--flora-dir", help="pasta da simulacao no FLoRa (recebe omnetpp.ini)")
    a = ap.parse_args()

    sensores = gerar_sensores()
    pos, i5, il = csv_posicoes(sensores), ini_5g(sensores), ini_lorawan(sensores)

    out = os.path.abspath(os.path.expanduser(a.out_dir))
    gravar(os.path.join(out, "sensor_positions.csv"), pos)
    gravar(os.path.join(out, "iiot_5g_omnetpp.ini"), i5)
    gravar(os.path.join(out, "iiot_lorawan_omnetpp.ini"), il)
    if a.simu5g_dir:
        gravar(os.path.join(os.path.expanduser(a.simu5g_dir), "omnetpp.ini"), i5)
    if a.flora_dir:
        gravar(os.path.join(os.path.expanduser(a.flora_dir), "omnetpp.ini"), il)


if __name__ == "__main__":
    main()
