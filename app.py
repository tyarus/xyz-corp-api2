import os
import psutil
import logging
from datetime import datetime
from functools import wraps
from flask import Flask, jsonify, request, make_response
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate
from config import config
from models import db, Project, Task

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(config)

# Initialize extensions
db.init_app(app)
migrate = Migrate(app, db)

# Configure CORS
CORS(app, resources={
    r"/api/*": {
        "origins": app.config['CORS_ALLOWED_ORIGINS'],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "expose_headers": ["Content-Type"],
        "supports_credentials": True,
        "max_age": 3600
    }
})

# Configure Rate Limiter
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Application context
app_start_time = datetime.utcnow()

# Error handlers
@app.errorhandler(400)
def bad_request(error):
    """Handle 400 Bad Request"""
    return jsonify({
        'success': False,
        'error': 'Bad Request',
        'message': str(error)
    }), 400

@app.errorhandler(404)
def not_found(error):
    """Handle 404 Not Found"""
    return jsonify({
        'success': False,
        'error': 'Not Found',
        'message': 'Resource not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server Error"""
    logger.error(f'Internal error: {error}')
    return jsonify({
        'success': False,
        'error': 'Internal Server Error',
        'message': 'An internal server error occurred'
    }), 500

# ============ HEALTH CHECK ENDPOINTS ============

@app.route('/api/health', methods=['GET'])
@limiter.limit("1000 per hour")
def health_check():
    """
    Health check endpoint - returns server status and metrics
    GET /api/health
    """
    try:
        uptime_seconds = (datetime.utcnow() - app_start_time).total_seconds()
        
        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_info = psutil.virtual_memory()
        
        return jsonify({
            'success': True,
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'uptime_seconds': uptime_seconds,
            'app_version': app.config['APP_VERSION'],
            'app_name': app.config['APP_NAME'],
            'metrics': {
                'cpu_usage_percent': cpu_percent,
                'memory_usage_percent': memory_info.percent,
                'memory_usage_mb': round(memory_info.used / (1024 * 1024), 2),
                'memory_available_mb': round(memory_info.available / (1024 * 1024), 2)
            }
        }), 200
    except Exception as e:
        logger.error(f'Health check error: {e}')
        return jsonify({
            'success': False,
            'status': 'degraded',
            'error': str(e)
        }), 500

@app.route('/api/metrics', methods=['GET'])
@limiter.limit("100 per hour")
def get_metrics():
    """
    Get detailed system metrics
    GET /api/metrics
    """
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_info = psutil.virtual_memory()
        disk_info = psutil.disk_usage('/')
        
        return jsonify({
            'success': True,
            'timestamp': datetime.utcnow().isoformat(),
            'cpu': {
                'usage_percent': cpu_percent,
                'cores': psutil.cpu_count()
            },
            'memory': {
                'usage_percent': memory_info.percent,
                'used_mb': round(memory_info.used / (1024 * 1024), 2),
                'available_mb': round(memory_info.available / (1024 * 1024), 2),
                'total_mb': round(memory_info.total / (1024 * 1024), 2)
            },
            'disk': {
                'usage_percent': disk_info.percent,
                'used_gb': round(disk_info.used / (1024 ** 3), 2),
                'free_gb': round(disk_info.free / (1024 ** 3), 2)
            }
        }), 200
    except Exception as e:
        logger.error(f'Metrics error: {e}')
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============ PROJECT ENDPOINTS ============

@app.route('/api/projects', methods=['GET'])
@limiter.limit("100 per hour")
def get_projects():
    """
    Get all projects with optional filtering
    GET /api/projects?status=active&owner=john
    """
    try:
        query = Project.query
        
        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)
        
        owner = request.args.get('owner')
        if owner:
            query = query.filter_by(owner=owner)
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        per_page = min(per_page, 100)  # Max 100 items per page
        
        pagination = query.order_by(Project.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [project.to_dict() for project in pagination.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        }), 200
    except Exception as e:
        logger.error(f'Error fetching projects: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/projects', methods=['POST'])
@limiter.limit("50 per hour")
def create_project():
    """
    Create a new project
    POST /api/projects
    {
        "name": "Project Name",
        "description": "Description",
        "owner": "john@example.com",
        "due_date": "2024-12-31T23:59:59"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No JSON data provided'}), 400
        
        # Validate required fields
        if 'name' not in data:
            return jsonify({'success': False, 'error': 'Project name is required'}), 400
        if 'owner' not in data:
            return jsonify({'success': False, 'error': 'Owner is required'}), 400
        
        # Create project
        project = Project(
            name=data['name'],
            description=data.get('description'),
            owner=data['owner'],
            status=data.get('status', 'active'),
            due_date=data.get('due_date')
        )
        
        db.session.add(project)
        db.session.commit()
        
        logger.info(f'Project created: {project.id} - {project.name}')
        
        return jsonify({
            'success': True,
            'message': 'Project created successfully',
            'data': project.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f'Error creating project: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/projects/<project_id>', methods=['GET'])
@limiter.limit("100 per hour")
def get_project(project_id):
    """
    Get a specific project
    GET /api/projects/<project_id>
    """
    try:
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'success': False, 'error': 'Project not found'}), 404
        
        return jsonify({
            'success': True,
            'data': project.to_dict()
        }), 200
    except Exception as e:
        logger.error(f'Error fetching project: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/projects/<project_id>', methods=['PUT'])
@limiter.limit("50 per hour")
def update_project(project_id):
    """
    Update a project
    PUT /api/projects/<project_id>
    """
    try:
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'success': False, 'error': 'Project not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'name' in data:
            project.name = data['name']
        if 'description' in data:
            project.description = data['description']
        if 'status' in data:
            project.status = data['status']
        if 'due_date' in data:
            project.due_date = data['due_date']
        
        db.session.commit()
        
        logger.info(f'Project updated: {project.id}')
        
        return jsonify({
            'success': True,
            'message': 'Project updated successfully',
            'data': project.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f'Error updating project: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/projects/<project_id>', methods=['DELETE'])
@limiter.limit("50 per hour")
def delete_project(project_id):
    """
    Delete a project
    DELETE /api/projects/<project_id>
    """
    try:
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'success': False, 'error': 'Project not found'}), 404
        
        db.session.delete(project)
        db.session.commit()
        
        logger.info(f'Project deleted: {project.id}')
        
        return jsonify({
            'success': True,
            'message': 'Project deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f'Error deleting project: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

# ============ TASK ENDPOINTS ============

@app.route('/api/projects/<project_id>/tasks', methods=['GET'])
@limiter.limit("100 per hour")
def get_project_tasks(project_id):
    """
    Get all tasks for a project
    GET /api/projects/<project_id>/tasks?status=todo&priority=high
    """
    try:
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'success': False, 'error': 'Project not found'}), 404
        
        query = Task.query.filter_by(project_id=project_id)
        
        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)
        
        priority = request.args.get('priority')
        if priority:
            query = query.filter_by(priority=priority)
        
        tasks = query.order_by(Task.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'project_id': project_id,
            'data': [task.to_dict() for task in tasks]
        }), 200
    except Exception as e:
        logger.error(f'Error fetching tasks: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks', methods=['POST'])
@limiter.limit("50 per hour")
def create_task():
    """
    Create a new task
    POST /api/tasks
    {
        "project_id": "project-uuid",
        "title": "Task Title",
        "description": "Task description",
        "priority": "high",
        "assigned_to": "john@example.com"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'No JSON data provided'}), 400
        
        # Validate required fields
        if 'project_id' not in data:
            return jsonify({'success': False, 'error': 'Project ID is required'}), 400
        if 'title' not in data:
            return jsonify({'success': False, 'error': 'Task title is required'}), 400
        
        # Verify project exists
        project = Project.query.get(data['project_id'])
        if not project:
            return jsonify({'success': False, 'error': 'Project not found'}), 404
        
        # Create task
        task = Task(
            project_id=data['project_id'],
            title=data['title'],
            description=data.get('description'),
            priority=data.get('priority', 'medium'),
            assigned_to=data.get('assigned_to'),
            status=data.get('status', 'todo'),
            due_date=data.get('due_date')
        )
        
        db.session.add(task)
        db.session.commit()
        
        logger.info(f'Task created: {task.id} - {task.title}')
        
        return jsonify({
            'success': True,
            'message': 'Task created successfully',
            'data': task.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f'Error creating task: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<task_id>', methods=['GET'])
@limiter.limit("100 per hour")
def get_task(task_id):
    """
    Get a specific task
    GET /api/tasks/<task_id>
    """
    try:
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'success': False, 'error': 'Task not found'}), 404
        
        return jsonify({
            'success': True,
            'data': task.to_dict()
        }), 200
    except Exception as e:
        logger.error(f'Error fetching task: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<task_id>', methods=['PUT'])
