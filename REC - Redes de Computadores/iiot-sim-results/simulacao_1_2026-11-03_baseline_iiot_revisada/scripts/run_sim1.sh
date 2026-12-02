#!/usr/bin/env bash
# Reexecucao completa da Simulacao 1 (revisada) no WSL2 com opp_env.
# Ver REEXECUCAO.md para pre-requisitos e verificacoes.
#
# Uso (dentro do WSL, na maquina com os workspaces):
#   bash run_sim1.sh               # tudo: gerar configs, simular, analisar, plotar
#   JOBS=8 bash run_sim1.sh        # numero de simulacoes em paralelo (padrao: 4)
#   ETAPA=analise bash run_sim1.sh # so refaz a analise/figuras com resultados ja existentes
set -euo pipefail

# --------------------------------------------------------------------------
# Caminhos (ajuste se a outra maquina usar outro layout)
# --------------------------------------------------------------------------
BASE="${BASE:-$HOME/iiot-sim}"
WS_5G="$BASE/workspace-5g"
WS_LORA="$BASE/workspace-lorawan"
SIMU5G_DIR="$WS_5G/simu5g-1.8.0"
INET5G_DIR="$WS_5G/inet-4.7.0"
FLORA_DIR="$WS_LORA/flora-1.3.2"
INETLORA_DIR="$WS_LORA/inet-4.6.0"
SIM5G="$SIMU5G_DIR/simulations/nr/iiot_5g"
SIMLORA="$FLORA_DIR/simulations/iiot_lorawan"
RESDIR="results_revisada"          # pasta nova: nao sobrescreve os resultados de 03/11/2026
JOBS="${JOBS:-4}"
ETAPA="${ETAPA:-tudo}"

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PASTA_SIM="$(dirname "$AQUI")"

[ -f "$HOME/.nix-profile/etc/profile.d/nix.sh" ] && source "$HOME/.nix-profile/etc/profile.d/nix.sh"
[ -f "$HOME/.venv/bin/activate" ] && source "$HOME/.venv/bin/activate"

copiar_se_faltar() {   # copiar_se_faltar <destino> <origem1> [origem2...]
  local dst="$1"; shift
  [ -f "$dst" ] && return 0
  for src in "$@"; do
    if [ -f "$src" ]; then cp "$src" "$dst"; echo "  copiado: $src -> $dst"; return 0; fi
  done
  echo "ERRO: $dst nao existe e nenhuma origem foi encontrada ($*)" >&2; exit 1
}

if [ "$ETAPA" = "tudo" ]; then
  echo "=== [1/5] Gerando configuracoes ==="
  mkdir -p "$SIM5G" "$SIMLORA"
  python3 "$AQUI/generate_configs.py" --simu5g-dir "$SIM5G" --flora-dir "$SIMLORA"

  echo "=== [2/5] Conferindo arquivos auxiliares ==="
  copiar_se_faltar "$SIM5G/demo.xml" "$SIMU5G_DIR/simulations/nr/standalone/demo.xml"
  copiar_se_faltar "$SIMLORA/cloudDelays.xml" "$FLORA_DIR/simulations/cloudDelays.xml"
  copiar_se_faltar "$SIMLORA/energyConsumptionParameters.xml" "$FLORA_DIR/simulations/energyConsumptionParameters.xml"

  echo "=== [3/5] Simu5G 1.8.0: 2 configs x 4 densidades x 5 repeticoes = 40 execucoes ==="
  cd "$WS_5G"
  opp_env run simu5g-1.8.0 -c "
    set -e
    cd '$SIM5G'
    CMD=\"opp_run -l '$SIMU5G_DIR/src/simu5g' -l '$INET5G_DIR/src/INET' -n '$SIMU5G_DIR/simulations:$SIMU5G_DIR/src:$INET5G_DIR/src' -u Cmdenv --result-dir=$RESDIR omnetpp.ini\"
    for cfg in IIoT_5G_100ms IIoT_5G_1s; do
      echo \"--> \$cfg\"
      if command -v opp_runall >/dev/null; then eval opp_runall -j$JOBS \$CMD -c \$cfg
      else eval \$CMD -c \$cfg; fi
    done
  "

  echo "=== [4/5] FLoRa 1.3.2: 2 configs x 4 densidades x 5 repeticoes = 40 execucoes ==="
  cd "$WS_LORA"
  opp_env run flora-1.3.2 -c "
    set -e
    cd '$SIMLORA'
    CMD=\"opp_run -l '$FLORA_DIR/src/flora' -l '$INETLORA_DIR/src/INET' -n '..:$FLORA_DIR/src:$INETLORA_DIR/src' -u Cmdenv --result-dir=$RESDIR omnetpp.ini\"
    for cfg in IIoT_LoRa_60s IIoT_LoRa_300s; do
      echo \"--> \$cfg\"
      if command -v opp_runall >/dev/null; then eval opp_runall -j$JOBS \$CMD -c \$cfg
      else eval \$CMD -c \$cfg; fi
    done
  "
fi

echo "=== [5/5] Analise e figuras ==="
python3 "$AQUI/parse_results.py" --sca-5g "$SIM5G/$RESDIR" --sca-lora "$SIMLORA/$RESDIR" --out "$PASTA_SIM/resultados"
python3 "$AQUI/plot_figures.py"
echo "=== Concluido. Atualize os numeros do relatorio com resultados/*.csv (ver REEXECUCAO.md, passo 5). ==="
