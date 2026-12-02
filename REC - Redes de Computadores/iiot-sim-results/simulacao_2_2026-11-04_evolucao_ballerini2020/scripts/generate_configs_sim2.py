#!/usr/bin/env python3
"""
Simulacao 2 - Gerador de Configuracoes OMNeT++ (Simu5G 1.8.0 & FLoRa 1.3.2)
Evolucao Metodologica fundamentada em:
- Ballerini et al. (2020): Variacao de Payload (16B, 32B, 64B, 128B), Edge Buffering/Caching e Canal NLOS Severo
- Slabicki et al. (2018): Diversidade Espacial com Multiplos Gateways (1 GW vs. 2 GWs) e ADR
"""
import math
import random
import os

random.seed(42)

# Mesmas 100 coordenadas reprodutiveis (x_i, y_i) na planta 1000m x 1000m da Simulacao 1
GW_X, GW_Y = 500.0, 500.0
sensors = []
for i in range(100):
    r = 40.0 + 440.0 * math.sqrt((i + 0.5) / 100.0)
    theta = (i * 2.399963229728653) + random.uniform(-0.1, 0.1)
    x = round(GW_X + r * math.cos(theta), 2)
    y = round(GW_Y + r * math.sin(theta), 2)
    dist = round(math.hypot(x - GW_X, y - GW_Y), 2)
    if dist < 150:
        sf, tp = 7, 8
    elif dist < 240:
        sf, tp = 8, 11
    elif dist < 310:
        sf, tp = 9, 11
    elif dist < 380:
        sf, tp = 10, 14
    elif dist < 430:
        sf, tp = 11, 14
    else:
        sf, tp = 12, 14
    sensors.append((i, x, y, dist, sf, tp))

sim2_5g_dir = os.path.expanduser("~/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g_sim2")
sim2_lora_dir = os.path.expanduser("~/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan_sim2")
os.makedirs(sim2_5g_dir, exist_ok=True)
os.makedirs(sim2_lora_dir, exist_ok=True)

# -------------------------------------------------------------------------
# 1. Gerar omnetpp.ini da Simulacao 2 para 5G NR Privado (Simu5G 1.8.0)
# -------------------------------------------------------------------------
ini_5g = """[General]
abstract = true
network = simu5g.simulations.nr.networks.SingleCell_Standalone
sim-time-limit = 12s
warmup-period = 2s
**.routingRecorder.enabled = false
**.vector-recording = false
seed-set = ${repetition}
repeat = 1

output-scalar-file = ${resultdir}/${configname}-N${numUEs}-rep${repetition}.sca
output-vector-file = ${resultdir}/${configname}-N${numUEs}-rep${repetition}.vec

# Planta industrial (1000m x 1000m)
**.mobility.constraintAreaMinX = 0m
**.mobility.constraintAreaMinY = 0m
**.mobility.constraintAreaMinZ = 0m
**.mobility.constraintAreaMaxX = 1000m
**.mobility.constraintAreaMaxY = 1000m
**.mobility.constraintAreaMaxZ = 0m
**.mobility.initFromDisplayString = false
**.mobility.typename = "StationaryMobility"

# Parametros 5G NR Standalone (50 RBs)
**.numBands = 50
**.ueTxPower = 23dBm
**.eNodeBTxPower = 40dBm
**.targetBler = 0.01
**.blerShift = 5

*.configurator.config = xmldoc("./demo.xml")

# gNodeB no centro da planta (500m, 500m)
*.gnb.mobility.initialX = 500m
*.gnb.mobility.initialY = 500m

# Sensores NR UEs (Escalas de alta densidade: N = 50 e 100)
*.numUe = ${numUEs=50, 100}
*.ue[*].servingNodeId = 0
*.ue[*].nrServingNodeId = 1

*.ue[*].numApps = 1
*.ue[*].app[0].typename = "UdpBasicApp"
*.ue[*].app[0].destAddresses = "server"
*.ue[*].app[0].destPort = 5000
*.ue[*].app[0].startTime = uniform(0.1s, 0.9s)

*.server.numApps = 1
*.server.app[0].typename = "UdpSink"
*.server.app[0].localPort = 5000

# Coordenadas reprodutiveis dos 100 sensores IIoT
"""
for idx, x, y, dist, sf, tp in sensors:
    ini_5g += f"*.ue[{idx}].mobility.initialX = {x}m\n"
    ini_5g += f"*.ue[{idx}].mobility.initialY = {y}m\n"

