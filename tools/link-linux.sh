#!/usr/bin/env bash
# 在项目根目录执行。Linux 桌面后端需要 glibc 的动态库加载功能。
set -eu
rt=${1:?Supply the Zan SDK build/rt_cache/linux-x64 directory}
obj=${2:-build/local/DiskButler-linux.o}
out=${3:-build/local/linux-x64}
mkdir -p "$out/fonts"
# Build on the native filesystem so the linker does not page back and forth over WSL mounts.
binary=$(mktemp)
trap 'unlink "$binary"' EXIT
g++ -no-pie -Wl,--gc-sections ${DISKBUTLER_STRIP:+-s} -o "$binary" "$obj" \
    "$rt"/{zanc2_zanrt_core,zan_inflate,zanrt_file,zanrt_io_mt,zanrt_mem,zanrt_sync}.o \
    "$rt"/{libzantimer,libzancrash,libzancrypto}.a -lpthread -ldl -lm
install -m 755 "$binary" "$out/DiskButler"
cp packaging/linux/fonts/DiskButlerSansSC-Regular.ttf packaging/linux/fonts/OFL.txt "$out/fonts/"
