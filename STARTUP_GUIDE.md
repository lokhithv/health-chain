# HealthChain - Complete Startup Guide

## Prerequisites
- Node.js (v16+)
- Python (v3.8+)
- Git

## Project Structure
```
healthchain/
├── healthchain-frontend/     (React + Vite)
├── private-blockchain/       (Python FastAPI backend)
├── fitness-api-service/      (Node.js fitness service)
└── document-verification-service/ (Python document service)
```

---

## STEP 1: Frontend Setup (React + Vite)

### 1.1 Navigate to frontend directory
```bash
cd healthchain-frontend
```

### 1.2 Install dependencies
```bash
npm install
```

### 1.3 Configure environment
Check `.env` file has:
```
VITE_API_URL=http://localhost:8000
VITE_BLOCKCHAIN_URL=http://localhost:8000
```

### 1.4 Start development server
```bash
npm run dev
```
Frontend runs at: **http://localhost:5173**

---

## STEP 2: Blockchain Backend Setup (Python FastAPI)

### 2.1 Navigate to blockchain directory
```bash
cd private-blockchain
```

### 2.2 Create virtual environment
```bash
python -m venv venv
```

### 2.3 Activate virtual environment
**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 2.4 Install dependencies
```bash
pip install -r requirements.txt
```

### 2.5 Configure environment
Create `.env` file:
```
DATABASE_URL=sqlite:///healthchain.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 2.6 Initialize database
```bash
python -c "from app.core.database import init_db; init_db()"
```

### 2.7 Start blockchain server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Backend runs at: **http://localhost:8000**

---

## STEP 3: Fitness API Service (Node.js)

### 3.1 Navigate to fitness service directory
```bash
cd fitness-api-service
```

### 3.2 Install dependencies
```bash
npm install
```

### 3.3 Configure environment
Check `.env` file:
```
PORT=3001
BLOCKCHAIN_API=http://localhost:8000
```

### 3.4 Start fitness service
```bash
npm start
```
Service runs at: **http://localhost:3001**

---

## STEP 4: Document Verification Service (Python)

### 4.1 Navigate to document service directory
```bash
cd document-verification-service
```

### 4.2 Create virtual environment
```bash
python -m venv venv
```

### 4.3 Activate virtual environment
**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 4.4 Install dependencies
```bash
pip install -r requirements.txt
```

### 4.5 Configure environment
Check `.env` file:
```
DATABASE_URL=sqlite:///documents.db
BLOCKCHAIN_API=http://localhost:8000
```

### 4.6 Start document service
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```
Service runs at: **http://localhost:8001**

---

## QUICK START (All Services at Once)

### Terminal 1 - Frontend
```bash
cd healthchain-frontend
npm run dev
```

### Terminal 2 - Blockchain Backend
```bash
cd private-blockchain
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 3 - Fitness Service
```bash
cd fitness-api-service
npm start
```

### Terminal 4 - Document Service
```bash
cd document-verification-service
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

---

## Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:5173 | Main website |
| Blockchain API | http://localhost:8000 | Backend API |
| Blockchain Docs | http://localhost:8000/docs | API documentation |
| Fitness Service | http://localhost:3001 | Fitness tracking |
| Document Service | http://localhost:8001 | Document verification |

---

## Troubleshooting

### Port Already in Use
```bash
# Find process using port
lsof -i :5173  # Mac/Linux
netstat -ano | findstr :5173  # Windows

# Kill process
kill -9 <PID>  # Mac/Linux
taskkill /PID <PID> /F  # Windows
```

### Database Issues
```bash
# Reset database
rm healthchain.db
python -c "from app.core.database import init_db; init_db()"
```

### Dependencies Issues
```bash
# Clear cache and reinstall
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

---

## Features Implemented

✅ Beautiful landing page with modern UI
✅ User authentication & registration
✅ Blockchain integration
✅ Fitness device tracking
✅ Document verification
✅ Claims management
✅ Policy management
✅ Wellness rewards system
✅ MetaMask wallet integration

---

## Next Steps

1. Open http://localhost:5173 in browser
2. Register a new account
3. Connect MetaMask wallet
4. Link fitness devices
5. Start earning wellness points
