# Deployment Guide

## Overview
This guide covers deploying SongScribe to production environments.

## Prerequisites
- GitHub repository
- Accounts for:
  - Vercel (frontend)
  - Fly.io or Render (backend/worker)
  - Neon or Supabase (database)
  - Cloudflare R2 or AWS S3 (object storage)
  - Upstash (Redis)

## Frontend Deployment (Vercel)

1. **Connect Repository**
   - Go to Vercel dashboard
   - Import GitHub repository
   - Select `apps/web` as root directory

2. **Environment Variables**
   ```
   NEXT_PUBLIC_API_URL=https://your-api-domain.com
   NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=your_key
   CLERK_SECRET_KEY=your_secret
   ```

3. **Build Settings**
   - Framework: Next.js
   - Build Command: `cd apps/web && pnpm build`
   - Output Directory: `apps/web/.next`

4. **Deploy**
   - Vercel will auto-deploy on push to main
   - Or manually trigger from dashboard

## Backend Deployment (Fly.io)

1. **Install Fly CLI**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login**
   ```bash
   fly auth login
   ```

3. **Create App**
   ```bash
   cd apps/api
   fly launch
   ```

4. **Set Environment Variables**
   ```bash
   fly secrets set DATABASE_URL=postgresql://...
   fly secrets set REDIS_URL=redis://...
   fly secrets set S3_ENDPOINT=...
   fly secrets set S3_BUCKET=...
   fly secrets set S3_ACCESS_KEY=...
   fly secrets set S3_SECRET_KEY=...
   ```

5. **Deploy**
   ```bash
   fly deploy
   ```

## Worker Deployment (Fly.io)

1. **Create Worker App**
   ```bash
   cd apps/worker
   fly launch --name songscribe-worker
   ```

2. **Set Environment Variables** (same as API)

3. **Deploy**
   ```bash
   fly deploy
   ```

## Database Setup (Neon)

1. **Create Database**
   - Go to Neon dashboard
   - Create new project
   - Copy connection string

2. **Run Migrations**
   ```bash
   # Using psql or Neon CLI
   psql $DATABASE_URL < infra/migrations/001_initial_schema.sql
   ```

## Object Storage (Cloudflare R2)

1. **Create Bucket**
   - Go to Cloudflare dashboard
   - Create R2 bucket
   - Generate API tokens

2. **Configure CORS**
   - Allow uploads from your frontend domain

## Redis Setup (Upstash)

1. **Create Database**
   - Go to Upstash dashboard
   - Create Redis database
   - Copy connection URL

## CI/CD Configuration

GitHub Actions workflows are already configured in `.github/workflows/ci.yml`.

For production deployments, add:
- Deployment workflows
- Environment-specific secrets
- Automated testing before deployment

## Monitoring

### Recommended Tools
- **Sentry**: Error tracking
- **Vercel Analytics**: Frontend analytics
- **Fly.io Metrics**: Backend metrics
- **Upstash Metrics**: Redis metrics

### Setup Sentry
1. Create Sentry project
2. Add DSN to environment variables
3. Install SDK in frontend/backend

## Security Checklist

- [ ] All secrets in environment variables
- [ ] CORS properly configured
- [ ] Rate limiting enabled
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (using ORM)
- [ ] XSS prevention (React auto-escapes)
- [ ] HTTPS enabled everywhere
- [ ] Database backups configured
- [ ] Logging and monitoring set up

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check DATABASE_URL format
   - Verify network access
   - Check firewall rules

2. **Worker Not Processing Jobs**
   - Verify Redis connection
   - Check worker logs
   - Ensure Celery is running

3. **Upload Failures**
   - Check S3 credentials
   - Verify bucket permissions
   - Check CORS settings

4. **Frontend API Errors**
   - Verify NEXT_PUBLIC_API_URL
   - Check CORS on backend
   - Verify authentication

## Rollback Procedure

1. **Frontend**: Use Vercel dashboard to rollback
2. **Backend**: `fly releases` then `fly releases rollback <release-id>`
3. **Database**: Restore from backup if needed

## Scaling

### Horizontal Scaling
- Add more worker instances: `fly scale count 3`
- Use load balancer for API (Fly.io handles this)

### Vertical Scaling
- Increase VM size: `fly scale vm shared-cpu-2x`
- Upgrade database plan

### Cost Optimization
- Use spot instances for workers
- Enable auto-scaling
- Monitor usage and optimize
