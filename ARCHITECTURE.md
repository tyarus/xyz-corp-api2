# 🏗️ Architecture & Infrastructure Design

Dokumentasi lengkap desain arsitektur XYZ Corp Project Management API.

---

## 📐 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Applications                     │
│  (Web Browser, Mobile App, Desktop Client, 3rd Party API)   │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTPS
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                     Railway.app                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │            Load Balancer + Reverse Proxy               │ │
│  │          (Automatic by Railway)                        │ │
│  └──────────────────┬─────────────────────────────────────┘ │
│                    │                                         │
│  ┌─────────────────▼──────────────────────────────────┐    │
│  │   Flask Application (Gunicorn WSGI Server)         │    │
│  │   ┌──────────────────────────────────────────────┐ │    │
│  │   │  app.py - Main Flask Application             │ │    │
│  │   │  - Route handlers                            │ │    │
│  │   │  - Request processing                        │ │    │
│  │   │  - Error handling                            │ │    │
│  │   └──────────────────────────────────────────────┘ │    │
│  │   ┌──────────────────────────────────────────────┐ │    │
│  │   │  Middleware                                  │ │    │
│  │   │  - CORS                                      │ │    │
│  │   │  - Rate Limiting                            │ │    │
│  │   │  - Logging                                  │ │    │
│  │   └──────────────────────────────────────────────┘ │    │
│  │   ┌──────────────────────────────────────────────┐ │    │
│  │   │  Models (SQLAlchemy ORM)                     │ │    │
│  │   │  - Project                                   │ │    │
│  │   │  - Task                                      │ │    │
│  │   └──────────────────────────────────────────────┘ │    │
│  └────────────────────┬────────────────────────────────┘    │
│                       │                                      │
│  ┌────────────────────▼────────────────────────────────┐    │
│  │         PostgreSQL Database (Railway Plugin)        │    │
│  │  ┌─────────────────┐  ┌──────────────────────────┐ │    │
│  │  │   Projects      │  │   Tasks                  │ │    │
│  │  │  - id (UUID)    │  │  - id (UUID)             │ │    │
│  │  │  - name         │  │  - project_id (FK)       │ │    │
│  │  │  - description  │  │  - title                 │ │    │
│  │  │  - status       │  │  - status                │ │    │
│  │  │  - owner        │  │  - priority              │ │    │
│  │  │  - timestamps   │  │  - assigned_to           │ │    │
│  │  │  - due_date     │  │  - timestamps            │ │    │
│  │  └─────────────────┘  │  - completion_percentage │ │    │
│  │                       └──────────────────────────┘ │    │
│  │                                                    │    │
│  │  Indexes:                                          │    │
│  │  - projects(id), (status), (created_at)           │    │
│  │  - tasks(id), (project_id), (status), (created_at)│    │
│  └────────────────────────────────────────────────────┘    │
│                                                             │
│  ┌────────────────────────────────────────────────────┐    │
│  │         Monitoring & Logging (Railway)             │    │
│  │  - CPU/Memory metrics                              │    │
│  │  - Request logs                                    │    │
│  │  - Error tracking                                 │    │
│  │  - Health check probes                            │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              External Monitoring (UptimeRobot)              │
│  - Health checks every 5 minutes                            │
│  - Email/Slack alerts                                       │
│  - Uptime reporting                                         │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Request Flow Diagram

```
┌─────────────────────────────────────────────┐
│  Client Request (HTTPS)                     │
│  GET /api/projects?status=active            │
└────────────────┬────────────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │ Railway Router │
        │ (Reverse Proxy)│
        └────────┬───────┘
                 │
                 ▼
    ┌────────────────────────┐
    │ CORS Middleware        │
    │ Check origin allowed   │
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ Rate Limiter           │
    │ Check rate limit (50/h)│
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ Flask Route Handler    │
    │ get_projects()         │
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ Build Query            │
    │ Filter: status=active  │
    │ Pagination: p1, pp20   │
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ Execute SQL Query      │
    │ PostgreSQL             │
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ Serialize Response     │
    │ Convert to JSON        │
    └────────┬───────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ Add Response Headers   │
    │ Content-Type: JSON     │
    │ Access-Control-*       │
    └────────┬───────────────┘
             │
             ▼
┌─────────────────────────────────────────────┐
│  HTTP 200 Response (JSON)                   │
│  {                                          │
│    "success": true,                         │
│    "data": [...],                           │
│    "pagination": {...}                      │
│  }                                          │
└─────────────────────────────────────────────┘
```

---

## 🏢 Component Architecture

### 1. **Application Layer (app.py)**

