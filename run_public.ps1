# Script PowerShell pour lancer CultureRadar avec accès public
Write-Host "🚀 Lancement de CultureRadar avec accès public..." -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Cyan

# Activer l'environnement virtuel
Write-Host "⏳ Activation de l'environnement virtuel..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Démarrer Flask en arrière-plan
Write-Host "⏳ Démarrage de Flask..." -ForegroundColor Yellow
Start-Process -FilePath "python" -ArgumentList "app.py" -WindowStyle Hidden

# Attendre que Flask démarre
Start-Sleep -Seconds 5

Write-Host "🌐 Création du tunnel public avec localtunnel..." -ForegroundColor Yellow
Write-Host "💡 Note: Une fenêtre de navigateur va s'ouvrir pour confirmer le tunnel" -ForegroundColor Cyan

try {
    # Créer le tunnel localtunnel
    $tunnelProcess = Start-Process -FilePath "lt" -ArgumentList "--port", "5000", "--subdomain", "cultureradar" -WindowStyle Hidden -PassThru
    
    # Attendre un peu pour que le tunnel se crée
    Start-Sleep -Seconds 3
    
    Write-Host ""
    Write-Host "===============================================" -ForegroundColor Green
    Write-Host "🎉 CultureRadar est maintenant accessible publiquement !" -ForegroundColor Green
    Write-Host "===============================================" -ForegroundColor Green
    Write-Host "🌍 URL Publique: https://cultureradar.loca.lt" -ForegroundColor Cyan
    Write-Host "🏠 URL Locale: http://localhost:5000" -ForegroundColor Cyan
    Write-Host "===============================================" -ForegroundColor Green
    Write-Host "💡 Partagez l'URL publique avec qui vous voulez !" -ForegroundColor Yellow
    Write-Host "⚠️  Appuyez sur Ctrl+C pour arrêter le serveur" -ForegroundColor Red
    Write-Host "===============================================" -ForegroundColor Green
    
    # Ouvrir le site dans le navigateur
    Start-Process "https://cultureradar.loca.lt"
    
    # Garder le script en vie
    Write-Host "🔄 Le serveur est en cours d'exécution..." -ForegroundColor Green
    Write-Host "💡 Appuyez sur Entrée pour arrêter le serveur" -ForegroundColor Yellow
    Read-Host
    
} catch {
    Write-Host "❌ Erreur: $_" -ForegroundColor Red
} finally {
    Write-Host "🛑 Arrêt du serveur..." -ForegroundColor Yellow
    
    # Arrêter les processus
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
    Get-Process -Name "lt" -ErrorAction SilentlyContinue | Stop-Process -Force
    
    Write-Host "✅ Serveur arrêté. Merci d'avoir utilisé CultureRadar !" -ForegroundColor Green
}
