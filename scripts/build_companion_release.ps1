param(
    [string]$Version,
    [switch]$IncludeInstaller,
    [string]$IsccPath,
    [string]$OutputDirectory
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$Manifest = Get-Content -LiteralPath (Join-Path $RepoRoot "release_manifest.json") -Raw | ConvertFrom-Json
$Package = [string]$Manifest.plugin_package
if ($Package -notmatch '^[A-Za-z_][A-Za-z_0-9]*$') { throw "Invalid plugin package name." }
$PluginSource = Join-Path $RepoRoot ("edmc_plugin\" + $Package)
$LoadPy = Join-Path $PluginSource "load.py"
$SourceVersion = Select-String -LiteralPath $LoadPy -Pattern '^VERSION\s*=\s*"([^"]+)"$' | Select-Object -First 1
if (-not $Version) { $Version = $Manifest.version }
if (-not $SourceVersion -or $SourceVersion.Matches[0].Groups[1].Value -ne $Manifest.version -or $Version -ne $Manifest.version) {
    throw "Plugin, release manifest and requested version must match."
}
if ($Version -ne "1.0.6") { throw "This packaging configuration is reserved for 1.0.6." }

$PayloadNames = @($Manifest.plugin_sources) + @("README.md", "LICENSE")
if ("load.py" -notin $Manifest.plugin_sources -or @($PayloadNames | Sort-Object -Unique).Count -ne $PayloadNames.Count) {
    throw "The payload must include load.py and cannot contain duplicate names."
}
foreach ($Name in $Manifest.plugin_sources) {
    if ($Name -notmatch '^[A-Za-z_][A-Za-z_0-9]*\.py$' -or
        -not (Test-Path -LiteralPath (Join-Path $PluginSource $Name) -PathType Leaf)) {
        throw "Invalid or missing plugin source: $Name"
    }
}
if ($IncludeInstaller) {
    if (-not $IsccPath) {
        $Compiler = Get-Command -Name ISCC.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($Compiler) { $IsccPath = $Compiler.Source }
    }
    if (-not $IsccPath) {
        $Roots = @($env:ProgramFiles, [Environment]::GetEnvironmentVariable("ProgramFiles(x86)"),
                   (Join-Path $env:LOCALAPPDATA "Programs"))
        $Candidates = foreach ($Root in $Roots | Where-Object { $_ }) {
            Get-ChildItem -LiteralPath $Root -Directory -Filter "Inno Setup*" -ErrorAction SilentlyContinue |
                ForEach-Object { Join-Path $_.FullName "ISCC.exe" } |
                Where-Object { Test-Path -LiteralPath $_ -PathType Leaf }
        }
        $IsccPath = $Candidates | Select-Object -First 1
    }
    if (-not $IsccPath -or -not (Test-Path -LiteralPath $IsccPath -PathType Leaf)) {
        throw "ISCC.exe was not found. Install Inno Setup 7 from https://jrsoftware.org/isdl.php or supply -IsccPath."
    }
    $IsccPath = (Resolve-Path -LiteralPath $IsccPath).Path
}

$ReleaseDir = Join-Path $RepoRoot "release\v$Version"
if ($OutputDirectory) {
    $ReleaseDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
    $StableDir = Join-Path $RepoRoot "release\v1.0.5"
    if ($ReleaseDir.TrimEnd('\') -ieq $StableDir -or
        $ReleaseDir.StartsWith($StableDir + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw "Output cannot overwrite the stable v1.0.5 release directory."
    }
}
$StageParent = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
$StageName = "Hotspots-Finder-EDMC-Plugin-$Version-" + [guid]::NewGuid().ToString("N")
$StageRoot = Join-Path $StageParent $StageName
$StagePlugin = Join-Path $StageRoot $Manifest.plugin_package
$ZipName = "Hotspots-Finder-EDMC-Plugin-v$Version.zip"
$SetupName = "Hotspots-Finder-EDMC-Plugin-Setup-v$Version"
$ZipPath = Join-Path $StageRoot $ZipName
$HashPath = Join-Path $ReleaseDir "SHA256.txt"

try {
    New-Item -ItemType Directory -Path $StagePlugin | Out-Null
    foreach ($Name in @($Manifest.plugin_sources) + @("README.md")) {
        Copy-Item -LiteralPath (Join-Path $PluginSource $Name) -Destination $StagePlugin
    }
    Copy-Item -LiteralPath (Join-Path $RepoRoot "LICENSE") -Destination $StagePlugin

    Compress-Archive -LiteralPath $StagePlugin -DestinationPath $ZipPath -CompressionLevel Optimal
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $Archive = [IO.Compression.ZipFile]::OpenRead($ZipPath)
    try {
        $Entries = @($Archive.Entries | Where-Object { $_.Name })
        $Expected = @($PayloadNames | ForEach-Object { "$Package/$_" })
        $Actual = @($Entries | ForEach-Object { $_.FullName.Replace('\', '/') })
        if ($Actual.Count -ne $Expected.Count -or (Compare-Object $Expected $Actual -CaseSensitive)) {
            throw "ZIP does not match the manifest payload."
        }
        foreach ($Entry in $Entries) {
            $Stream = $Entry.Open()
            try {
                $ArchivedHash = (Get-FileHash -InputStream $Stream -Algorithm SHA256).Hash
            } finally {
                $Stream.Dispose()
            }
            if ($ArchivedHash -ne (Get-FileHash -LiteralPath (Join-Path $StagePlugin $Entry.Name)).Hash) {
                throw "ZIP content differs from staging: $($Entry.Name)"
            }
        }
    } finally {
        $Archive.Dispose()
    }

    $Assets = @($ZipName)
    if ($IncludeInstaller) {
        $Definition = Join-Path $PSScriptRoot "packaging\AllianceCommunityDeposits.iss"
        $CompilerArgs = @("/DPluginVersion=$Version", "/DPluginPackage=$Package", "/DPayloadDirectory=$StagePlugin",
                          "/DOutputDirectory=$StageRoot", "/DSetupName=$SetupName", $Definition)
        & $IsccPath @CompilerArgs
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath (Join-Path $StageRoot "$SetupName.exe") -PathType Leaf)) {
            throw "Inno Setup did not produce the expected installer."
        }
        $Metadata = (Get-Item -LiteralPath (Join-Path $StageRoot "$SetupName.exe")).VersionInfo
        $InstallerVersion = @($Metadata.FileMajorPart, $Metadata.FileMinorPart,
                              $Metadata.FileBuildPart, $Metadata.FilePrivatePart) -join "."
        if ($InstallerVersion -ne "$Version.0") {
            throw "Installer Windows version mismatch: $InstallerVersion"
        }
        $Assets += "$SetupName.exe"
    }

    New-Item -ItemType Directory -Path $ReleaseDir -Force | Out-Null
    $Lines = @()
    if (Test-Path -LiteralPath $HashPath) {
        $Lines = @(Get-Content -LiteralPath $HashPath | Where-Object {
            ($_ -split "  ", 2)[-1] -notin $Assets
        })
    }
    foreach ($Asset in $Assets) {
        $Source = Join-Path $StageRoot $Asset
        $Sha = (Get-FileHash -LiteralPath $Source -Algorithm SHA256).Hash.ToLowerInvariant()
        $Destination = Join-Path $ReleaseDir $Asset
        Copy-Item -LiteralPath $Source -Destination $Destination -Force
        if ((Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash -ine $Sha) {
            throw "Output checksum mismatch: $Destination"
        }
        $Lines += "$Sha  $Asset"
        Write-Host $Destination
    }
    $Lines | Set-Content -LiteralPath $HashPath -Encoding ascii
    Write-Host "SHA256: $HashPath"
    Write-Host "ZIP plugin directory: $Package"
} finally {
    $ResolvedStage = [IO.Path]::GetFullPath($StageRoot)
    if ((Split-Path -Parent $ResolvedStage).TrimEnd('\') -ine $StageParent.TrimEnd('\') -or
        (Split-Path -Leaf $ResolvedStage) -cne $StageName) {
        throw "Unexpected package staging path; cleanup refused."
    }
    if (Test-Path -LiteralPath $ResolvedStage) {
        Remove-Item -LiteralPath $ResolvedStage -Recurse -Force
    }
}
