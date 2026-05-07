# 🚀 Quick Start Guide - XYZ Corp API

Panduan cepat untuk memulai development lokal dalam 5 menit.

---

## ⚡ Setup Lokal (5 Menit)

### Langkah 1: Clone Repository
```bash
git clone <repo-url>
cd xyz-corp-api
```

### Langkah 2: Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Langkah 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Langkah 4: Setup Environment
```bash
# Copy template
cp .env.example .env

# Edit .env (untuk lokal, bisa default)
# FLASK_ENV=development
# DATABASE_URL=sqlite:///xyz_corp.db
# SECRET_KEY=dev-secret
```

### Langkah 5: Run Server
```bash
# Option 1: Flask
flask run

# Option 2: Gunicorn
gunicorn app:app --reload

# Server running at: http://localhost:5000
```

---

## 🧪 Test API

### Health Check
```bash
curl http://localhost:5000/api/health
```

### Create Project
```bash
curl -X POST http://localhost:5000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My First Project",
    "owner": "me@example.com"
  }'
```

### Get All Projects
```bash
curl http://localhost:5000/api/projects
```

---

## 📚 Key Files

| File | Purpose |
|------|---------|
| `app.py` | Main Flask application |
| `models.py` | SQLAlchemy database models |
| `config.py` | Configuration management |
| `requirements.txt` | Python dependencies |
| `Procfile` | Production run command |

---

## 🔗 Documentation

- **Full README:** [README.md](README.md)
- **Deployment Guide:** [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- **Testing Guide:** [TESTING.md](TESTING.md)
- **API Endpoints:** [API Documentation](#api-docs)

---

## 🐛 Common Issues

### Issue: Module not found
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: Port 5000 already in use
```bash
# Use different port
flask run --port 5001

# Or kill process on port 5000
# Windows: netstat -ano | findstr :5000
# Linux: lsof -ti:5000 | xargs kill -9
```

### Issue: Database not found
```bash
# Create database
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

---

## 📊 API Endpoints Quick Reference

### Projects
```
GET    /api/projects          - List projects
POST   /api/projects          - Create project
GET    /api/projects/<id>     - Get project
PUT    /api/projects/<id>     - Update project
DELETE /api/projects/<id>     - Delete project
```

### Tasks
```
GET    /api/projects/<id>/tasks  - List tasks
POST   /api/tasks                 - Create task
GET    /api/tasks/<id>            - Get task
PUT    /api/tasks/<id>            - Update task
DELETE /api/tasks/<id>            - Delete task
```

### Monitoring
```
GET    /api/health   - Health check
GET    /api/metrics  - System metrics
GET    /api/stats    - Project statistics
```

---

## 🚀 Next Steps

1. ✅ Create first project
2. ✅ Add tasks to project
3. ✅ Read testing guide
4. ✅ Deploy to Railway
5. ✅ Setup monitoring

---

**Happy coding! 🎉**
