# 🧪 Testing Guide - XYZ Corp API

Panduan komprehensif untuk testing REST API dengan berbagai tools dan scenarios.

---

## 📋 Testing Strategy

### 1. Unit Testing (Backend)
- Test individual functions
- Mock database calls
- Validate business logic

### 2. Integration Testing
- Test API endpoints
- Test database operations
- Test external services

### 3. Load Testing
- Measure response time
- Test concurrent requests
- Monitor CPU/Memory

### 4. Security Testing
- Test rate limiting
- Test CORS
- Test input validation

---

## 🛠️ Testing Tools

| Tool | Purpose | Installation |
|------|---------|--------------|
| **pytest** | Unit testing | `pip install pytest pytest-cov` |
| **requests** | HTTP testing | `pip install requests` |
| **curl** | CLI testing | Pre-installed |
| **Postman** | API testing | Download from postman.com |
| **Apache Bench** | Load testing | `apt-get install apache2-utils` |
| **locust** | Load testing | `pip install locust` |

---

## 🧪 Unit Tests

### File: `test_app.py`

```python
import pytest
import json
from app import app, db
from models import Project, Task

@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

class TestHealth:
    def test_health_check(self, client):
        """Test health endpoint"""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['status'] == 'healthy'

class TestProjects:
    def test_create_project(self, client):
        """Test create project"""
        payload = {
            'name': 'Test Project',
            'owner': 'test@example.com'
        }
        response = client.post('/api/projects',
                              data=json.dumps(payload),
                              content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['name'] == 'Test Project'

    def test_get_projects(self, client):
        """Test get projects"""
        # Create project first
        payload = {
            'name': 'Test Project',
            'owner': 'test@example.com'
        }
        client.post('/api/projects',
                   data=json.dumps(payload),
                   content_type='application/json')
        
        # Get projects
        response = client.get('/api/projects')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert len(data['data']) > 0

    def test_update_project(self, client):
        """Test update project"""
        # Create project
        payload = {
            'name': 'Test Project',
            'owner': 'test@example.com'
        }
        create_response = client.post('/api/projects',
                                     data=json.dumps(payload),
                                     content_type='application/json')
        project_id = json.loads(create_response.data)['data']['id']
        
        # Update project
        update_payload = {'status': 'completed'}
        response = client.put(f'/api/projects/{project_id}',
                            data=json.dumps(update_payload),
                            content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['data']['status'] == 'completed'

    def test_delete_project(self, client):
        """Test delete project"""
        # Create project
        payload = {
            'name': 'Test Project',
            'owner': 'test@example.com'
        }
        create_response = client.post('/api/projects',
                                     data=json.dumps(payload),
                                     content_type='application/json')
        project_id = json.loads(create_response.data)['data']['id']
        
        # Delete project
        response = client.delete(f'/api/projects/{project_id}')
        assert response.status_code == 200
        
        # Verify deleted
        response = client.get(f'/api/projects/{project_id}')
        assert response.status_code == 404

class TestTasks:
    def test_create_task(self, client):
        """Test create task"""
        # Create project first
        project_payload = {
            'name': 'Test Project',
            'owner': 'test@example.com'
        }
        create_proj = client.post('/api/projects',
                                 data=json.dumps(project_payload),
                                 content_type='application/json')
        project_id = json.loads(create_proj.data)['data']['id']
        
        # Create task
        task_payload = {
            'project_id': project_id,
            'title': 'Test Task',
            'priority': 'high'
        }
        response = client.post('/api/tasks',
                              data=json.dumps(task_payload),
                              content_type='application/json')
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['data']['title'] == 'Test Task'

    def test_update_task(self, client):
        """Test update task"""
        # Setup: create project and task
        project_payload = {'name': 'Test Project', 'owner': 'test@example.com'}
        create_proj = client.post('/api/projects',
                                 data=json.dumps(project_payload),
                                 content_type='application/json')
        project_id = json.loads(create_proj.data)['data']['id']
        
        task_payload = {'project_id': project_id, 'title': 'Test Task'}
        create_task = client.post('/api/tasks',
                                 data=json.dumps(task_payload),
                                 content_type='application/json')
        task_id = json.loads(create_task.data)['data']['id']
        
        # Update task
        update_payload = {'status': 'done', 'completion_percentage': 100}
        response = client.put(f'/api/tasks/{task_id}',
                            data=json.dumps(update_payload),
                            content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['data']['status'] == 'done'
        assert data['data']['completion_percentage'] == 100
```

