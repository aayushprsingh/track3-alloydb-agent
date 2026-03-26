#!/usr/bin/env bash
# =============================================================================
# LogiQuery — Deploy to Google Cloud Run (Bash / Linux / Mac / Cloud Shell)
# =============================================================================
# Usage:
#   bash deploy.sh
#
# Prerequisites:
#   - AlloyDB cluster created + schema/seed loaded
#   - Public IP enabled on AlloyDB
#   - .env file in app/ filled with ALLOYDB_HOST, ALLOYDB_PASSWORD, etc.
# =============================================================================

set -e

echo "=============================================="
echo "📦 LogiQuery — Cloud Run Deployment"
echo "=============================================="
echo ""

# Load env vars from app/.env
if [ -f app/.env ]; then
    set -a
    source <(grep -v '^#' app/.env | grep -v '^$')
    set +a
    echo "  ✓ Loaded app/.env"
fi

PROJECT_ID=${PROJECT_ID:-$(gcloud config get-value project 2>/dev/null)}
REGION=${REGION:-europe-west1}
SERVICE_NAME=logiquery-supply-chain

echo "📋 Configuration:"
echo "  PROJECT_ID:    $PROJECT_ID"
echo "  ALLOYDB_HOST: $ALLOYDB_HOST"
echo "  REGION:       $REGION"
echo ""

# Validate
MISSING=""
[ -z "$PROJECT_ID" ] && MISSING="$MISSING PROJECT_ID"
[ -z "$ALLOYDB_HOST" ] && MISSING="$MISSING ALLOYDB_HOST"
[ -z "$ALLOYDB_PASSWORD" ] && MISSING="$MISSING ALLOYDB_PASSWORD"

if [ -n "$MISSING" ]; then
    echo "  ❌ Missing:$MISSING"
    echo "  → Fill in app/.env first"
    echo "  → Also: create AlloyDB cluster + load sql/schema.sql + sql/seed.sql"
    exit 1
fi

echo "⚠️  Deploy to Cloud Run? (y/N)"
read -r response
if [ "$response" != "y" ] && [ "$response" != "Y" ]; then
    echo "Aborted."
    exit 0
fi

echo ""
echo "🚀 Deploying to Cloud Run..."
echo "  This takes 5-10 minutes..."

gcloud run deploy "$SERVICE_NAME" \
    --source . \
    --region="$REGION" \
    --allow-unauthenticated \
    --port=8080 \
    --memory=512Mi \
    --cpu=1 \
    --timeout=60 \
    --set-env-vars "ALLOYDB_HOST=$ALLOYDB_HOST" \
    --set-env-vars "ALLOYDB_PORT=${ALLOYDB_PORT:-5432}" \
    --set-env-vars "ALLOYDB_USER=${ALLOYDB_USER:-postgres}" \
    --set-env-vars "ALLOYDB_PASSWORD=$ALLOYDB_PASSWORD" \
    --set-env-vars "ALLOYDB_NAME=${ALLOYDB_NAME:-postgres}" \
    --set-env-vars "PROJECT_ID=$PROJECT_ID" \
    --set-env-vars "MODEL=${MODEL:-gemini-2.5-flash}" \
    --project="$PROJECT_ID"

echo ""
echo "=============================================="
echo "✅ Deployment complete!"
echo "=============================================="
echo ""
echo "📋 Next steps:"
echo "  1. Copy the Cloud Run URL from the output above"
echo "  2. Visit the URL to test the web UI"
echo "  3. Submit the URL to the hackathon portal"
echo ""
echo "🧹 To delete later:"
echo "  gcloud run services delete $SERVICE_NAME --region=$REGION --quiet"
echo ""
