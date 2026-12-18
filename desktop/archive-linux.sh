#!/bin/sh
set -eu
cd "$(dirname "$0")"
app=$1
install -m 755 src-tauri/target/release/rivet-desktop "$app/"
"$app/runtime/bin/python3" -I -m compileall -q -s "$app/runtime" -p runtime "$app/runtime/lib"
tar -C "$(dirname "$app")" -cf - rivet | gzip -1 > dist-linux/Rivet-linux-x86_64.tar.gz
gzip -t dist-linux/Rivet-linux-x86_64.tar.gz
