# =====================================================================
#  Installateur automatique : ComfyUI + Hunyuan3D 2.1 (image -> modele 3D)
#  Pour Windows 10/11 avec une carte graphique NVIDIA.
#  Lance-le via INSTALLER.bat (double-clic).
# =====================================================================
param(
    [string]$Dossier = "C:\IA-3D"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$Ici = Split-Path -Parent $MyInvocation.MyCommand.Path

$UrlComfy  = "https://github.com/Comfy-Org/ComfyUI/releases/latest/download/ComfyUI_windows_portable_nvidia.7z"
$Url7zr    = "https://github.com/ip7z/7zip/releases/latest/download/7zr.exe"
$UrlModele = "https://huggingface.co/Comfy-Org/hunyuan3D_2.1_repackaged/resolve/main/hunyuan_3d_v2.1.safetensors"
$UrlImage  = "https://raw.githubusercontent.com/Comfy-Org/workflow_templates/main/input/3d_hunyuan3d-v2.1_input_image.png"

function Etape($texte) { Write-Host ""; Write-Host "==> $texte" -ForegroundColor Cyan }
function Ok($texte)    { Write-Host "    OK : $texte" -ForegroundColor Green }
function Alerte($texte){ Write-Host "    ATTENTION : $texte" -ForegroundColor Yellow }

function Telecharger($url, $destination) {
    # curl.exe est inclus dans Windows 10/11. -C - reprend un telechargement interrompu.
    $essai = 0
    while ($true) {
        $essai++
        & curl.exe -L --fail --retry 5 --retry-delay 5 -C - -o "$destination" "$url"
        if ($LASTEXITCODE -eq 0) { return }
        if ($essai -ge 4) { throw "Echec du telechargement : $url" }
        Alerte "Telechargement interrompu, nouvel essai ($essai/4)..."
        Start-Sleep -Seconds 5
    }
}

Write-Host "=============================================================" -ForegroundColor Magenta
Write-Host "   Installation de ton IA 3D locale (ComfyUI + Hunyuan3D 2.1)" -ForegroundColor Magenta
Write-Host "   Dossier d'installation : $Dossier" -ForegroundColor Magenta
Write-Host "=============================================================" -ForegroundColor Magenta

# ---------------------------------------------------------------------
Etape "1/7 Verification de la carte graphique"
$nvsmi = Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue
if (-not $nvsmi) {
    Alerte "Aucune carte NVIDIA detectee (ou pilote absent)."
    Alerte "Installe le pilote NVIDIA a jour : https://www.nvidia.com/fr-fr/drivers/"
    $rep = Read-Host "    Continuer quand meme ? (o/N)"
    if ($rep -notmatch '^[oOyY]') { exit 1 }
} else {
    $infos = & nvidia-smi.exe --query-gpu=name,memory.total --format=csv,noheader,nounits | Select-Object -First 1
    $nom, $vram = $infos -split ',\s*'
    $vramGo = [math]::Round([int]$vram / 1024, 1)
    Ok "$nom ($vramGo Go de VRAM)"
    if ($vramGo -lt 8) { Alerte "Moins de 8 Go de VRAM : la generation risque d'etre lente ou d'echouer." }
}

# ---------------------------------------------------------------------
Etape "2/7 Verification de l'espace disque"
$lecteur = (Split-Path -Qualifier $Dossier).TrimEnd(':')
$libreGo = [math]::Round((Get-PSDrive $lecteur).Free / 1GB, 1)
if ($libreGo -lt 25) {
    Alerte "Seulement $libreGo Go libres sur ${lecteur}: (il en faut environ 25)."
    $rep = Read-Host "    Continuer quand meme ? (o/N)"
    if ($rep -notmatch '^[oOyY]') { exit 1 }
} else { Ok "$libreGo Go libres sur ${lecteur}:" }

New-Item -ItemType Directory -Force -Path $Dossier | Out-Null
$Telechargements = Join-Path $Dossier "_telechargements"
New-Item -ItemType Directory -Force -Path $Telechargements | Out-Null

$Portable = Join-Path $Dossier "ComfyUI_windows_portable"
$Comfy    = Join-Path $Portable "ComfyUI"

# ---------------------------------------------------------------------
Etape "3/7 Telechargement de ComfyUI (environ 2 Go)"
if (Test-Path (Join-Path $Portable "run_nvidia_gpu.bat")) {
    Ok "ComfyUI est deja installe, etape ignoree."
} else {
    $archive = Join-Path $Telechargements "ComfyUI_windows_portable_nvidia.7z"
    $sevenZip = Join-Path $Telechargements "7zr.exe"
    Telecharger $UrlComfy $archive
    Telecharger $Url7zr $sevenZip
    Etape "4/7 Decompression de ComfyUI (quelques minutes)"
    & $sevenZip x "$archive" "-o$Dossier" -y | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "La decompression de ComfyUI a echoue." }
    if (-not (Test-Path (Join-Path $Portable "run_nvidia_gpu.bat"))) {
        # Si le dossier extrait porte un autre nom, on le renomme.
        $trouve = Get-ChildItem -Path $Dossier -Filter "run_nvidia_gpu.bat" -Recurse -Depth 2 | Select-Object -First 1
        if (-not $trouve) { throw "ComfyUI introuvable apres decompression." }
        Move-Item $trouve.DirectoryName $Portable
    }
    Remove-Item $archive -Force
    Ok "ComfyUI installe dans $Portable"
}

