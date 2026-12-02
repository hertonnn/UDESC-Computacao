import math
import random
import os

random.seed(42)

# Generate 100 reproducible industrial sensor positions in 1000m x 1000m plant
# Gateway / gNodeB at center (500m, 500m)
GW_X, GW_Y = 500.0, 500.0
sensors = []
for i in range(100):
    # Distribute sensors across concentric zones (50m to 480m radius) inside 1000x1000m
    r = 40.0 + 440.0 * math.sqrt((i + 0.5) / 100.0)
    theta = (i * 2.399963229728653) + random.uniform(-0.1, 0.1)  # golden angle spiral + jitter
    x = round(GW_X + r * math.cos(theta), 2)
    y = round(GW_Y + r * math.sin(theta), 2)
    dist = round(math.hypot(x - GW_X, y - GW_Y), 2)
    # Initial LoRa SF based on distance to gateway (before ADR)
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

os.makedirs(os.path.expanduser("~/iiot-sim/results"), exist_ok=True)
with open(os.path.expanduser("~/iiot-sim/results/sensor_positions.csv"), "w") as f:
    f.write("sensor_id,x_m,y_m,distance_m,initial_sf,initial_tp_dbm\n")
    for s in sensors:
        f.write(f"{s[0]},{s[1]},{s[2]},{s[3]},{s[4]},{s[5]}\n")

# 1. Generate Simu5G omnetpp.ini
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

# Industrial plant area (1000m x 1000m)
**.mobility.constraintAreaMinX = 0m
**.mobility.constraintAreaMinY = 0m
**.mobility.constraintAreaMinZ = 0m
**.mobility.constraintAreaMaxX = 1000m
**.mobility.constraintAreaMaxY = 1000m
**.mobility.constraintAreaMaxZ = 0m
**.mobility.initFromDisplayString = false
**.mobility.typename = "StationaryMobility"

# 5G NR Standalone Radio Parameters (Private 5G Industrial Band, 50 RBs)
**.numBands = 50
**.ueTxPower = 23dBm
**.eNodeBTxPower = 40dBm
**.targetBler = 0.01
**.blerShift = 5

*.configurator.config = xmldoc("./demo.xml")

# gNodeB at center of the industrial plant (500m, 500m)
*.gnb.mobility.initialX = 500m
*.gnb.mobility.initialY = 500m

# Connect all NR UEs to gNodeB (macNodeId 1)
*.numUe = ${numUEs=10, 25, 50, 100}
*.ue[*].servingNodeId = 0
*.ue[*].nrServingNodeId = 1

# Application setup: UdpBasicApp (UE sensor) -> UdpSink (5G Core Server)
*.ue[*].numApps = 1
*.ue[*].app[0].typename = "UdpBasicApp"
*.ue[*].app[0].destAddresses = "server"
*.ue[*].app[0].destPort = 5000
*.ue[*].app[0].messageLength = 32B
*.ue[*].app[0].startTime = uniform(0.1s, 1.0s)

*.server.numApps = 1
*.server.app[0].typename = "UdpSink"
*.server.app[0].localPort = 5000

# Reproducible IIoT sensor coordinates
"""
for idx, x, y, dist, sf, tp in sensors:
    ini_5g += f"*.ue[{idx}].mobility.initialX = {x}m\n"
    ini_5g += f"*.ue[{idx}].mobility.initialY = {y}m\n"

ini_5g += """
[Config IIoT_5G_100ms]
description = "5G NR Private IIoT - High Frequency Telemetry (32B every 100ms)"
*.ue[*].app[0].sendInterval = 0.1s

[Config IIoT_5G_1s]
description = "5G NR Private IIoT - Periodic Telemetry (32B every 1s)"
*.ue[*].app[0].sendInterval = 1.0s
"""

with open(os.path.expanduser("~/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g/omnetpp.ini"), "w") as f:
    f.write(ini_5g)

# 2. Generate FLoRa omnetpp.ini
ini_lora = """[General]
network = flora.simulations.LoRaNetworkTest
sim-time-limit = 3600s
simtime-resolution = -11
seed-set = ${repetition}
repeat = 1
**.vector-recording = false

