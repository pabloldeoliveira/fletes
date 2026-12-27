<#
.SYNOPSIS
    Compila el editor de Fletes y, opcionalmente, el ejecutable de Paso del Pino.
.PARAMETER Engine
    Carpeta Engine de Unreal Engine 5.8.
.PARAMETER Windows
    Genera la versión Development en Src/Prototipo2/Windows.
#>
[CmdletBinding()]
param(
    [string]$Engine = 'C:\Program Files\Epic Games\UE_5.8\Engine',
    [switch]$Windows
)

$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$Project = Join-Path $Root 'Fletes.uproject'
$Batch = Join-Path $Engine 'Build/BatchFiles'

# Limitar las compilaciones en paralelo para dejar memoria libre para Unreal.
$EditorOptions = @(
    'FletesEditor', 'Win64', 'Development', "-Project=$Project",
    '-WaitMutex', '-NoHotReloadFromIDE', '-MaxParallelActions=4'
)
& (Join-Path $Batch 'Build.bat') @EditorOptions

if ($LASTEXITCODE -ne 0) {
    throw 'No se pudo compilar FletesEditor.'
}

if ($Windows) {
    $Archive = Join-Path $Root 'Src/Prototipo2'
    $PackageOptions = @(
        'BuildCookRun', "-project=$Project", '-noP4', '-unattended',
        '-platform=Win64', '-clientconfig=Development', '-skipbuildeditor',
        '-build', '-cook', '-map=/Game/Ruta/PasoDelPino', '-stage',
        '-pak', '-iostore', '-archive', "-archivedirectory=$Archive",
        '-utf8output', '-nodebuginfo', '-nocompileuat'
    )
    & (Join-Path $Batch 'RunUAT.bat') @PackageOptions

    if ($LASTEXITCODE -ne 0) {
        throw 'No se pudo empaquetar Fletes.'
    }

    Write-Output (Join-Path $Archive 'Windows/Fletes.exe')
}
