# 🛡️ AI Deepfake Detection Platform

Complete deepfake detection system with RetinaFace, XceptionNet, RawNet2, and LLaMA-2.

## 🚀 QUICK START (Windows)

### Step 1: Setup

```cmd
REM Run the setup script
setup.bat
```

### Step 2: Copy Your Model Files

Place your downloaded models here:
```
models/
├── xception/
│   └── xception.pth              ← Your XceptionNet file
├── rawnet2/
│   └── pre_trained_DF_RawNet2.pth ← Your RawNet2 file
└── syncnet/
    └── syncnet_v2.model           ← Your SyncNet file (optional)
```

### Step 3: Configure

Edit `.env` file:
- Set `POSTGRES_PASSWORD` to your PostgreSQL password
- Everything else is pre-configured for Windows

### Step 4: Install Prerequisites

**Redis** (pick one):
- Option A: WSL Ubuntu → `sudo apt install redis-server && sudo service redis-server start`
- Option B: Docker → `docker run -d -p 6379:6379 redis:alpine`
- Option C: Windows Native → Download from https://github.com/tporadowski/redis/releases

**Ollama** (for LLaMA-2):
```cmd
REM Download from https://ollama.ai/download/windows
REM After installation:
ollama pull llama2:7b
```

**PostgreSQL Database**:
```sql
-- Open psql and run:
CREATE DATABASE deepfake_detection;
```

### Step 5: Run

**Terminal 1 - Flask:**
```cmd
venv\Scripts\activate
python run.py
```

**Terminal 2 - Celery:**
```cmd
venv\Scripts\activate
celery -A app.celery worker --loglevel=info --pool=solo
```

**Open:** http://localhost:5000

---

## 📋 What You Need

✅ Python 3.10+  
✅ PostgreSQL (you have it)  
✅ Redis server  
✅ Ollama (for LLaMA-2)  
✅ NVIDIA GPU (you have it) - CUDA will auto-detect  
✅ Your model files  

---

## 🎯 Features

- Upload images, videos, or audio files
- Real-time analysis progress tracking
- Multi-modal AI analysis:
  - Visual: RetinaFace + XceptionNet
  - Audio: RawNet2
  - Explanation: LLaMA-2
- Results with authenticity scores
- RESTful API
- Async processing with Celery

---

## 📁 Project Structure

```
deepfake-platform/
├── app/
│   ├── __init__.py          # Flask app
│   ├── models.py            # Database models
│   ├── routes.py            # Web & API routes
│   └── models/
│       └── ai_models.py     # AI model integrations
├── workers/
│   ├── tasks.py             # Celery tasks
│   └── analyzer.py          # Main analyzer
├── config/
│   └── config.py            # Configuration
├── models/                  # AI model files (place here)
├── run.py                   # Main entry point
├── requirements.txt         # Dependencies
├── setup.bat                # Setup script
└── .env                     # Configuration
```

---

## 🔧 Configuration

All settings in `.env`:

```env
# For Windows + PostgreSQL + GPU
USE_SQLITE=False
USE_GPU=True
USE_OLLAMA=True

# Set your PostgreSQL password
POSTGRES_PASSWORD=your_password
```

---

## 🧪 Testing

After setup, test with:

1. Go to http://localhost:5000
2. Upload a test image
3. Check job status page
4. View results when complete

---

## 📡 API Usage

```python
import requests

# Upload file
files = {'file': open('test.jpg', 'rb')}
response = requests.post('http://localhost:5000/api/analyze', files=files)
job_id = response.json()['job_id']

# Check status
status = requests.get(f'http://localhost:5000/api/job/{job_id}/status')
print(status.json())

# Get results (when completed)
results = requests.get(f'http://localhost:5000/api/job/{job_id}/results')
print(results.json())
```

---

## 🆘 Troubleshooting

### "Redis connection refused"
```cmd
REM Make sure Redis is running
redis-cli ping
REM Should return: PONG
```

### "Database connection error"
- Check PostgreSQL is running
- Verify password in `.env`
- Make sure database exists: `CREATE DATABASE deepfake_detection;`

### "CUDA out of memory"
Edit `.env`:
```env
USE_GPU=False
BATCH_SIZE=4
```

### "Model file not found"
- Check files are in correct locations
- File names must match exactly
- RetinaFace auto-downloads (no file needed)

### "Ollama not responding"
```cmd
REM Make sure Ollama is running
ollama list
REM Should show llama2:7b
```

---

## 🎓 Next Steps

1. ✅ Run setup.bat
2. ✅ Copy model files
3. ✅ Configure .env
4. ✅ Start Redis & Ollama
5. ✅ Run Flask & Celery
6. ✅ Test with sample file

---

## 💡 Tips

- First run downloads RetinaFace (~100MB) - be patient
- GPU mode is 10-20x faster than CPU
- Use SQLite for quick testing: `USE_SQLITE=True`
- Check logs in `logs/app.log`

---

Made with ❤️ using Python, Flask, Celery, PyTorch, and AI
