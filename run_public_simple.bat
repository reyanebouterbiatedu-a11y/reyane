@echo off
echo 🚀 Lancement de CultureRadar avec acces public...
echo ================================================

REM Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM Lancer le script Python
python run_public_simple.py

pause