# ---------------------------------------------------------------------
Etape "5/7 Telechargement du modele 3D Hunyuan3D 2.1 (environ 6,9 Go, patience)"
$DossierModeles = Join-Path $Comfy "models\checkpoints"
New-Item -ItemType Directory -Force -Path $DossierModeles | Out-Null
$Modele = Join-Path $DossierModeles "hunyuan_3d_v2.1.safetensors"
if ((Test-Path $Modele) -and ((Get-Item $Modele).Length -gt 6GB)) {
    Ok "Modele deja present, etape ignoree."
} else {
    $partiel = "$Modele.part"
    Telecharger $UrlModele $partiel
    Move-Item -Force $partiel $Modele
    Ok "Modele installe."
}

# ---------------------------------------------------------------------
Etape "6/7 Ajout du workflow 3D et d'une image d'exemple"
$DossierWorkflows = Join-Path $Comfy "user\default\workflows"
New-Item -ItemType Directory -Force -Path $DossierWorkflows | Out-Null
Copy-Item -Force (Join-Path $Ici "workflows\*.json") $DossierWorkflows
$DossierInput = Join-Path $Comfy "input"
New-Item -ItemType Directory -Force -Path $DossierInput | Out-Null
$img = Join-Path $DossierInput "3d_hunyuan3d-v2.1_input_image.png"
if (-not (Test-Path $img)) {
    try { Telecharger $UrlImage $img } catch { Alerte "Image d'exemple non telechargee (pas grave)." }
}
Ok "Workflow 'Modele 3D - Hunyuan3D 2.1' ajoute."

# ---------------------------------------------------------------------
Etape "7/7 Creation du raccourci sur le Bureau"
$Lanceur = Join-Path $Portable "run_nvidia_gpu.bat"
try {
    $bureau = [Environment]::GetFolderPath("Desktop")
    $wsh = New-Object -ComObject WScript.Shell
    $lnk = $wsh.CreateShortcut((Join-Path $bureau "IA 3D (ComfyUI).lnk"))
    $lnk.TargetPath = $Lanceur
    $lnk.WorkingDirectory = $Portable
    $lnk.Description = "Lancer ComfyUI pour generer des modeles 3D"
    $lnk.Save()
    Ok "Raccourci 'IA 3D (ComfyUI)' cree sur le Bureau."
} catch { Alerte "Raccourci non cree. Lance directement : $Lanceur" }

Remove-Item -Recurse -Force $Telechargements -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "=============================================================" -ForegroundColor Green
Write-Host "  INSTALLATION TERMINEE !" -ForegroundColor Green
Write-Host "  ComfyUI va s'ouvrir dans ton navigateur (http://127.0.0.1:8188)."
Write-Host "  Ensuite : menu Workflows (a gauche) > 'Modele 3D - Hunyuan3D 2.1'"
Write-Host "  Charge ton image, clique sur 'Run'. Le modele .glb sera dans :"
Write-Host "  $Comfy\output\3d"
Write-Host "=============================================================" -ForegroundColor Green

Start-Process -FilePath $Lanceur -WorkingDirectory $Portable
