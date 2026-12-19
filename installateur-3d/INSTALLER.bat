@echo off
title Installation IA 3D (ComfyUI + Hunyuan3D 2.1)
echo Lancement de l'installation... Ne ferme pas cette fenetre.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
echo.
if errorlevel 1 (
  echo Une erreur est survenue. Fais une capture de cette fenetre et envoie-la a Claude.
) else (
  echo Termine.
)
pause
