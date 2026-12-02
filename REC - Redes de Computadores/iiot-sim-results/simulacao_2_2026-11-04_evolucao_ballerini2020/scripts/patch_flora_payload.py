#!/usr/bin/env python3
"""
Enhances FLoRa 1.3.2 (LoRaTransmitter.cc) so that Uplink Time-on-Air (ToA)
is computed dynamically from the actual OMNeT++ packet byte length
(SimpleLoRaApp dataSize + 13B LoRaWAN header) and applies Low Data Rate
Optimization (DE=1 for SF11/SF12) per Semtech SX1272/76 specification,
enabling accurate payload sensitivity & buffering evaluation (Ballerini et al., 2020).
"""
import shutil

path = "/home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2/src/LoRaPhy/LoRaTransmitter.cc"
bak = path + ".bak"

with open(path, "r", encoding="utf-8") as f:
    content = f.read()

old_block = """    int payloadBytes = 0;
    if(iAmGateway) payloadBytes = 15;
    else payloadBytes = 20;
    int payloadSymbNb = 8;
    payloadSymbNb += std::ceil((8*payloadBytes - 4*frame->getSpreadFactor() + 28 + 16 - 20*0)/(4*(frame->getSpreadFactor()-2*0)))*(frame->getCodeRendundance() + 4);
    if(payloadSymbNb < 8) payloadSymbNb = 8;"""

new_block = """    int payloadBytes = 0;
    if(iAmGateway) payloadBytes = 15;
    else payloadBytes = std::max(15, (int)macFrame->getByteLength() + 2);
    int sf = frame->getSpreadFactor();
    int de = (sf >= 11) ? 1 : 0;
    int payloadSymbNb = 8;
    double num = 8.0 * payloadBytes - 4.0 * sf + 28.0 + 16.0;
    double den = 4.0 * (sf - 2.0 * de);
    payloadSymbNb += std::max(0, (int)(std::ceil(num / den) * (frame->getCodeRendundance() + 4)));"""

if old_block in content:
    shutil.copyfile(path, bak)
    content = content.replace(old_block, new_block, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Patched LoRaTransmitter.cc successfully.")
elif new_block in content:
    print("LoRaTransmitter.cc is already patched.")
else:
    raise RuntimeError("Unexpected content in LoRaTransmitter.cc")
