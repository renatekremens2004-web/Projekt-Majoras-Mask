#!/bin/sh
set -eu
output=$1
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
"${ZIG:-zig}" -cc1 -triple mips-unknown-unknown -target-cpu mips2 -target-abi o32 \
    -mfloat-abi hard -target-feature -soft-float -target-feature +noabicalls \
    -mrelocation-model static -emit-obj -O2 -ffreestanding -fno-jump-tables \
    -Wno-incompatible-pointer-types-discards-qualifiers -o "$output" -x c "$script_dir/quest_actor.c"