output-scalar-file = ${resultdir}/${configname}-N${numNodes}-rep${repetition}.sca
output-vector-file = ${resultdir}/${configname}-N${numNodes}-rep${repetition}.vec

**.maxTransmissionDuration = 4s
**.energyDetection = -110dBm
rng-class = "cMersenneTwister"

# Gateway & Network Server (with ADR enabled)
**.numberOfGateways = 1
**.loRaGW[0].**.initialX = 500.00m
**.loRaGW[0].**.initialY = 500.00m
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

# Industrial plant area (1000m x 1000m)
**.constraintAreaMinX = 0m
**.constraintAreaMinY = 0m
**.constraintAreaMinZ = 0m
**.constraintAreaMaxX = 1000m
**.constraintAreaMaxY = 1000m
**.constraintAreaMaxZ = 0m
**.sigma = 3.57
**.alohaChannelModel = false
LoRaNetworkTest.**.radio.separateTransmissionParts = false
LoRaNetworkTest.**.radio.separateReceptionParts = false
**.ipv4Delayer.config = xmldoc("../cloudDelays.xml")
**.radio.radioMediumModule = "LoRaMedium"
**.LoRaMedium.pathLossType = "LoRaLogNormalShadowing"
**.minInterferenceTime = 0s
**.displayAddresses = false

# IIoT Sensor Nodes (32B payload, ADR enabled, energy consumer configured)
**.numberOfNodes = ${numNodes=10, 25, 50, 100}
**.numberOfPacketsToSend = 0
**.loRaNodes[*].**.initFromDisplayString = false
**.loRaNodes[*].**.evaluateADRinNode = true
**.loRaNodes[*].**initialLoRaBW = 125 kHz
**.loRaNodes[*].**initialLoRaCR = 4
**.loRaNodes[*].numApps = 1
**.loRaNodes[*].app[0].typename = "SimpleLoRaApp"
**.loRaNodes[*].app[0].dataSize = 32B

**.loRaNodes[*].LoRaNic.radio.energyConsumer.typename = "LoRaEnergyConsumer"
**.loRaNodes[*].**.energySourceModule = "^.IdealEpEnergyStorage"
**.loRaNodes[*].LoRaNic.radio.energyConsumer.configFile = xmldoc("../energyConsumptionParameters.xml")

# Reproducible IIoT sensor coordinates & initial SF/TP
"""
for idx, x, y, dist, sf, tp in sensors:
    ini_lora += f"**.loRaNodes[{idx}].**.initialX = {x}m\n"
    ini_lora += f"**.loRaNodes[{idx}].**.initialY = {y}m\n"
    ini_lora += f"**.loRaNodes[{idx}].**initialLoRaSF = {sf}\n"
    ini_lora += f"**.loRaNodes[{idx}].**initialLoRaTP = {tp}dBm\n"

ini_lora += """
[Config IIoT_LoRa_60s]
description = "LoRaWAN IIoT - Intensive Telemetry (32B, mean interval 60s)"
sim-time-limit = 3600s
**.timeToFirstPacket = exponential(60s)
**.timeToNextPacket = exponential(60s)

[Config IIoT_LoRa_300s]
description = "LoRaWAN IIoT - Standard Telemetry (32B, mean interval 300s)"
sim-time-limit = 7200s
**.timeToFirstPacket = exponential(300s)
**.timeToNextPacket = exponential(300s)
"""

with open(os.path.expanduser("~/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan/omnetpp.ini"), "w") as f:
    f.write(ini_lora)

print("Generated sensor_positions.csv, 5G omnetpp.ini, and LoRaWAN omnetpp.ini successfully.")
