# Corre un programa con prioridad baja y limitado a algunos núcleos para que la
# CPU total de la PC no pase del 70% (pedido de Ezequiel).
#
# Uso: powershell -File tools\run_limited.ps1 <exe> [argumentos...]
param(
    [Parameter(Mandatory = $true, Position = 0)][string]$Exe,
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$ExeArgs
)

$cores = [Environment]::ProcessorCount
$use = [Math]::Max(1, [Math]::Floor($cores * 0.3))  # ~30% de los núcleos
# RUN_LIMITED_NUCLEOS=<n>: menos nucleos todavia (para importar muchas texturas grandes de una vez en Godot)
if ($env:RUN_LIMITED_NUCLEOS) { $use = [Math]::Max(1, [Math]::Min($use, [int]$env:RUN_LIMITED_NUCLEOS)) }
$mask = [IntPtr]([Int64]([Math]::Pow(2, $use) - 1))

# Los procesos hijos heredan la afinidad y la prioridad de quien los lanza,
# así que se limita este mismo proceso antes de arrancar el programa.
$self = [Diagnostics.Process]::GetCurrentProcess()
$self.ProcessorAffinity = $mask
$self.PriorityClass = 'BelowNormal'

# Si la PC ya viene cargada por otros programas (pruebas de otro proyecto, el navegador), lo que se lanza aca se suma
# y entre todo pasaba del 70%: antes de arrancar espera a que afloje (hasta 2 minutos; despues arranca igual).
$pre = New-Object Diagnostics.PerformanceCounter('Processor Information', '% Processor Utility', '_Total')
[void]$pre.NextValue()
$waited = 0
while ($waited -lt 120) {
    Start-Sleep -Milliseconds 1200
    $busy = [int]$pre.NextValue()
    if ($busy -le 40) { break }
    if ($waited -eq 0) { Write-Host "[run_limited] la PC esta al $busy% por otros programas: espero a que afloje (hasta 2 min)" }
    Start-Sleep -Seconds 6
    $waited += 8
}

$quoted = @()
if ($ExeArgs) {
    $quoted = @($ExeArgs | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } })
}
if ($quoted.Count -gt 0) {
    $p = Start-Process -FilePath $Exe -ArgumentList $quoted -NoNewWindow -PassThru
} else {
    $p = Start-Process -FilePath $Exe -NoNewWindow -PassThru
}
if ($null -eq $p) {
    Write-Host "[run_limited] no se pudo arrancar $Exe"
    exit 1
}

# Contador de rendimiento: mucho más liviano que consultar WMI en cada vuelta.
$counter = New-Object Diagnostics.PerformanceCounter('Processor Information', '% Processor Utility', '_Total')
[void]$counter.NextValue()
$peak = 0
$culprits = ''
$limited = @{}
$prev = @{}
Get-Process | ForEach-Object { $prev[$_.Id] = $_.CPU }
while (-not $p.HasExited) {
    Start-Sleep -Milliseconds 1500
    $load = [int]$counter.NextValue()
    $procs = Get-Process
    if ($load -gt $peak) {
        $peak = $load
        # Quién consumió más desde la muestra anterior (para explicar los picos).
        $culprits = ($procs | Where-Object { $prev.ContainsKey($_.Id) -and $_.CPU } |
            Sort-Object { $_.CPU - $prev[$_.Id] } -Descending | Select-Object -First 3 |
            ForEach-Object { $_.Name }) -join ', '
    }
    $prev = @{}
    $procs | ForEach-Object { $prev[$_.Id] = $_.CPU }
    # Los hijos ya heredan el límite; si la PC pasa del 70%, se bajan a "Idle".
    if ($load -gt 70) {
        Get-CimInstance Win32_Process -Filter "ParentProcessId=$($self.Id) OR ParentProcessId=$($p.Id)" |
            ForEach-Object {
                if (-not $limited[$_.ProcessId]) {
                    try { (Get-Process -Id $_.ProcessId).PriorityClass = 'Idle'; $limited[$_.ProcessId] = $true } catch {}
                }
            }
    }
}
$p.WaitForExit()
Write-Host "[run_limited] $use de $cores nucleos, pico de CPU total de la PC: $peak% (mas activos en el pico: $culprits)"
exit $p.ExitCode
