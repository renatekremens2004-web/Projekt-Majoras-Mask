#!/usr/bin/env bash
set -eu
layton_asset_root=${1:?Usage: compile.sh ASSET_DIRECTORY}
layton_here=$(cd -- "$(dirname -- "$0")" && pwd)
layton_zig=${LAYTON_ZIG:-zig}
mkdir -p -- "$layton_asset_root"
for layton_unit in actor book; do
 "$layton_zig" -cc1 -triple mips-unknown-unknown -target-cpu mips2 \
  -target-abi o32 -mfloat-abi hard -target-feature -soft-float \
  -target-feature +noabicalls -mrelocation-model static -emit-obj -O2 \
  -ffreestanding -fno-jump-tables \
  -Wno-incompatible-pointer-types-discards-qualifiers \
  -o "$layton_asset_root/$layton_unit.o" -x c "$layton_here/$layton_unit.c"
done
