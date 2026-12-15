# Arma a Tiny en Blender (con el límite de CPU) y junta las capturas en una hoja para revisar.
# Uso: tools\tiny3d\run.ps1 [nombre_de_la_hoja]
param([string]$hoja = "hoja")
$blender = Get-ChildItem "C:\Program Files\Blender Foundation" -Recurse -Filter blender.exe | Select-Object -First 1 -ExpandProperty FullName
$root = Split-Path (Split-Path $PSScriptRoot)
$out = & "$root\tools\run_limited.ps1" $blender -b --factory-startup --python "$root\tools\tiny3d\tiny_model.py" 2>&1 | Out-String
($out -split "`n" | Where-Object { $_ -match 'Error|Traceback|line \d+|run_limited' }) -join "`n"
python -c @"
from PIL import Image
d = r'$root\art_source\tiny3d\renders'
names = ['cara', 'frente', 'tres_cuartos', 'perfil', 'espalda']
ims = [Image.open(f'{d}/cabeza_{n}.png').convert('RGB') for n in names]
w, h = ims[0].size
out = Image.new('RGB', (w * len(ims), h), 'white')
for i, im in enumerate(ims):
    out.paste(im, (i * w, 0))
out.save(d + '/$hoja.png')
"@
