param([switch]$SkipConfirmation)

$ErrorActionPreference = "Stop"
Write-Host ""
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "  📦 LogiQuery — Cloud Run Deployment" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host ""

# Load .env
$envPath = "C:\Users\Aayush\.openclaw\workspace\hackathon-projects\track3-alloydb-agent\app\.env"
if (Test-Path $envPath) {
    Get-Content $envPath | ForEach-Object {
        if ($_ -match '^\s*([^#][^=]+)=(.*)$') {
            [System.Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim())
        }
    }
    Write-Host "  ✓ Loaded app/.env" -ForegroundColor Green
}

$PROJECT_ID = [System.Environment]::GetEnvironmentVariable("PROJECT_ID")
$ALLOYDB_HOST = [System.Environment]::GetEnvironmentVariable("ALLOYDB_HOST")
$ALLOYDB_PORT = [System.Environment]::GetEnvironmentVariable("ALLOYDB_PORT", "5432")
$ALLOYDB_USER = [System.Environment]::GetEnvironmentVariable("ALLOYDB_USER", "postgres")
$ALLOYDB_PASSWORD = [System.Environment]::GetEnvironmentVariable("ALLOYDB_PASSWORD")
$ALLOYDB_NAME = [System.Environment]::GetEnvironmentVariable("ALLOYDB_NAME", "postgres")
$MODEL = [System.Environment]::GetEnvironmentVariable("MODEL", "gemini-2.5-flash")
$REGION = "europe-west1"
$SERVICE_NAME = "logiquery-supply-chain"

Write-Host "📋 Configuration:" -ForegroundColor Green
Write-Host "  PROJECT_ID:    $($PROJECT_ID ? $PROJECT_ID : '(not set)')"
Write-Host "  ALLOYDB_HOST: $($ALLOYDB_HOST ? $ALLOYDB_HOST : '(not set)')"
Write-Host ""

# Validate
$missing = @()
if ([string]::IsNullOrWhiteSpace($PROJECT_ID)) { $missing += "PROJECT_ID" }
if ([string]::IsNullOrWhiteSpace($ALLOYDB_HOST)) { $missing += "ALLOYDB_HOST" }
if ([string]::IsNullOrWhiteSpace($ALLOYDB_PASSWORD)) { $missing += "ALLOYDB_PASSWORD" }

if ($missing.Count -gt 0) {
    Write-Host "  ❌ Missing: $($missing -join ', ')" -ForegroundColor Red
    Write-Host "  → Fill in app/.env first" -ForegroundColor Yellow
    Write-Host "  → Also ensure AlloyDB cluster exists + schema/seed loaded" -ForegroundColor Yellow
    exit 1
}

if (-not $SkipConfirmation) {
    $r = Read-Host "Deploy to Cloud Run? (y/N)"
    if ($r -ne "y" -and $r -ne "Y") { Write-Host "Aborted."; exit 0 }
}

Write-Host "🚀 Deploying to Cloud Run..." -ForegroundColor Cyan
Write-Host "  This takes 5-10 minutes..." -ForegroundColor Yellow

Push-Location "C:\Users\Aayush\.openclaw\workspace\hackathon-projects\track3-alloydb-agent"

gcloud run deploy $SERVICE_NAME `
    --source . `
    --region=$REGION `
    --allow-unauthenticated `
    --port=8080 `
    --memory=512Mi `
    --cpu=1 `
    --timeout=60 `
    --set-env-vars "ALLOYDB_HOST=$ALLOYDB_HOST" `
    --set-env-vars "ALLOYDB_PORT=$ALLOYDB_PORT" `
    --set-env-vars "ALLOYDB_USER=$ALLOYDB_USER" `
    --set-env-vars "ALLOYDB_PASSWORD=$ALLOYDB_PASSWORD" `
    --set-env-vars "ALLOYDB_NAME=$ALLOYDB_NAME" `
    --set-env-vars "PROJECT_ID=$PROJECT_ID" `
    --set-env-vars "MODEL=$MODEL" `
    --project=$PROJECT_ID

Pop-Location

Write-Host ""
Write-Host "==============================================" -ForegroundColor Green
Write-Host "  ✅ Deployment complete!" -ForegroundColor Green
Write-Host "==============================================" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next steps:" -ForegroundColor Cyan
Write-Host "  1. Copy the Cloud Run URL from the output above"
Write-Host "  2. Visit the URL to test"
Write-Host "  3. Submit to hackathon portal"
Write-Host ""
Write-Host "🧹 To delete later:" -ForegroundColor Yellow
Write-Host "  gcloud run services delete $SERVICE_NAME --region=$REGION --quiet"
Write-Host ""
