# Passt die offizielle XUnity.Common.dll (MIT, github.com/bbepis/XUnity.AutoTranslator) fuer MelonLoader-IL2CPP-Spiele an:
# In XUnity.Common.Constants.UnityTypes::.cctor werden die TextMeshPro-Typnamen von "TMPro." auf "Il2CppTMPro." gestellt.
# Aufruf: common_anpassen.ps1 -Quelle <offizielle dll> -Ziel <neue dll> [-Vergleich <andere dll, nur zum Zaehlen>]
param([string]$Quelle, [string]$Ziel, [string]$Vergleich, [string]$Cecil, [string[]]$Suchordner)

$tmp = Join-Path $env:TEMP ("cecil-" + [guid]::NewGuid().ToString("N") + ".dll")
Copy-Item -LiteralPath $Cecil -Destination $tmp
Add-Type -Path $tmp

function Get-TmpStrings([string]$path) {
    $asm = [Mono.Cecil.AssemblyDefinition]::ReadAssembly($path)
    $type = $asm.MainModule.Types | Where-Object { $_.FullName -eq "XUnity.Common.Constants.UnityTypes" }
    $cctor = $type.Methods | Where-Object { $_.Name -eq ".cctor" }
    $list = @()
    foreach ($i in $cctor.Body.Instructions) {
        if ($i.OpCode.Name -eq "ldstr" -and ([string]$i.Operand) -match "TMPro") { $list += [string]$i.Operand }
    }
    $asm.Dispose()
    return $list
}

$res = New-Object Mono.Cecil.DefaultAssemblyResolver
foreach ($d in $Suchordner) { $res.AddSearchDirectory($d) }
$rp = New-Object Mono.Cecil.ReaderParameters
$rp.AssemblyResolver = $res
$asm = [Mono.Cecil.AssemblyDefinition]::ReadAssembly($Quelle, $rp)
$type = $asm.MainModule.Types | Where-Object { $_.FullName -eq "XUnity.Common.Constants.UnityTypes" }
$cctor = $type.Methods | Where-Object { $_.Name -eq ".cctor" }
$n = 0
foreach ($i in $cctor.Body.Instructions) {
    if ($i.OpCode.Name -eq "ldstr") {
        $s = [string]$i.Operand
        if ($s.StartsWith("TMPro.")) {
            $i.Operand = "Il2Cpp" + $s
            Write-Output ("  {0} -> {1}" -f $s, $i.Operand)
            $n++
        }
    }
}
New-Item -ItemType Directory -Force (Split-Path $Ziel) | Out-Null
$asm.Write($Ziel)
$asm.Dispose()
Write-Output "Geaendert: $n"
Write-Output "Neu:"
Get-TmpStrings $Ziel | ForEach-Object { "  $_" }
if ($Vergleich) {
    Write-Output "Vergleich:"
    Get-TmpStrings $Vergleich | ForEach-Object { "  $_" }
}

