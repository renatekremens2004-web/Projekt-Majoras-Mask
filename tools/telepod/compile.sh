#!/bin/sh
set -eu
cd "$(dirname "$0")"
"${ZIG:-/workspace/scratch/morpheel/boss/pkg/zig-x86_64-linux-0.14.1/zig}" -cc1 -triple mips-unknown-unknown -target-cpu mips2 -target-abi o32 -mfloat-abi hard -target-feature -soft-float -target-feature +noabicalls -mrelocation-model static -emit-obj -O2 -ffreestanding -fno-jump-tables -Wno-incompatible-pointer-types-discards-qualifiers -o actor.o -x c actor.c