### Run Tests:
```bash
# Install pytest
pip install pytest pytest-cov

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test
pytest test_app.py::TestProjects::test_create_project

# Verbose output
pytest -v
```

---

## 🌐 API Testing (Manual)

### Using cURL

```bash
# 1. Health Check
curl -X GET https://api.xyzco.com/api/health | jq

# 2. Get All Projects
curl -X GET "https://api.xyzco.com/api/projects?page=1&per_page=10" | jq

# 3. Create Project
curl -X POST https://api.xyzco.com/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Project",
    "description": "Project description",
    "owner": "john@example.com",
    "due_date": "2024-12-31T23:59:59"
  }' | jq

# 4. Get Specific Project
curl -X GET https://api.xyzco.com/api/projects/{project_id} | jq

# 5. Update Project
curl -X PUT https://api.xyzco.com/api/projects/{project_id} \
  -H "Content-Type: application/json" \
  -d '{"status": "on-hold"}' | jq

# 6. Create Task
curl -X POST https://api.xyzco.com/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "{project_id}",
    "title": "Implement authentication",
    "priority": "high",
    "assigned_to": "jane@example.com"
  }' | jq

# 7. Update Task
curl -X PUT https://api.xyzco.com/api/tasks/{task_id} \
  -H "Content-Type: application/json" \
  -d '{"status": "in-progress", "completion_percentage": 50}' | jq

# 8. Delete Task
curl -X DELETE https://api.xyzco.com/api/tasks/{task_id} | jq

# 9. Get Metrics
curl -X GET https://api.xyzco.com/api/metrics | jq

# 10. Get Stats
curl -X GET https://api.xyzco.com/api/stats | jq
```

### Using Postman

1. **Import Collection:**
   - File → Import → Paste JSON collection

2. **Postman Collection JSON:**
```json
{
  "info": {
    "name": "XYZ Corp API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "url": "{{base_url}}/api/health"
      }
    },
    {
      "name": "Create Project",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/api/projects",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"name\": \"New Project\",\n  \"owner\": \"test@example.com\"\n}"
        }
      }
    }
  ],
  "variable": [
    {
      "key": "base_url",
      "value": "https://api.xyzco.com"
    }
  ]
}
```

---

## ⚡ Load Testing

### Using Apache Bench

```bash
# Simple test: 100 requests, 10 concurrent
ab -n 100 -c 10 https://api.xyzco.com/api/health

# With headers
ab -n 100 -c 10 -H "Authorization: Bearer token" \
  https://api.xyzco.com/api/projects

# Output analysis:
# - Failed requests: should be 0
# - Requests per second: measure throughput
# - Time per request: should be < 300ms
```

### Using Locust

File: `locustfile.py`

```python
from locust import HttpUser, task, between
import json

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task(1)
    def health_check(self):
        self.client.get("/api/health")
    
    @task(2)
    def get_projects(self):
        self.client.get("/api/projects")
    
    @task(1)
    def create_project(self):
        payload = {
            "name": "Load Test Project",
            "owner": "test@example.com"
        }
        self.client.post("/api/projects",
                        json=payload)
    
    @task(1)
    def get_metrics(self):
        self.client.get("/api/metrics")
```

Run:
```bash
# Install locust
pip install locust

# Run load test
locust -f locustfile.py --host=https://api.xyzco.com

# Akses web UI: http://localhost:8089
# Set:
# - Number of users: 100
# - Spawn rate: 10 users/sec
# - Run time: 5 minutes
```

---

## 🔒 Security Testing

### Rate Limiting Test

```bash
# Should work (1-50 per hour)
for i in {1..10}; do
  curl -X GET https://api.xyzco.com/api/projects
  echo "Request $i"
done

# After 50+ requests in same hour from same IP:
# Should get: 429 Too Many Requests
```

### CORS Testing

