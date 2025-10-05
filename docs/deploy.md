# Deployment Guide

This document outlines the steps to deploy the Microgrid Trade Simulator to various cloud platforms.

## Backend Deployment

### Option 1: Deploy to Render

1. **Create a Render account**
   - Sign up at [render.com](https://render.com)

2. **Create a new Web Service**
   - Click "New +" and select "Web Service"
   - Connect your GitHub repository
   - Select the repository containing your project

3. **Configure the service**
   - Name: `microgrid-trade-sim-backend`
   - Root Directory: `backend` (if your backend is in a subdirectory)
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:$PORT`
   - Select the appropriate plan (Free tier works for demos)

4. **Set environment variables**
   - Add any required environment variables:
     - `PORT`: Automatically set by Render
     - `FRONTEND_ORIGIN`: URL of your frontend (e.g., `https://your-app.vercel.app`)

5. **Deploy**
   - Click "Create Web Service"
   - Wait for the build and deployment to complete

### Option 2: Deploy to Fly.io

1. **Install Fly CLI**
   ```bash
   # macOS
   brew install flyctl
   # Linux
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login to Fly.io**
   ```bash
   fly auth login
   ```

3. **Initialize the app**
   ```bash
   cd backend
   fly launch --name microgrid-trade-sim-backend
   ```
   - Follow the prompts to configure your app
   - Select the region closest to your users

4. **Create a fly.toml file** (if not created automatically)
   ```toml
   app = "microgrid-trade-sim-backend"
   
   [build]
     dockerfile = "Dockerfile"
   
   [env]
     PORT = "8000"
     FRONTEND_ORIGIN = "https://your-app.vercel.app"
   
   [http_service]
     internal_port = 8000
     force_https = true
     auto_stop_machines = true
     auto_start_machines = true
     min_machines_running = 0
   ```

5. **Deploy the app**
   ```bash
   fly deploy
   ```

## Frontend Deployment to Vercel

1. **Create a Vercel account**
   - Sign up at [vercel.com](https://vercel.com)

2. **Install Vercel CLI (optional)**
   ```bash
   npm install -g vercel
   ```

3. **Deploy via Vercel Dashboard**
   - Go to [vercel.com/dashboard](https://vercel.com/dashboard)
   - Click "Add New" > "Project"
   - Import your GitHub repository
   - Configure project:
     - Framework Preset: Vite
     - Root Directory: `frontend` (if your frontend is in a subdirectory)
     - Build Command: `npm run build`
     - Output Directory: `dist`

4. **Set environment variables**
   - Add the following environment variables:
     - `VITE_API_BASE_URL`: URL of your backend API (e.g., `https://microgrid-trade-sim-backend.onrender.com`)

5. **Deploy**
   - Click "Deploy"
   - Wait for the build and deployment to complete

6. **Configure custom domain (optional)**
   - Go to Project Settings > Domains
   - Add your custom domain and follow the instructions

## Dockerfile Improvements for Production

Replace your existing Dockerfile with the following optimized version:

```dockerfile
# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Use Gunicorn with Uvicorn workers for production
CMD gunicorn -k uvicorn.workers.UvicornWorker app.main:app \
    --workers 4 \
    --bind 0.0.0.0:${PORT} \
    --log-level info \
    --access-logfile - \
    --error-logfile -
```

Make sure to add `gunicorn` to your `requirements.txt` file:

```
fastapi>=0.100.0
uvicorn>=0.22.0
gunicorn>=21.2.0
pandas>=2.0.0
scikit-learn>=1.3.0
joblib>=1.3.0
python-dotenv>=1.0.0
pytest>=7.4.0
```

## Continuous Deployment

For both Render and Vercel, you can set up continuous deployment:

1. **Connect your GitHub repository**
2. **Configure automatic deployments**
   - Set the branch to deploy from (e.g., `main`)
   - Enable auto-deploy on push

This will automatically deploy your application whenever you push changes to the specified branch.

## Environment Configuration

For production deployments, ensure you:

1. **Set appropriate CORS settings**
   - Update `backend/app/main.py` to use the `FRONTEND_ORIGIN` environment variable
   - Ensure CORS is properly configured for your production domains

2. **Configure logging**
   - Set up proper logging for production environments
   - Consider using a logging service for monitoring

3. **Set up monitoring**
   - Consider adding health check endpoints
   - Set up alerts for service disruptions
