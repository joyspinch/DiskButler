#!/usr/bin/env bash
set -euo pipefail

# macOS / Linux 本地构建、测试与跨平台发布脚本
# 用法：
#   ./tools/build-posix.sh all          # 编译本机程序与全部测试并运行（默认，测试产物放 build/local/tests/）
#   ./tools/build-posix.sh app          # 仅编译本机开发版桌面主程序（build/local/DiskButler）
#   ./tools/build-posix.sh test         # 仅编译并运行 4 套单元测试（build/local/tests/）与 GUI 离屏冒烟
#   ./tools/build-posix.sh release      # 编译本机发布版（macOS 生成带图标的 DiskButler.app，Linux 生成单文件 DiskButler）
#   ./tools/build-posix.sh release-win  # 交叉编译 Windows x64 单文件发布版（build/desktop/win-x64/DiskButler.exe）
#   ./tools/build-posix.sh release-all  # 同时编译本机发布版 + Windows x64 交叉发布版
# 可选环境变量：ZAN_SDK, ZAN_PKG_DIR, ZANC, OPT_LEVEL (默认 -O0，release 模式固定 -Oz --strip)

MODE="${1:-all}"
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

ZAN_SDK="${ZAN_SDK:-$HOME/Desktop/zan-lang}"
if [ ! -d "$ZAN_SDK" ] && [ -d "/Users/qq/Desktop/zan-lang" ]; then
    ZAN_SDK="/Users/qq/Desktop/zan-lang"
fi

if [ -n "${ZAN_PKG_DIR:-}" ]; then
    PKG_DIR="$ZAN_PKG_DIR"
elif [ -d "$ZAN_SDK/packages" ]; then
    PKG_DIR="$ZAN_SDK/packages"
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

# macOS Homebrew LLVM 与 lld 工具链自动补全（支持跨平台交叉链接）
if [ "$(uname -s)" = "Darwin" ]; then
    for extra_bin in \
        "$HOME/.homebrew/opt/llvm/bin" "/Users/qq/.homebrew/opt/llvm/bin" "/opt/homebrew/opt/llvm/bin" "/usr/local/opt/llvm/bin" \
        "$HOME/.homebrew/opt/lld/bin" "/Users/qq/.homebrew/opt/lld/bin" "/opt/homebrew/opt/lld/bin" \
        "$HOME/.homebrew/bin" "/Users/qq/.homebrew/bin" "/opt/homebrew/bin"; do
        if [ -d "$extra_bin" ]; then
            export PATH="$extra_bin:$PATH"
        fi
    done
    for llvm_lib in "$HOME/.homebrew/opt/llvm/lib" "/Users/qq/.homebrew/opt/llvm/lib" "/opt/homebrew/opt/llvm/lib" "/usr/local/opt/llvm/lib"; do
        if [ -d "$llvm_lib" ]; then
            export DYLD_LIBRARY_PATH="$llvm_lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
            break
        fi
    done
fi

host_target() {
    local os arch
    os="$(uname -s)"
    arch="$(uname -m)"
    if [ "$os" = "Darwin" ]; then
        if [ "$arch" = "arm64" ]; then echo "macos-arm64"; else echo "macos-x64"; fi
    else
        if [ "$arch" = "aarch64" ] || [ "$arch" = "arm64" ]; then echo "linux-arm64"; else echo "linux-x64"; fi
    fi
}

OPT_LEVEL="${OPT_LEVEL:--O0}"
OUT_DIR="$ROOT_DIR/build/local"
TEST_DIR="$OUT_DIR/tests"
mkdir -p "$OUT_DIR" "$TEST_DIR"

COMMON_FLAGS=(
    --auto-stdlib
    --pkg-dir "$PKG_DIR"
    --embed "rules/knowledge.json=rules/knowledge.json"
    --strict-null
    --strict-sendable
)

APP_EMBEDS=(
    --embed "src/DiskButler.html=src/DiskButler.html"
    --embed "assets=assets"
)

build_app() {
    echo "=== 编译 DiskButler 本机开发版（$OPT_LEVEL） ==="
    "$COMPILER" src \
        "${COMMON_FLAGS[@]}" \
        "${APP_EMBEDS[@]}" \
        "$OPT_LEVEL" \
        -o "$OUT_DIR/DiskButler"
    ls -lh "$OUT_DIR/DiskButler"
}