```
app.py
├── Flask Application Setup
│   ├── Initialize Flask
│   ├── Load Configuration
│   └── Initialize Extensions (db, CORS, limiter)
│
├── Error Handlers
│   ├── 400 Bad Request
│   ├── 404 Not Found
│   └── 500 Internal Error
│
├── Health Endpoints
│   ├── /api/health - Health check
│   └── /api/metrics - System metrics
│
├── Project Endpoints
│   ├── GET /api/projects
│   ├── POST /api/projects
│   ├── GET /api/projects/<id>
│   ├── PUT /api/projects/<id>
│   └── DELETE /api/projects/<id>
│
├── Task Endpoints
│   ├── GET /api/projects/<id>/tasks
│   ├── POST /api/tasks
│   ├── GET /api/tasks/<id>
│   ├── PUT /api/tasks/<id>
│   └── DELETE /api/tasks/<id>
│
├── Statistics Endpoints
│   └── GET /api/stats
│
└── Root Endpoints
    ├── GET / - API documentation
    └── GET /api - API root
```

### 2. **Data Layer (models.py)**

```
models.py
├── Project Model
│   ├── id (UUID Primary Key)
│   ├── name (String, indexed)
│   ├── description (Text)
│   ├── status (String, indexed)
│   ├── owner (String)
│   ├── created_at (DateTime, indexed)
│   ├── updated_at (DateTime)
│   ├── due_date (DateTime)
│   └── Relationships
│       └── tasks (One-to-Many)
│
└── Task Model
    ├── id (UUID Primary Key)
    ├── project_id (UUID FK)
    ├── title (String)
    ├── description (Text)
    ├── status (String, indexed)
    ├── priority (String)
    ├── assigned_to (String)
    ├── created_at (DateTime, indexed)
    ├── updated_at (DateTime)
    ├── due_date (DateTime)
    ├── completion_percentage (Integer)
    └── Relationships
        └── project (Many-to-One)
```

### 3. **Configuration Layer (config.py)**

```
config.py
├── Base Configuration
│   ├── SECRET_KEY
│   ├── DATABASE_URI
│   ├── CORS_ORIGINS
│   └── SQLALCHEMY settings
│
├── Development Config
│   ├── DEBUG = True
│   ├── SQLite database
│   └── Verbose logging
│
├── Production Config
│   ├── DEBUG = False
│   ├── PostgreSQL
│   ├── HTTPS enforcement
│   └── Secure cookies
│
└── Testing Config
    ├── In-memory database
    └── Disable CSRF
```

---

## 📊 Database Design

### Entity Relationship Diagram

```
┌──────────────────────┐         ┌──────────────────────┐
│      Projects        │ 1    ∞  │       Tasks          │
├──────────────────────┤───◄─────┼──────────────────────┤
│ id (PK)              │         │ id (PK)              │
│ name                 │         │ project_id (FK)      │
│ description          │         │ title                │
│ status               │         │ description          │
│ owner                │         │ status               │
│ created_at           │         │ priority             │
│ updated_at           │         │ assigned_to          │
│ due_date             │         │ created_at           │
│                      │         │ updated_at           │
│ Indexes:             │         │ due_date             │
│ - status             │         │ completion_percentage│
│ - created_at         │         │                      │
│ - owner              │         │ Indexes:             │
│                      │         │ - project_id         │
│                      │         │ - status             │
│                      │         │ - created_at         │
└──────────────────────┘         └──────────────────────┘
```

### Schema SQL

```sql
-- Projects Table
CREATE TABLE projects (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    status VARCHAR(50) DEFAULT 'active',
    owner VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    due_date TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    INDEX idx_owner (owner)
);

-- Tasks Table
CREATE TABLE tasks (
    id VARCHAR(36) PRIMARY KEY,
    project_id VARCHAR(36) NOT NULL,
    title VARCHAR(300) NOT NULL,
    description TEXT,
    status VARCHAR(50) DEFAULT 'todo',
    priority VARCHAR(20) DEFAULT 'medium',
    assigned_to VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    due_date TIMESTAMP,
    completion_percentage INTEGER DEFAULT 0,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    INDEX idx_project_id (project_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);
```

---

## 🔐 Security Architecture

### Security Layers

```
┌─────────────────────────────────────────────┐
│ Layer 1: Transport Security                 │
│ - HTTPS/TLS (Railway managed)               │
│ - HTTP → HTTPS redirect                     │
│ - Certificate auto-renewal                  │
└─────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│ Layer 2: Application Security               │
│ - CORS validation                           │
│ - Rate limiting                             │
│ - Input validation                          │
│ - SQL injection prevention (ORM)            │
└─────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│ Layer 3: Data Security                      │
│ - Environment variables (Railway config)    │
│ - No secrets in code                        │
│ - Secure database connection                │
│ - Connection pooling                        │
└─────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────┐
│ Layer 4: Access Control                     │
│ - (Future) JWT authentication               │
│ - (Future) Role-based access control        │
│ - (Future) Resource-level permissions       │
└─────────────────────────────────────────────┘
```