@limiter.limit("50 per hour")
def update_task(task_id):
    """
    Update a task
    PUT /api/tasks/<task_id>
    """
    try:
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'success': False, 'error': 'Task not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'title' in data:
            task.title = data['title']
        if 'description' in data:
            task.description = data['description']
        if 'status' in data:
            task.status = data['status']
        if 'priority' in data:
            task.priority = data['priority']
        if 'assigned_to' in data:
            task.assigned_to = data['assigned_to']
        if 'due_date' in data:
            task.due_date = data['due_date']
        if 'completion_percentage' in data:
            task.completion_percentage = min(100, max(0, data['completion_percentage']))
        
        db.session.commit()
        
        logger.info(f'Task updated: {task.id}')
        
        return jsonify({
            'success': True,
            'message': 'Task updated successfully',
            'data': task.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f'Error updating task: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
@limiter.limit("50 per hour")
def delete_task(task_id):
    """
    Delete a task
    DELETE /api/tasks/<task_id>
    """
    try:
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'success': False, 'error': 'Task not found'}), 404
        
        db.session.delete(task)
        db.session.commit()
        
        logger.info(f'Task deleted: {task.id}')
        
        return jsonify({
            'success': True,
            'message': 'Task deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f'Error deleting task: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

# ============ STATS ENDPOINTS ============

@app.route('/api/stats', methods=['GET'])
@limiter.limit("100 per hour")
def get_stats():
    """
    Get project statistics
    GET /api/stats
    """
    try:
        total_projects = Project.query.count()
        active_projects = Project.query.filter_by(status='active').count()
        total_tasks = Task.query.count()
        completed_tasks = Task.query.filter_by(status='done').count()
        in_progress_tasks = Task.query.filter_by(status='in-progress').count()
        
        return jsonify({
            'success': True,
            'timestamp': datetime.utcnow().isoformat(),
            'projects': {
                'total': total_projects,
                'active': active_projects,
                'on_hold': Project.query.filter_by(status='on-hold').count(),
                'completed': Project.query.filter_by(status='completed').count()
            },
            'tasks': {
                'total': total_tasks,
                'todo': Task.query.filter_by(status='todo').count(),
                'in_progress': in_progress_tasks,
                'completed': completed_tasks
            }
        }), 200
    except Exception as e:
        logger.error(f'Error fetching stats: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500

# ============ ROOT ENDPOINTS ============

@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API documentation"""
    return jsonify({
        'success': True,
        'app_name': app.config['APP_NAME'],
        'version': app.config['APP_VERSION'],
        'message': 'Welcome to XYZ Corp Project Management API',
        'endpoints': {
            'health_check': 'GET /api/health',
            'metrics': 'GET /api/metrics',
            'stats': 'GET /api/stats',
            'projects': {
                'list': 'GET /api/projects',
                'create': 'POST /api/projects',
                'get': 'GET /api/projects/<project_id>',
                'update': 'PUT /api/projects/<project_id>',
                'delete': 'DELETE /api/projects/<project_id>',
                'tasks': 'GET /api/projects/<project_id>/tasks'
            },
            'tasks': {
                'create': 'POST /api/tasks',
                'get': 'GET /api/tasks/<task_id>',
                'update': 'PUT /api/tasks/<task_id>',
                'delete': 'DELETE /api/tasks/<task_id>'
            }
        }
    }), 200

@app.route('/api', methods=['GET'])
def api_root():
    """API root endpoint"""
    return jsonify({
        'success': True,
        'message': 'XYZ Corp Project Management API v1.0.0'
    }), 200

# Create database tables
with app.app_context():
    db.create_all()
    logger.info('Database tables created/verified')

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=app.config['DEBUG'])