```bash
# Test CORS headers
curl -X OPTIONS https://api.xyzco.com/api/projects \
  -H "Origin: https://app.xyzco.com" \
  -v

# Expected headers:
# Access-Control-Allow-Origin: https://app.xyzco.com
# Access-Control-Allow-Methods: GET, POST, PUT, DELETE
```

### Input Validation

```bash
# Test missing required field
curl -X POST https://api.xyzco.com/api/projects \
  -H "Content-Type: application/json" \
  -d '{"description": "No name provided"}' | jq

# Expected: 400 Bad Request
# "Project name is required"

# Test invalid data type
curl -X PUT https://api.xyzco.com/api/tasks/{task_id} \
  -H "Content-Type: application/json" \
  -d '{"completion_percentage": "invalid"}' | jq

# Should handle gracefully
```

---

## 📊 Test Scenarios

### Scenario 1: Basic CRUD Operations

```bash
#!/bin/bash

BASE_URL="https://api.xyzco.com"

echo "=== Test 1: Create Project ==="
PROJECT=$(curl -s -X POST $BASE_URL/api/projects \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Project","owner":"test@xyz.com"}')
PROJECT_ID=$(echo $PROJECT | jq -r '.data.id')
echo "Project created: $PROJECT_ID"

echo -e "\n=== Test 2: Create Task ==="
TASK=$(curl -s -X POST $BASE_URL/api/tasks \
  -H "Content-Type: application/json" \
  -d "{\"project_id\":\"$PROJECT_ID\",\"title\":\"Test Task\",\"priority\":\"high\"}")
TASK_ID=$(echo $TASK | jq -r '.data.id')
echo "Task created: $TASK_ID"

echo -e "\n=== Test 3: Get Project ==="
curl -s -X GET $BASE_URL/api/projects/$PROJECT_ID | jq

echo -e "\n=== Test 4: Update Task ==="
curl -s -X PUT $BASE_URL/api/tasks/$TASK_ID \
  -H "Content-Type: application/json" \
  -d '{"status":"in-progress"}' | jq

echo -e "\n=== Test 5: Get Stats ==="
curl -s -X GET $BASE_URL/api/stats | jq
```

### Scenario 2: Stress Testing

```bash
#!/bin/bash

echo "=== Stress Test: 1000 concurrent requests ==="
ab -n 1000 -c 50 \
  -r \
  https://api.xyzco.com/api/health

# Monitor Railway dashboard during test:
# Watch CPU usage
# Watch Memory usage
# Watch Response time
```

---

## ✅ Acceptance Criteria

### Performance
- ✅ Response time < 300ms (p95)
- ✅ CPU usage < 70% under normal load
- ✅ Memory < 80% utilization
- ✅ Uptime 99.5% monthly

### Functionality
- ✅ All CRUD operations working
- ✅ Database queries optimized
- ✅ Error handling comprehensive
- ✅ Logging working

### Security
- ✅ HTTPS enforced
- ✅ Rate limiting active
- ✅ CORS configured
- ✅ Input validation working

### Monitoring
- ✅ Health endpoint responding
- ✅ Metrics available
- ✅ Logs accessible
- ✅ Alerts configured

---

## 🐛 Debug Mode

### Enable Debug Logging

```python
# In app.py
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Add request logging middleware
@app.before_request
def before_request():
    logger.debug(f'{request.method} {request.path}')
    logger.debug(f'Params: {request.args}')
    logger.debug(f'Body: {request.get_json()}')

@app.after_request
def after_request(response):
    logger.debug(f'Response: {response.status_code}')
    return response
```

### View Logs

```bash
# On Railway
railway logs -f

# On local
tail -f logs/app.log
```

---

## 📋 Testing Checklist

- [ ] Unit tests passing (100% coverage)
- [ ] All CRUD endpoints tested
- [ ] Health check working
- [ ] Metrics accessible
- [ ] Rate limiting tested
- [ ] CORS working
- [ ] Input validation tested
- [ ] Error handling tested
- [ ] Load test completed (100 concurrent)
- [ ] Database operations optimized
- [ ] Logging comprehensive
- [ ] Security headers verified
- [ ] Monitoring alerts configured
- [ ] Documentation updated

---

**Testing Status:** ✅ Ready for Production  
**Last Updated:** May 7, 2024
