#!/usr/bin/env bash
set -euo pipefail

# macOS / Linux 本地构建与测试脚本
# 用法：
#   ./tools/build-posix.sh all    # 编译主程序与全部测试并运行全部测试（默认）
#   ./tools/build-posix.sh app    # 仅编译桌面主程序
#   ./tools/build-posix.sh test   # 仅编译并运行 SafetyTests / OptimizeTests / PlatformTests / PosixEngineTests
# 可选环境变量：ZAN_SDK, ZAN_PKG_DIR, ZANC, OPT_LEVEL (默认 -O0)

MODE="${1:-all}"
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

ZAN_SDK="${ZAN_SDK:-$HOME/Desktop/zan-lang}"
if [ ! -d "$ZAN_SDK" ] && [ -d "/Users/qq/Desktop/zan-lang" ]; then
    ZAN_SDK="/Users/qq/Desktop/zan-lang"
fi

if [ -n "${ZAN_PKG_DIR:-}" ]; then
    PKG_DIR="$ZAN_PKG_DIR"
elif [ -d "$ZAN_SDK/../zan-packages-split" ]; then
    PKG_DIR="$(cd "$ZAN_SDK/../zan-packages-split" && pwd)"
else
    PKG_DIR="$ZAN_SDK/packages"
fi

if [ -n "${ZANC:-}" ]; then
    COMPILER="$ZANC"
elif [ -x "$ZAN_SDK/build/zanc2" ]; then
    COMPILER="$ZAN_SDK/build/zanc2"
else
    COMPILER="$ZAN_SDK/build/zanc"
fi

if [ ! -x "$COMPILER" ]; then
    echo "错误：未找到 Zan 编译器：$COMPILER（请设置 ZAN_SDK 或 ZANC）" >&2
    exit 1
fi

# macOS Homebrew LLVM 工具链自动补全
if [ "$(uname -s)" = "Darwin" ]; then
    for llvm_dir in "$HOME/.homebrew/opt/llvm" "/Users/qq/.homebrew/opt/llvm" "/opt/homebrew/opt/llvm" "/usr/local/opt/llvm"; do
        if [ -d "$llvm_dir/bin" ]; then
            export PATH="$llvm_dir/bin:$PATH"
            export DYLD_LIBRARY_PATH="$llvm_dir/lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
            break
        fi
    done
fi

OPT_LEVEL="${OPT_LEVEL:--O0}"
OUT_DIR="$ROOT_DIR/build/local"
mkdir -p "$OUT_DIR"

COMMON_FLAGS=(
    --auto-stdlib
    --pkg-dir "$PKG_DIR"
    --embed "rules/knowledge.json=rules/knowledge.json"
    --strict-null
    --strict-sendable
    "$OPT_LEVEL"
)

build_app() {
    echo "=== 编译 DiskButler 桌面程序 ==="
    "$COMPILER" src \
        "${COMMON_FLAGS[@]}" \
        --embed "src/DiskButler.html=src/DiskButler.html" \
        --embed "assets=assets" \
        -o "$OUT_DIR/DiskButler"
    ls -lh "$OUT_DIR/DiskButler"
}

run_tests() {
    echo "=== 编译测试套件 ==="
    for suite in SafetyTests OptimizeTests PlatformTests PosixEngineTests; do
        "$COMPILER" "tests/${suite}.zan" src/Models src/Platform src/Engine \
            "${COMMON_FLAGS[@]}" \
            -o "$OUT_DIR/${suite}"
    done

    echo "=== 运行 SafetyTests ==="
    "$OUT_DIR/SafetyTests"

    echo "=== 运行 OptimizeTests ==="
    local fixture="/tmp/diskbutler-optimize-fixture"
    rm -rf "$fixture"
    HOME="$fixture" DISKBUTLER_EMPTY_TEST_HOME="$fixture" "$OUT_DIR/OptimizeTests"
    rm -rf "$fixture"

    echo "=== 运行 PlatformTests ==="
    "$OUT_DIR/PlatformTests"

    echo "=== 运行 PosixEngineTests ==="
    "$OUT_DIR/PosixEngineTests"

    if [ -x "$OUT_DIR/DiskButler" ]; then
        echo "=== 运行 GUI 离屏冒烟测试 ==="
        DISKBUTLER_OFFSCREEN_SMOKE=1 "$OUT_DIR/DiskButler"
    fi
}

case "$MODE" in
    app)
        build_app
        ;;
    test)
        run_tests
        ;;
    all)
        build_app
        run_tests
        ;;
    *)
        echo "用法: $0 [all|app|test]" >&2
        exit 2
        ;;
esac
