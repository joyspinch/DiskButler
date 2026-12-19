param(
    [ValidateSet('win-x64','linux-x64','macos-arm64')][string]$Target = 'win-x64',
    [string]$Sdk = 'D:/project/zan-lang'
)
$ErrorActionPreference = 'Stop'
Push-Location "$PSScriptRoot/.."
try {
    $opts = @('--auto-stdlib', '--pkg-dir', "$Sdk/packages", '--target', $Target,
              '--publish', '-Oz', '--strip', '--no-runtime-from-source',
              '--no-strict-null', '--no-strict-sendable',
              '--embed', 'src/DiskButler.html=src/DiskButler.html',
              '--embed', 'rules/knowledge.json=rules/knowledge.json',
              '--embed', 'assets=assets')
    $folder = "build/desktop/$Target"
    New-Item -ItemType Directory -Force $folder | Out-Null
    $dest = "$folder/DiskButler"
    if ($Target -eq 'win-x64') {
        $opts += @('--libpath', "$PWD/native/win-x64", '--subsystem', 'windows', '--icon', 'packaging/icons/DiskButler.ico')
        $dest += '.exe'
    } elseif ($Target -eq 'linux-x64') {
        $opts += '--emit-obj'
        New-Item -ItemType Directory -Force build/release | Out-Null
        $dest = 'build/release/DiskButler-linux.o'
    }
    & "$Sdk/build/zanc.exe" src @opts -o $dest
    if ($LASTEXITCODE -ne 0) { throw "Zan build failed ($Target)" }
    if ($Target -eq 'linux-x64') {
        $rt = wsl.exe -d Ubuntu -e wslpath -a "$Sdk/build/rt_cache/linux-x64"
        if ($LASTEXITCODE -ne 0 -or !$rt) { throw 'Linux runtime directory lookup failed' }
        wsl.exe -d Ubuntu -e env DISKBUTLER_STRIP=1 bash tools/link-linux.sh $rt $dest $folder
        if ($LASTEXITCODE -ne 0) { throw 'Linux link failed' }
        Copy-Item packaging/icons/DiskButler.png $folder
    } elseif ($Target -eq 'macos-arm64') {
        Copy-Item packaging/icons/DiskButler.icns $folder
    }
} finally { Pop-Location }
