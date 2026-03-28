# Development Guide

## Quick Reference

| Command | Purpose |
|---------|---------|
| `make install` | Install all dependencies |
| `make setup` | Full project setup (install + create .env) |
| `make dev` | Run both backend and frontend (development) |
| `make run-backend` | FastAPI backend only |
| `make run-frontend` | React frontend only |
| `make test` | Run all tests |
| `make test-backend` | Backend tests only |
| `make clean` | Remove cache and compiled files |

## Environment Setup

### Step 1: Get FRED API Key
1. Go to https://fred.stlouisfed.org
2. Sign up for free account
3. Navigate to API Keys section
4. Copy your API key

### Step 2: Create .env File
```bash
cp .env.example .env
# Edit .env and paste FRED_API_KEY=your_key_here
```

### Step 3: Install Dependencies
```bash
make install
```

## Development Workflow

### Local Development
```bash
# Terminal 1: Backend
make run-backend

# Terminal 2: Frontend
make run-frontend
```

- Backend: http://localhost:8000
- API Docs: http://localhost:8000/api/v1/docs
- Frontend: http://localhost:3000

### Testing
```bash
# All tests
make test

# Backend only
make test-backend

# Frontend only
make test-frontend
```

### Code Quality
```bash
# Lint backend
make lint-backend
```

## Docker Deployment

### Build Docker Images
```bash
docker-compose build
```

### Run in Docker
```bash
docker-compose up
```

- Backend: http://localhost:8000
- Frontend: http://localhost:3000

### Stop Docker
```bash
docker-compose down
```

## Troubleshooting

### Backend Won't Start

**Error**: `ModuleNotFoundError: No module named 'app'`
- Solution: Ensure you're running from `backend/` directory with venv activated

**Error**: `FRED_API_KEY not set in environment`
- Solution: Add `FRED_API_KEY=your_key` to `.env` file

**Error**: `Connection refused` when calling FRED API
- Solution: Check internet connection; FRED API might be temporarily down

### Frontend Won't Start

**Error**: `npm: command not found`
- Solution: Install Node.js from https://nodejs.org (v18+)

**Error**: `Port 3000 already in use`
- Solution: Kill process on port 3000 or change PORT in .env

**Error**: `API calls fail with CORS error`
- Solution: Ensure backend is running on port 8000; frontend correctly configured

### Tests Failing

**Backend tests fail**: `Insufficient data error`
- Cause: Sample data in test is too small
- Fix: Already handled in fixture; if persists, check test data generation

**Frontend tests fail**: `Cannot find module`
- Cause: Dependencies not installed
- Fix: Run `npm install` in frontend directory

## Adding Features

### Backend: New Service
1. Create file in `backend/app/services/new_service.py`
2. Implement class with methods
3. Add unit tests in `backend/tests/test_new_service.py`
4. Import and use in routes

### Backend: New Endpoint
1. Define schema in `backend/app/models/schemas.py`
2. Create route in `backend/app/routes/new_route.py`
3. Include router in `backend/app/main.py`: `app.include_router(new_route.router)`
4. Add integration test in `backend/tests/test_api.py`

### Frontend: New Component
1. Create file in `frontend/src/components/NewComponent.tsx`
2. Use Zustand store for state
3. Integrate in `App.tsx`
4. Add component tests

### Frontend: New Chart
1. Create component using `react-plotly.js` trace structure
2. Pass data from Zustand store
3. Handle loading and error states
4. Test with sample data

## Performance Optimization

### Backend
- **HMM training is fast**: 250 days, 3 states ≈ 0.5s
- **Bottleneck**: FRED API call (depends on network)
- **Caching**: Automatically caches for 24h

### Frontend
- **Plotly rendering**: 250 data points renders instantly
- **State updates**: Zustand batches; minimal re-renders
- **Bundle size**: ~3MB with Plotly; acceptable for desktop/modern browsers

## Security Considerations

### In Development
- `.env` contains sensitive data; never commit
- `.gitignore` prevents accidental commit

### For Production
1. **API Key Management**:
   - Use environment variable
   - Rotate regularly
   - Never hardcode in source

2. **CORS Configuration**:
   - Update `settings.cors_origins` for your domain
   - Example: `["https://yourdomain.com"]`

3. **Rate Limiting**:
   - Add rate limiting middleware to FastAPI
   - Implement exponential backoff for FRED API calls

4. **Input Validation**:
   - Pydantic schemas enforce types
   - Add field constraints for ranges

## Monitoring & Logging

### Backend Logging
- Add logging to `backend/app/main.py`:
  ```python
  import logging
  logging.basicConfig(level=logging.INFO)
  logger = logging.getLogger(__name__)
  ```

### Frontend Error Tracking
- Integrate Sentry or similar for JavaScript errors
- Log to console in development

## CI/CD Pipeline (Future)

Create `.github/workflows/test.yml`:
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run backend tests
        run: cd backend && pip install -r requirements.txt && pytest
      - name: Run frontend tests
        run: cd frontend && npm install && npm test
```

## Deployment Checklist

- [ ] `FRED_API_KEY` set via environment variable (not in code)
- [ ] `.env` file not committed to git
- [ ] All tests passing locally before deploy
- [ ] Docker images build and run successfully
- [ ] Updated CORS origins for your domain
- [ ] Configured environment variables for production
- [ ] Database backups in place (if persisting data)
- [ ] Monitoring and logging configured
- [ ] Health check endpoint responds
- [ ] Load tested under expected traffic

## Rollback Plan

If deployment fails:
1. Stop new containers
2. Restart previous version
3. Check logs for errors
4. Fix issues locally and re-test
5. Redeploy

## Support & Help

- **Backend Docs**: http://localhost:8000/api/v1/docs
- **Architecture**: See `docs/ARCHITECTURE.md`
- **HMM Approach**: See `docs/HMM_APPROACH.md`
- **Main README**: See `README.md`

---

**Maintained by**: Quant Analysis Team  
**Last Updated**: 2024  
**Version**: 1.0.0