build_release_native() {
    local target rel_dir
    target="$(host_target)"
    rel_dir="$ROOT_DIR/build/desktop/$target"
    mkdir -p "$rel_dir"
    echo "=== 编译 DiskButler 本机发布版（$target，-Oz --strip） ==="
    if [ "$(uname -s)" = "Darwin" ]; then
        local app_dir="$rel_dir/DiskButler.app"
        rm -rf "$app_dir" "$rel_dir/DiskButler"
        mkdir -p "$app_dir/Contents/MacOS" "$app_dir/Contents/Resources"
        "$COMPILER" src \
            "${COMMON_FLAGS[@]}" \
            "${APP_EMBEDS[@]}" \
            -Oz --strip \
            -o "$app_dir/Contents/MacOS/DiskButler"
        chmod +x "$app_dir/Contents/MacOS/DiskButler"
        if [ -f "$ROOT_DIR/packaging/icons/DiskButler.icns" ]; then
            cp "$ROOT_DIR/packaging/icons/DiskButler.icns" "$app_dir/Contents/Resources/DiskButler.icns"
        fi
        cat > "$app_dir/Contents/Info.plist" << 'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>DiskButler</string>
    <key>CFBundleDisplayName</key>
    <string>磁盘管家</string>
    <key>CFBundleIdentifier</key>
    <string>com.diskbutler.app</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleExecutable</key>
    <string>DiskButler</string>
    <key>CFBundleIconFile</key>
    <string>DiskButler</string>
    <key>LSMinimumSystemVersion</key>
    <string>12.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
PLIST
        if command -v codesign >/dev/null 2>&1; then
            codesign --force --deep --sign - "$app_dir" >/dev/null 2>&1 || true
        fi
        touch "$app_dir"
        du -sh "$app_dir"
        ls -lh "$app_dir/Contents/MacOS/DiskButler" "$app_dir/Contents/Resources/DiskButler.icns"
    else
        "$COMPILER" src \
            "${COMMON_FLAGS[@]}" \
            "${APP_EMBEDS[@]}" \
            -Oz --strip \
            -o "$rel_dir/DiskButler"
        ls -lh "$rel_dir/DiskButler"
    fi
}

build_release_win() {
    local rel_dir="$ROOT_DIR/build/desktop/win-x64"
    local crt_obj="$OUT_DIR/win-x64-crt.obj"
    mkdir -p "$rel_dir" "$OUT_DIR"
    echo "=== 交叉编译 DiskButler Windows x64 发布版（--target win-x64 -Oz --strip） ==="
    clang --target=x86_64-pc-windows-msvc -c "$ROOT_DIR/tools/win-x64-crt.S" -o "$crt_obj"
    "$COMPILER" src \
        "${COMMON_FLAGS[@]}" \
        "${APP_EMBEDS[@]}" \
        --target win-x64 \
        -Oz --strip \
        --link-obj "$crt_obj" \
        --subsystem windows \
        --icon "$ROOT_DIR/packaging/icons/DiskButler.ico" \
        -o "$rel_dir/DiskButler.exe"
    rm -f "$crt_obj"
    ls -lh "$rel_dir/DiskButler.exe"
}

run_tests() {
    echo "=== 编译测试套件（输出至 build/local/tests/） ==="
    for suite in SafetyTests OptimizeTests PlatformTests PosixEngineTests; do
        "$COMPILER" "tests/${suite}.zan" src/Models src/Platform src/Engine \
            "${COMMON_FLAGS[@]}" \
            "$OPT_LEVEL" \
            -o "$TEST_DIR/${suite}"
    done

    echo "=== 运行 SafetyTests ==="
    "$TEST_DIR/SafetyTests"

    echo "=== 运行 OptimizeTests ==="
    local fixture="/tmp/diskbutler-optimize-fixture"
    rm -rf "$fixture"
    HOME="$fixture" DISKBUTLER_EMPTY_TEST_HOME="$fixture" "$TEST_DIR/OptimizeTests"
    rm -rf "$fixture"

    echo "=== 运行 PlatformTests ==="
    "$TEST_DIR/PlatformTests"

    echo "=== 运行 PosixEngineTests ==="
    "$TEST_DIR/PosixEngineTests"

    local smoke_bin=""
    if [ -x "$OUT_DIR/DiskButler" ]; then
        smoke_bin="$OUT_DIR/DiskButler"
    elif [ -x "$ROOT_DIR/build/desktop/$(host_target)/DiskButler.app/Contents/MacOS/DiskButler" ]; then
        smoke_bin="$ROOT_DIR/build/desktop/$(host_target)/DiskButler.app/Contents/MacOS/DiskButler"
    elif [ -x "$ROOT_DIR/build/desktop/$(host_target)/DiskButler" ]; then
        smoke_bin="$ROOT_DIR/build/desktop/$(host_target)/DiskButler"
    fi
    if [ -n "$smoke_bin" ]; then
        echo "=== 运行 GUI 离屏冒烟测试 ==="
        DISKBUTLER_OFFSCREEN_SMOKE=1 "$smoke_bin"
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
    release)
        build_release_native
        ;;
    release-win)
        build_release_win
        ;;
    release-all)
        build_release_native
        build_release_win
        ;;
    *)
        echo "用法: $0 [all|app|test|release|release-win|release-all]" >&2
        exit 2
        ;;
esac