ini_5g += """
# =========================================================================
# EIXO A: Sensibilidade ao Tamanho do Payload e Edge Buffering (Ballerini et al., 2020)
# =========================================================================
[Config Sim2_5G_Payload16B]
description = "5G NR - Payload Compacto 16B a cada 100ms (Sem Buffering)"
*.ue[*].app[0].messageLength = 16B
*.ue[*].app[0].sendInterval = 0.1s

[Config Sim2_5G_Payload32B]
description = "5G NR - Payload Baseline 32B a cada 100ms"
*.ue[*].app[0].messageLength = 32B
*.ue[*].app[0].sendInterval = 0.1s

[Config Sim2_5G_Payload64B]
description = "5G NR - Payload Intermediario 64B a cada 100ms"
*.ue[*].app[0].messageLength = 64B
*.ue[*].app[0].sendInterval = 0.1s

[Config Sim2_5G_Payload128B]
description = "5G NR - Payload Lote/Espectro 128B a cada 100ms"
*.ue[*].app[0].messageLength = 128B
*.ue[*].app[0].sendInterval = 0.1s

[Config Sim2_5G_Buffering128B_400ms]
description = "5G NR - Edge Buffering (4x32B = 128B enviados a cada 400ms, mesma taxa de bytes/s)"
*.ue[*].app[0].messageLength = 128B
*.ue[*].app[0].sendInterval = 0.4s

# =========================================================================
# EIXO B: Severidade do Canal Industrial (Heavy Metallic NLOS / Deep Indoor)
# =========================================================================
[Config Sim2_5G_HeavyNLOS_32B]
description = "5G NR - Ambiente Industrial Metalico Severo (NLOS Industrial + Fading Rayleigh + Atenuacao Metalica, 32B)"
*.ue[*].app[0].messageLength = 32B
*.ue[*].app[0].sendInterval = 0.1s
**.dynamicLos = false
**.fixedLos = false
**.shadowing = true
**.fading = true
**.fadingType = "RAYLEIGH"
**.cableLoss = 6dB
**.ueNoiseFigure = 11dBm
**.bsNoiseFigure = 9dBm

[Config Sim2_5G_HeavyNLOS_64B]
description = "5G NR - Ambiente Industrial Metalico Severo (NLOS Industrial + Fading Rayleigh + Atenuacao Metalica, 64B)"
extends = Sim2_5G_HeavyNLOS_32B
*.ue[*].app[0].messageLength = 64B
"""

with open(os.path.join(sim2_5g_dir, "omnetpp.ini"), "w") as f:
    f.write(ini_5g)

# -------------------------------------------------------------------------
# 2. Gerar omnetpp.ini da Simulacao 2 para LoRaWAN (FLoRa 1.3.2)
# -------------------------------------------------------------------------
ini_lora = """[General]
network = flora.simulations.LoRaNetworkTest
sim-time-limit = 3600s
simtime-resolution = -11
seed-set = ${repetition}
repeat = 1
**.vector-recording = false

output-scalar-file = ${resultdir}/${configname}-N${numNodes}-rep${repetition}.sca
output-vector-file = ${resultdir}/${configname}-N${numNodes}-rep${repetition}.vec

**.maxTransmissionDuration = 10s
**.energyDetection = -110dBm
rng-class = "cMersenneTwister"

# Configuracao Padrao: 1 Gateway Central (500m, 500m) + Network Server com ADR
**.numberOfGateways = 1
**.loRaGW[0].**.initialX = 500.00m
**.loRaGW[0].**.initialY = 500.00m
**.LoRaGWNic.radio.iAmGateway = true
**.loRaGW[*].**.initFromDisplayString = false
**.loRaGW[*].numUdpApps = 1
**.loRaGW[*].packetForwarder.localPort = 2000
**.loRaGW[*].packetForwarder.destPort = 1000
**.loRaGW[*].packetForwarder.destAddresses = "networkServer"
**.loRaGW[*].packetForwarder.indexNumber = 0

**.networkServer.numApps = 1
**.networkServer.**.evaluateADRinServer = true
**.networkServer.app[0].typename = "NetworkServerApp"
**.networkServer.app[0].destAddresses = "loRaGW[0]"
**.networkServer.app[0].destPort = 2000
**.networkServer.app[0].localPort = 1000
**.networkServer.app[0].adrMethod = "avg"

# Planta industrial (1000m x 1000m) - Canal Padrao (sigma = 3.57 dB, gamma = 2.08)
**.constraintAreaMinX = 0m
**.constraintAreaMinY = 0m
**.constraintAreaMinZ = 0m
**.constraintAreaMaxX = 1000m
**.constraintAreaMaxY = 1000m
**.constraintAreaMaxZ = 0m
**.LoRaMedium.pathLoss.sigma = 3.57
**.LoRaMedium.pathLoss.gamma = 2.08
**.alohaChannelModel = false
LoRaNetworkTest.**.radio.separateTransmissionParts = false
LoRaNetworkTest.**.radio.separateReceptionParts = false
**.ipv4Delayer.config = xmldoc("cloudDelays.xml")
**.radio.radioMediumModule = "LoRaMedium"
**.LoRaMedium.pathLoss.typename = "LoRaLogNormalShadowing"
**.LoRaMedium.pathLoss.d0 = 150m
**.minInterferenceTime = 0s
**.displayAddresses = false

# Sensores IIoT (N = 50 e 100)
**.numberOfNodes = ${numNodes=50, 100}
**.numberOfPacketsToSend = 0
**.loRaNodes[*].**.initFromDisplayString = false
**.loRaNodes[*].**.evaluateADRinNode = true
**.loRaNodes[*].**initialLoRaBW = 125 kHz
**.loRaNodes[*].**initialLoRaCR = 4
**.loRaNodes[*].numApps = 1
**.loRaNodes[*].app[0].typename = "SimpleLoRaApp"

**.loRaNodes[*].LoRaNic.radio.energyConsumer.typename = "LoRaEnergyConsumer"
**.loRaNodes[*].**.energySourceModule = "^.IdealEpEnergyStorage"
**.loRaNodes[*].LoRaNic.radio.energyConsumer.configFile = xmldoc("energyConsumptionParameters.xml")

# Coordenadas reprodutiveis dos 100 sensores IIoT e SF/TP iniciais
"""
for idx, x, y, dist, sf, tp in sensors:
    ini_lora += f"**.loRaNodes[{idx}].**.initialX = {x}m\n"
    ini_lora += f"**.loRaNodes[{idx}].**.initialY = {y}m\n"
    ini_lora += f"**.loRaNodes[{idx}].**initialLoRaSF = {sf}\n"
    ini_lora += f"**.loRaNodes[{idx}].**initialLoRaTP = {tp}dBm\n"

