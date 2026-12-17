# Firma el paquete de Google Play con la clave de subida (y la crea la primera vez).
#
#   powershell -ExecutionPolicy Bypass -File tools\firmar_play.ps1
#
# Toma el ultimo build\Tiny-<version>-sin-firmar.aab y deja al lado build\Tiny-<version>.aab, firmado: ese es el que
# se sube a Play Console. La contrasena la piden keytool y jarsigner en esta misma ventana: no queda escrita en
# ningun archivo ni en ninguna variable. La clave va fuera del proyecto (por defecto, en la carpeta del usuario).
# (Sin acentos a proposito: PowerShell 5 lee este archivo con la pagina de codigos del sistema.)
param(
    [string]$Paquete = "",
    [string]$Clave = "$env:USERPROFILE\tiny-claves\tiny-subida.jks",
    [string]$Alias = "tiny"
)

$raiz = Split-Path -Parent $PSScriptRoot
$java = "$env:JAVA_HOME".TrimEnd("\")
if (-not $java -or -not (Test-Path "$java\bin\jarsigner.exe")) {
    Write-Host "No encuentro Java: falta la variable JAVA_HOME."
    exit 1
}
if (-not $Paquete) {
    $ultimo = Get-ChildItem "$raiz\build\Tiny-*-sin-firmar.aab" -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $ultimo) {
        Write-Host "No hay ningun paquete sin firmar en $raiz\build."
        exit 1
    }
    $Paquete = $ultimo.FullName
}
if (-not (Test-Path $Paquete)) {
    Write-Host "No existe $Paquete"
    exit 1
}
$salida = $Paquete -replace "-sin-firmar\.aab$", ".aab"
if ($salida -eq $Paquete) { $salida = $Paquete -replace "\.aab$", "-firmado.aab" }

if (-not (Test-Path $Clave)) {
    Write-Host ""
    Write-Host "Todavia no existe la clave de subida. Se crea ahora en:"
    Write-Host "  $Clave"
    Write-Host "Vas a elegir una contrasena (6 caracteres o mas) y escribirla dos veces."
    Write-Host "Guardala en un lugar seguro y hace una copia de ese archivo: hacen falta las dos cosas"
    Write-Host "cada vez que se sube una version nueva."
    Write-Host ""
    New-Item -ItemType Directory -Force (Split-Path -Parent $Clave) | Out-Null
    & "$java\bin\keytool.exe" -genkeypair -keystore $Clave -alias $Alias -keyalg RSA -keysize 2048 -sigalg SHA256withRSA -validity 10000 -dname "CN=Sebigus, O=Sebigus, C=AR"
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $Clave)) {
        Write-Host "No se creo la clave."
        exit 1
    }
    Write-Host "Clave creada."
}

Write-Host ""
Write-Host "Firmando $(Split-Path -Leaf $Paquete) (pide la contrasena de la clave; tarda cerca de un minuto)..."
& "$java\bin\jarsigner.exe" -sigalg SHA256withRSA -digestalg SHA-256 -keystore $Clave -signedjar $salida $Paquete $Alias
if ($LASTEXITCODE -ne 0) {
    Write-Host "No se pudo firmar."
    exit 1
}
$control = & "$java\bin\jarsigner.exe" -verify $salida
if (-not ($control -match "jar verified|jar verificado")) {
    Write-Host "El paquete firmado no paso el control:"
    $control | Select-Object -Last 5
    exit 1
}
Write-Host ""
Write-Host "Listo. El paquete para subir a Play Console es:"
Write-Host "  $salida"
