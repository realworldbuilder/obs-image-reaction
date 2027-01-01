# Quick start installer for Windows. Run it in PowerShell:
#
#   irm https://raw.githubusercontent.com/realworldbuilder/obs-image-reaction/main/install.ps1 | iex
#
# Downloads the ready-made build for your OBS version. Administrator rights are
# not needed. Set OBS_DIR first if OBS is installed in an unusual place.

# A function, because "exit" in a piped script would close the user's window
function Install-ImageReaction {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'  # Downloads are very slow with it
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 'Tls12'

    $Plugin = 'obs-image-reaction-ashmanix'
    $Releases = 'https://github.com/realworldbuilder/obs-image-reaction/releases/latest/download'
    $PluginsDir = "$env:ProgramData\obs-studio\plugins"

    $Candidates = @(
        $env:OBS_DIR
        (Get-ItemProperty 'HKLM:\SOFTWARE\OBS Studio' -ErrorAction SilentlyContinue).'(default)'
        "$env:ProgramFiles\obs-studio"
        "${env:ProgramFiles(x86)}\Steam\steamapps\common\OBS Studio"
    )
    $ObsDir = $Candidates | Where-Object { $_ -and (Test-Path "$_\bin\64bit\obs64.exe") } | Select-Object -First 1
    if (-not $ObsDir) {
        throw 'OBS Studio was not found. Install it from https://obsproject.com first, or set $env:OBS_DIR to its folder.'
    }
    if (Get-Process obs64 -ErrorAction SilentlyContinue) {
        throw 'OBS is running. Close it, then run this again.'
    }

    $ObsExe = "$ObsDir\bin\64bit\obs64.exe"
    $ObsVersion = (Get-Item $ObsExe).VersionInfo.ProductVersion.Trim()

    # The machine type in the program's header tells x64 from ARM
    $Stream = [IO.File]::OpenRead($ObsExe)
    try {
        $Reader = New-Object IO.BinaryReader $Stream
        $Stream.Position = 0x3C
        $Stream.Position = $Reader.ReadInt32() + 4
        $Machine = $Reader.ReadUInt16()
    } finally { $Stream.Dispose() }
    if ($Machine -ne 0x8664) {
        throw 'This is the ARM version of OBS. The plugin is only built for the regular (x64) version.'
    }

    # The original plugin's installer uses the same name in OBS's own folder
    $Old = "$ObsDir\obs-plugins\64bit\$Plugin.dll"
    if (Test-Path $Old) {
        throw "Another version of Image Reaction is already installed. Uninstall it in Windows Settings > Apps, or delete $Old, then run this again."
    }

    $Zip = "obs-image-reaction-windows-obs$($ObsVersion.Split('.')[0])-x64.zip"
    $WorkDir = Join-Path ([IO.Path]::GetTempPath()) "image-reaction-$([Guid]::NewGuid())"
    New-Item -ItemType Directory $WorkDir | Out-Null
    try {
        Write-Host "Found OBS $ObsVersion. Downloading the plugin..."
        try {
            Invoke-WebRequest -UseBasicParsing "$Releases/$Zip" -OutFile "$WorkDir\$Zip"
        } catch {
            throw "Could not download $Zip. There may be no ready-made build for OBS $ObsVersion. ($($_.Exception.Message))"
        }
        Expand-Archive "$WorkDir\$Zip" "$WorkDir\plugin"

        New-Item -ItemType Directory -Force $PluginsDir | Out-Null
        try {
            # Remove the previous version, which can have a different layout
            if (Test-Path "$PluginsDir\$Plugin") { Remove-Item -Recurse -Force "$PluginsDir\$Plugin" }
            Copy-Item -Recurse "$WorkDir\plugin\$Plugin" $PluginsDir
        } catch {
            throw "Could not write to $PluginsDir\$Plugin. Run PowerShell as administrator and try again. ($($_.Exception.Message))"
        }
    } finally {
        Remove-Item -Recurse -Force $WorkDir
    }
    Write-Host 'Installed. Start OBS, then add an Image Reaction source.'
}
Install-ImageReaction
