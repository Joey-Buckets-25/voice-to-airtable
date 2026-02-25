#!/bin/bash

# Voice to Airtable - Deployment Script
# This script automates the deployment process

set -e

echo "🎙️  Voice to Airtable - Deployment Script"
echo "=========================================="
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Error: gcloud CLI not found"
    echo "📥 Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

echo "✅ gcloud CLI found"
echo ""

# Check if configuration file exists
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found"
    echo "📝 Create .env file with your credentials:"
    echo ""
    echo "OPENAI_API_KEY=your_openai_key_here"
    echo "AIRTABLE_TOKEN=your_airtable_token_here"
    echo "AIRTABLE_BASE_ID=your_base_id_here"
    echo "TABLE_ID_TASKS=your_tasks_table_id_here"
    echo "TABLE_ID_PROJECTS=your_projects_table_id_here"
    echo "TABLE_ID_IDEAS=your_ideas_table_id_here"
    echo ""
    exit 1
fi

# Load environment variables
source .env

# Verify required variables
if [ -z "$OPENAI_API_KEY" ] || [ -z "$AIRTABLE_TOKEN" ] || [ -z "$AIRTABLE_BASE_ID" ]; then
    echo "❌ Error: Missing required environment variables in .env"
    exit 1
fi

echo "✅ Environment variables loaded"
echo ""

# Get project ID
PROJECT_ID=$(gcloud config get-value project 2>/dev/null)

if [ -z "$PROJECT_ID" ]; then
    echo "❌ Error: No gcloud project set"
    echo "Run: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi

echo "🔧 Deploying to project: $PROJECT_ID"
echo "🌍 Region: us-central1"
echo ""

read -p "Continue with deployment? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Deployment cancelled"
    exit 1
fi

echo ""
echo "📦 Deploying Cloud Function..."
echo ""

# Navigate to src directory
cd src

# Deploy function
gcloud functions deploy process-voice-note \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=process_voice_note \
  --trigger-http \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY="$OPENAI_API_KEY",AIRTABLE_TOKEN="$AIRTABLE_TOKEN",AIRTABLE_BASE_ID="$AIRTABLE_BASE_ID",TABLE_ID_TASKS="$TABLE_ID_TASKS",TABLE_ID_PROJECTS="$TABLE_ID_PROJECTS",TABLE_ID_IDEAS="$TABLE_ID_IDEAS" \
  --memory=512MB \
  --timeout=120s \
  --max-instances=10

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Deployment successful!"
    echo ""
    echo "📍 Your function URL:"
    FUNCTION_URL=$(gcloud functions describe process-voice-note --region=us-central1 --gen2 --format="value(serviceConfig.uri)")
    echo "$FUNCTION_URL"
    echo ""
    echo "📋 Next steps:"
    echo "1. Copy the URL above"
    echo "2. Edit src/upload_interface.html and replace CLOUD_FUNCTION_URL"
    echo "3. Deploy to Firebase: firebase deploy --only hosting"
    echo "4. Test on your phone"
    echo ""
else
    echo ""
    echo "❌ Deployment failed"
    echo "🔍 Check the error messages above"
    echo ""
fi
