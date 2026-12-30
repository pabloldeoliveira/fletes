<#
.SYNOPSIS
    Ejecuta el viaje de prueba sin ventana y comprueba la entrega y el registro de rendimiento.
.PARAMETER Width
    Ancho de renderizado en píxeles.
.PARAMETER Height
    Alto de renderizado en píxeles.
.PARAMETER Screenshots
    Guarda capturas del selector, inicio, viaje y entrega. Omitir al comparar rendimiento.
.PARAMETER Person
    Fletero para el recorrido después de comprobar todas las texturas del selector.
.PARAMETER Alternative
    Usa el segundo vestuario para el viaje.
.PARAMETER Workshop
    Visita a Peter antes del flete y prueba diálogo, estacionamiento, vista previa, cancelación y pintura.
.PARAMETER Traffic
    Coloca al fletero en el ramal y comprueba el frenado y la reanudación antes de cargar.
.PARAMETER Geometry
    Ensaya los destinos originales del túnel y la vuelta a geometría euclídea antes de cargar.
.PARAMETER Hyperbolic
    Asigna la salida hiperbólica a La Posta sólo para conducir y descargar con la nueva vista en esta prueba.
.PARAMETER Build
    Carpeta de la compilación Development, relativa a la raíz del proyecto.
.PARAMETER Local
    Prueba Binaries/Win64/Fletes.exe con los recursos de Saved/Cooked/Windows y sin depender de Zen.
#>
[CmdletBinding(DefaultParameterSetName = 'Paquete')]
param(
    [ValidateRange(800, 3840)][int]$Width = 1600,
    [ValidateRange(600, 2160)][int]$Height = 900,
    [switch]$Screenshots,
    [ValidateSet('Turro', 'Melenudo', 'Rulo')][string]$Person = 'Turro',
    [switch]$Alternative,
    [switch]$Workshop,
    [switch]$Traffic,
    [switch]$Geometry,
    [Alias('Poincare')][switch]$Hyperbolic,
    [Parameter(ParameterSetName = 'Paquete')][string]$Build = 'Src/Prototipo2/Windows',
    [Parameter(ParameterSetName = 'Proyecto', Mandatory)][switch]$Local
)

$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path

if ($Local) {
    $Binary = Join-Path $Root 'Binaries/Win64/Fletes.exe'
    $Cooked = Join-Path $Root 'Saved/Cooked/Windows'
    $Map = Join-Path $Cooked 'Fletes/Content/Ruta/PasoDelPino.umap'
    $UsesZen = Test-Path -LiteralPath (Join-Path $Cooked 'ue.projectstore')

    if ($UsesZen -or -not (Test-Path -LiteralPath $Map -PathType Leaf)) {
        throw 'Falta el mapa local o aún depende de Zen. Ejecutá .\Scripts\Ruta\Compilar.ps1 -Windows.'
    }

} else {
    $Binary = Join-Path (Join-Path $Root $Build) 'Fletes/Binaries/Win64/Fletes.exe'
}

if (-not (Test-Path -LiteralPath $Binary -PathType Leaf)) {
    throw "No existe el ejecutable de desarrollo $Binary"
}

# Cada corrida usa una carpeta propia para aislar preferencias, registros y capturas.
$RunFolder = 'Saved/PruebasRuta/' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
$Run = Join-Path $Root $RunFolder
New-Item -ItemType Directory -Path $Run | Out-Null
$Log = Join-Path $Run 'Viaje.log'
$Number = @{ Turro = 1; Melenudo = 2; Rulo = 3 }[$Person]
$Options = @(
    '-unattended', '-RenderOffscreen', '-NoSplash', '-NoVSync', '-ForceRes',
    "-ResX=$Width", "-ResY=$Height", '-windowed', '-NoScreenMessages', '-RutaCheck',
    "-RutaPersona=$Number", ('-UserDir="' + $Run + '"'), ('-abslog="' + $Log + '"')
)

if ($Alternative) {
    $Options += '-RutaAlternativa'
}

if ($Workshop) {
    $Options += '-RutaTaller'
}

if ($Traffic) {
    $Options += '-RutaTrafico'
}

if ($Geometry) {
    $Options += '-RutaGeometria'
}

if ($Hyperbolic) {
    $Options += '-RutaHiperbolica'
}

if ($Screenshots) {
    $Options += '-RutaPhotos'
}

# Incluye el arranque de Unreal además del tiempo de simulación del viaje.
$TimeoutMs = 180000
$Game = Start-Process -FilePath $Binary -ArgumentList $Options -WindowStyle Hidden -PassThru

if (-not $Game.WaitForExit($TimeoutMs)) {
    $Game.Kill()
    throw "La prueba superó tres minutos. Revisá $Log"
}

# Unreal redirige las escrituras del binario local a la carpeta que se regenera al empaquetar.
if ($Local -and -not (Test-Path -LiteralPath $Log)) {
    $CookedRun = Join-Path (Join-Path $Cooked 'Fletes') $RunFolder

    if (Test-Path -LiteralPath $CookedRun -PathType Container) {
        Get-ChildItem -LiteralPath $CookedRun | Copy-Item -Destination $Run -Recurse
    }

}

$Lines = Get-Content -LiteralPath $Log -Encoding UTF8
$Lines | Select-String 'RUTA_|systemresolution.res[xy]=|LogRHI: .*Name:'
$Failures = $Lines | Select-String 'RUTA_CHECK FAIL|Fatal error:|Ensure condition failed|: Error:|Default Material will be used'
$Selected = $Lines -match "RUTA_CREW PASS El $Person /"
$Passed = $Lines -match 'RUTA_CHECK PASS Entregados 3/3'
$Drive = $Lines -match 'RUTA_DRIVE '
$Tunnel = $Lines -match 'RUTA_TUNEL PASS'
$ExitSection = $Lines -match 'RUTA_SALIDA PASS'

if ($Geometry -and -not ($Lines -match 'RUTA_PORTALES PASS')) {
    throw "Falló el cambio de geometría en las bocas. Revisá $Log"
}

if ($Hyperbolic -and -not ($Lines -match 'RUTA_HIPERBOLICA PASS')) {
    throw "No se verificó la vista hiperbólica al descargar en La Posta. Revisá $Log"
}

if ($Workshop -and -not ($Lines -match 'RUTA_TALLER PASS')) {
    throw "El taller no completó su prueba. Revisá $Log"
}

if ($Traffic -and -not ($Lines -match 'RUTA_TRAFICO PASS')) {
    throw "Falló la prueba de frenado en el ramal. Revisá $Log"
}

if ($Game.ExitCode -ne 0 -or $Failures -or -not $Selected -or -not $Passed -or -not $Drive -or -not $Tunnel -or -not $ExitSection) {
    $Failures | Select-Object -First 5
    throw "Falló la prueba. Revisá $Log"
}

if ($Lines -match 'RUTA_(DRIVE|TALLER|TUNEL|SALIDA) .*slow_frames=[1-9]') {
    Write-Warning "Hubo cuadros de más de 33,3 ms. Revisá el taller, el túnel, la salida o la conducción en $Log"
}

Write-Output "Prueba completa. Registro y capturas en $Run"