---

## 📈 Scalability Design

### Current Setup (Railway Free Tier)

```
┌─────────────────────────────────────────┐
│     Railway.app Free Tier               │
├─────────────────────────────────────────┤
│ CPU: 0.5 shared                         │
│ RAM: 500 MB                             │
│ Disk: 4 GB                              │
│ Bandwidth: Limited                      │
│ Concurrent: ~100-200 users              │
│ RPS: ~50-100 requests/sec               │
└─────────────────────────────────────────┘
```

### Scaling to Production

```
┌─────────────────────────────────────────┐
│     Railway.app Pro/Enterprise          │
├─────────────────────────────────────────┤
│ CPU: 2+ CPU cores                       │
│ RAM: 2-8 GB                             │
│ Disk: 50+ GB                            │
│ Auto-scaling: Yes                       │
│ Concurrent: 1000+ users                 │
│ RPS: 1000+ requests/sec                 │
│                                         │
│ Multiple Instances:                     │
│ - Load balancer (Railway)               │
│ - Multiple app containers               │
│ - Connection pooling                    │
│ - Read replicas for DB                  │
│ - Redis cache layer (optional)           │
└─────────────────────────────────────────┘
```

---

## 🔄 Deployment Pipeline

### CI/CD Flow

```
┌──────────────────┐
│  Developer       │
│  Local Machine   │
└────────┬─────────┘
         │
         ▼
    ┌─────────────────┐
    │ git push main   │
    │ to GitHub       │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────────────┐
    │ GitHub Webhook          │
    │ Notify Railway          │
    └────────┬────────────────┘
             │
             ▼
    ┌──────────────────────────────┐
    │ Railway Build                │
    │ 1. Detect buildpack          │
    │ 2. Install dependencies      │
    │ 3. Build Docker image        │
    └────────┬─────────────────────┘
             │
             ▼
    ┌──────────────────────────────┐
    │ Railway Deploy               │
    │ 1. Start new container       │
    │ 2. Run migrations (if needed)│
    │ 3. Health check              │
    │ 4. Switch traffic            │
    │ 5. Keep old container (5min) │
    └────────┬─────────────────────┘
             │
             ▼
    ┌──────────────────────────────┐
    │ Live Production              │
    │ ✅ API accessible            │
    └──────────────────────────────┘
```

---

## 🧵 Request Concurrency

### Gunicorn Worker Configuration

```
app.py (Gunicorn)
├── Master Process
│   └── Manages worker lifecycle
│       └── Restart on crash
│
├── Worker 1 (Sync)
│   └── Handle requests sequentially
│   └── Timeout: 120s
│
├── Worker 2 (Sync)
│   └── Handle requests sequentially
│   └── Timeout: 120s
│
├── Worker 3 (Sync)
│   └── Handle requests sequentially
│   └── Timeout: 120s
│
└── Worker 4 (Sync)
    └── Handle requests sequentially
    └── Timeout: 120s

Total Concurrent: 4 requests
Queued: 10+ (Railway handles)
```

---

## 📊 Performance Characteristics

### Expected Performance

| Metric | Value | Notes |
|--------|-------|-------|
| **Response Time (p50)** | ~100ms | Simple query |
| **Response Time (p95)** | ~200ms | With filtering |
| **Response Time (p99)** | ~300ms | Complex query |
| **Throughput** | 50-100 RPS | Free tier |
| **Concurrent Users** | 100-200 | Free tier |
| **Error Rate** | < 0.1% | Target |
| **Uptime** | 99.5% | Target |

---

## 🛠️ Technology Stack Detail

| Component | Technology | Why | Version |
|-----------|-----------|-----|---------|
| **Language** | Python | Fast, readable, data-friendly | 3.11 |
| **Framework** | Flask | Lightweight, flexible, production-ready | 3.0.0 |
| **ORM** | SQLAlchemy | Type-safe, query builder, relationships | 3.1.1 |
| **Server** | Gunicorn | WSGI production server, multi-worker | 21.2.0 |
| **Database** | PostgreSQL | Reliable, indexed queries, ACID | 13+ |
| **Container** | Docker | Consistent deployment, portability | Latest |
| **Platform** | Railway.app | PaaS, easy deployment, auto-scaling | - |

---

## 📋 Future Enhancements

### Phase 2
- [ ] JWT authentication
- [ ] Role-based access control
- [ ] Webhook notifications
- [ ] Real-time updates (WebSocket)

### Phase 3
- [ ] Advanced reporting
- [ ] Bulk operations
- [ ] File attachments
- [ ] Activity logging

### Phase 4
- [ ] Machine learning insights
- [ ] Predictive analytics
- [ ] Mobile native apps
- [ ] Desktop synchronization

---

**Architecture Version:** 1.0  
**Last Updated:** May 7, 2024  
**Status:** Production Ready