ini_lora += """
# =========================================================================
# EIXO A: Sensibilidade ao Tamanho do Payload e Edge Buffering (Ballerini et al., 2020)
# =========================================================================
[Config Sim2_LoRa_Payload16B]
description = "LoRaWAN - Payload Compacto 16B (Intervalo medio 60s)"
sim-time-limit = 3600s
**.loRaNodes[*].app[0].dataSize = 16B
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config Sim2_LoRa_Payload32B]
description = "LoRaWAN - Payload Baseline 32B (Intervalo medio 60s)"
sim-time-limit = 3600s
**.loRaNodes[*].app[0].dataSize = 32B
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config Sim2_LoRa_Payload64B]
description = "LoRaWAN - Payload Intermediario 64B (Intervalo medio 60s)"
sim-time-limit = 3600s
**.loRaNodes[*].app[0].dataSize = 64B
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config Sim2_LoRa_Payload128B]
description = "LoRaWAN - Payload Lote/Espectro 128B (Intervalo medio 60s)"
sim-time-limit = 3600s
**.loRaNodes[*].app[0].dataSize = 128B
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config Sim2_LoRa_Buffering128B_240s]
description = "LoRaWAN - Edge Buffering (4x32B = 128B a cada 240s, 2h sim, mesma taxa de bytes/min)"
sim-time-limit = 7200s
**.loRaNodes[*].app[0].dataSize = 128B
**.timeToFirstPacket = exponential(240s)
**.timeToNextPacket = exponential(240s)

# =========================================================================
# EIXO B: Severidade do Canal Industrial (Heavy Metallic NLOS / Deep Indoor)
# =========================================================================
[Config Sim2_LoRa_HeavyNLOS_32B]
description = "LoRaWAN - Ambiente Industrial Metalico Severo (sigma=6.0 dB, gamma=2.32, 32B)"
sim-time-limit = 3600s
**.loRaNodes[*].app[0].dataSize = 32B
**.LoRaMedium.pathLoss.sigma = 6.0
**.LoRaMedium.pathLoss.gamma = 2.32
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config Sim2_LoRa_HeavyNLOS_64B]
description = "LoRaWAN - Ambiente Industrial Metalico Severo (sigma=6.0 dB, gamma=2.32, 64B)"
extends = Sim2_LoRa_HeavyNLOS_32B
**.loRaNodes[*].app[0].dataSize = 64B

# =========================================================================
# EIXO C: Mitigacao com Diversidade Espacial (2 Gateways LoRaWAN - Slabicki et al., 2018)
# =========================================================================
[Config Sim2_LoRa_2GW_32B]
description = "LoRaWAN - 2 Gateways Simetricos (300m,500m) e (700m,500m) em Canal Padrao (32B)"
sim-time-limit = 3600s
**.numberOfGateways = 2
**.loRaGW[0].**.initialX = 300.00m
**.loRaGW[0].**.initialY = 500.00m
**.loRaGW[1].**.initialX = 700.00m
**.loRaGW[1].**.initialY = 500.00m
**.loRaGW[1].packetForwarder.indexNumber = 1
**.loRaNodes[*].app[0].dataSize = 32B
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config Sim2_LoRa_2GW_HeavyNLOS_32B]
description = "LoRaWAN - 2 Gateways Simetricos em Canal Metalico Severo (Heavy NLOS, 32B)"
extends = Sim2_LoRa_2GW_32B
**.LoRaMedium.pathLoss.sigma = 6.0
**.LoRaMedium.pathLoss.gamma = 2.32
"""

with open(os.path.join(sim2_lora_dir, "omnetpp.ini"), "w") as f:
    f.write(ini_lora)

print("Generated Simulation 2 omnetpp.ini files for 5G NR and LoRaWAN successfully.")
