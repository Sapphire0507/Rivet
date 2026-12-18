#!/bin/sh
set -eu
cd "$(dirname "$0")"
target="$HOME/.local/opt/rivet"
menu="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
desk=$(xdg-user-dir DESKTOP)
entry=dev.rivet.workbench.desktop
workspace="${1:-$HOME/Rivet Projects}"
test -x ./rivet-desktop
test -x ./runtime/bin/python3
mkdir -p "$HOME/.local/opt" "$menu" "$desk" "$workspace"
if [ -e "$target" ]; then
    echo "Already installed at $target" >&2
    exit 1
fi
mkdir "$target"
cp -a runtime rivet-desktop rivet.png "$target/"
cat > "$target/$entry" <<EOF
[Desktop Entry]
Type=Application
Name=Rivet
GenericName=Coding Assistant
Comment=Plan, edit and review code with Rivet
Exec="$target/rivet-desktop"
Path=$workspace
Icon=$target/rivet.png
Terminal=false
Categories=Development;IDE;
Keywords=Code;AI;Ollama;Agent;
StartupWMClass=rivet-desktop
EOF
desktop-file-validate "$target/$entry"
install -m 644 "$target/$entry" "$menu/$entry"
install -m 755 "$target/$entry" "$desk/$entry"
if command -v kbuildsycoca6 >/dev/null; then kbuildsycoca6; fi
