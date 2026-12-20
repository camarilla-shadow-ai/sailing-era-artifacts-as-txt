#!/usr/bin/env bash
# Start the JP live client (GV Online, Japan) on Linux: GE-Proton + DXVK on the NVIDIA GPU, Japanese
# locale, own Wine prefix. Only the JP client connects (EU and KR clients use nProtection).
#   run-jp-client.sh                  start the launcher (press the first button to play)
#   run-jp-client.sh --import FILE    import a .reg file into the JP prefix (first setup)
#   DXVK_HUD=0 run-jp-client.sh       hide the GPU/FPS overlay
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$(readlink -f -- "${BASH_SOURCE[0]}")")/../.." && pwd)"
P="${UWO_PROTON_DIR:-$HOME/.local/share/uwo-proton}"
G="${UWO_JP_GAME_DIR:-$ROOT/../sailing-era-artifacts-as-txt.archieves/resources.game.uwo.jp}"
for f in "$P/GE-Proton11-14/proton" "$P/umu/umu/umu-run" "$G/GVOnline.exe"; do
    [[ -f "$f" ]] || { echo "missing: $f" >&2; exit 1; }
done
export PROTONPATH="$P/GE-Proton11-14" WINEPREFIX="$P/prefix-jp"
export GAMEID=umu-default PROTON_USE_WOW64=1 UMU_RUNTIME_UPDATE=0
export WINEDEBUG=-all DXVK_LOG_LEVEL=none PROTON_LOG=0 DXVK_HUD="${DXVK_HUD:-fps,devinfo}"
export LANG=ja_JP.UTF-8 LC_ALL=ja_JP.UTF-8 TZ=Asia/Tokyo
export LD_LIBRARY_PATH="$P/nvidia/amd64/usr/lib/x86_64-linux-gnu:$P/nvidia/i386/usr/lib/i386-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
cd "$G"
if [[ "${1:-}" == "--import" ]]; then exec "$P/umu/umu/umu-run" regedit /S "$(readlink -f "$2")"; fi
exec "$P/umu/umu/umu-run" "$G/GVOnline.exe" "$@"
