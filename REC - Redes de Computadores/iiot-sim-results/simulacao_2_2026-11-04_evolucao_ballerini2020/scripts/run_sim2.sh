#!/usr/bin/env bash
set -e

source ~/.nix-profile/etc/profile.d/nix.sh
source ~/.venv/bin/activate

python3 /home/opp_env/iiot-sim/generate_configs_sim2.py
cp /home/opp_env/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g/demo.xml /home/opp_env/iiot-sim/workspace-5g/simu5g-1.8.0/simulations/nr/iiot_5g_sim2/
cp /home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan/cloudDelays.xml /home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan_sim2/
cp /home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan/energyConsumptionParameters.xml /home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2/simulations/iiot_lorawan_sim2/

echo "=== [1/3] Running Simu5G 1.8.0 Simulation 2 (14 scenarios) ==="
cd /home/opp_env/iiot-sim/workspace-5g
opp_env run simu5g-1.8.0 -c '
set -e
SIMU5G_DIR="/home/opp_env/iiot-sim/workspace-5g/simu5g-1.8.0"
INET_DIR="/home/opp_env/iiot-sim/workspace-5g/inet-4.7.0"
cd "$SIMU5G_DIR/simulations/nr/iiot_5g_sim2"
mkdir -p results
for cfg in Sim2_5G_Payload16B Sim2_5G_Payload32B Sim2_5G_Payload64B Sim2_5G_Payload128B Sim2_5G_Buffering128B_400ms Sim2_5G_HeavyNLOS_32B Sim2_5G_HeavyNLOS_64B; do
  echo "--> Running 5G config: $cfg"
  opp_run -l "$SIMU5G_DIR/src/simu5g" -l "$INET_DIR/src/INET" -n "$SIMU5G_DIR/simulations:$SIMU5G_DIR/src:$INET_DIR/src" -u Cmdenv -c "$cfg" -r 0 omnetpp.ini >/dev/null &
  opp_run -l "$SIMU5G_DIR/src/simu5g" -l "$INET_DIR/src/INET" -n "$SIMU5G_DIR/simulations:$SIMU5G_DIR/src:$INET_DIR/src" -u Cmdenv -c "$cfg" -r 1 omnetpp.ini >/dev/null &
  wait
done
'

echo "=== [2/3] Running FLoRa 1.3.2 Simulation 2 (18 scenarios) ==="
cd /home/opp_env/iiot-sim/workspace-lorawan
opp_env run flora-1.3.2 -c '
set -e
FLORA_DIR="/home/opp_env/iiot-sim/workspace-lorawan/flora-1.3.2"
INET_DIR="/home/opp_env/iiot-sim/workspace-lorawan/inet-4.6.0"
cd "$FLORA_DIR/simulations/iiot_lorawan_sim2"
mkdir -p results
for cfg in Sim2_LoRa_Payload16B Sim2_LoRa_Payload32B Sim2_LoRa_Payload64B Sim2_LoRa_Payload128B Sim2_LoRa_Buffering128B_240s Sim2_LoRa_HeavyNLOS_32B Sim2_LoRa_HeavyNLOS_64B Sim2_LoRa_2GW_32B Sim2_LoRa_2GW_HeavyNLOS_32B; do
  echo "--> Running LoRaWAN config: $cfg"
  opp_run -l "$FLORA_DIR/src/flora" -l "$INET_DIR/src/INET" -n "..:$FLORA_DIR/src:$INET_DIR/src" -u Cmdenv -c "$cfg" -r 0 omnetpp.ini >/dev/null &
  opp_run -l "$FLORA_DIR/src/flora" -l "$INET_DIR/src/INET" -n "..:$FLORA_DIR/src:$INET_DIR/src" -u Cmdenv -c "$cfg" -r 1 omnetpp.ini >/dev/null &
  wait
done
'

echo "=== [3/3] Analyzing Results & Generating 300 DPI Plots ==="
python3 /home/opp_env/iiot-sim/analyze_and_plot_sim2.py
echo "=== ALL DONE ==="
