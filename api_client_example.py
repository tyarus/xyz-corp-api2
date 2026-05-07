#!/usr/bin/env python3
"""
XYZ Corp API Client Example
Contoh penggunaan REST API dengan Python requests library
"""

import requests
import json
from typing import Dict, List, Optional
import time

class XYZCorpAPIClient:
    """Client untuk XYZ Corp Project Management API"""
    
    def __init__(self, base_url: str = "https://api.xyzco.com", timeout: int = 10):
        """
        Initialize API client
        
        Args:
            base_url: Base URL API (default: production)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'XYZCorpAPIClient/1.0'
        })
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make HTTP request"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                timeout=self.timeout,
                **kwargs
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            raise
    
    # ============ HEALTH CHECK ============
    
    def health_check(self) -> Dict:
        """Get API health status"""
        return self._request('GET', '/api/health')
    
    def get_metrics(self) -> Dict:
        """Get system metrics"""
        return self._request('GET', '/api/metrics')
    
    # ============ PROJECTS ============
    
    def create_project(self, name: str, owner: str, description: str = None, 
                      due_date: str = None) -> Dict:
        """
        Create new project
        
        Args:
            name: Project name
            owner: Project owner (email)
            description: Project description
            due_date: Due date (ISO format)
        """
        data = {
            'name': name,
            'owner': owner,
            'description': description,
            'due_date': due_date
        }
        return self._request('POST', '/api/projects', json=data)
    
    def get_projects(self, status: str = None, owner: str = None, 
                    page: int = 1, per_page: int = 20) -> Dict:
        """
        Get projects with optional filters
        
        Args:
            status: Filter by status (active, on-hold, completed)
            owner: Filter by owner email
            page: Page number
            per_page: Items per page
        """
        params = {
            'page': page,
            'per_page': per_page
        }
        
        if status:
            params['status'] = status
        if owner:
            params['owner'] = owner
        
        return self._request('GET', '/api/projects', params=params)
    
    def get_project(self, project_id: str) -> Dict:
        """Get specific project"""
        return self._request('GET', f'/api/projects/{project_id}')
    
    def update_project(self, project_id: str, **kwargs) -> Dict:
        """
        Update project
        
        Args:
            project_id: Project ID
            **kwargs: Fields to update (name, description, status, due_date)
        """
        return self._request('PUT', f'/api/projects/{project_id}', json=kwargs)
    
    def delete_project(self, project_id: str) -> Dict:
        """Delete project"""
        return self._request('DELETE', f'/api/projects/{project_id}')
    
    # ============ TASKS ============
    
    def create_task(self, project_id: str, title: str, priority: str = 'medium',
                   description: str = None, assigned_to: str = None,
                   due_date: str = None) -> Dict:
        """
        Create task in project
        
        Args:
            project_id: Project ID
            title: Task title
            priority: Priority level (low, medium, high)
            description: Task description
            assigned_to: Assign to email
            due_date: Due date (ISO format)
        """
        data = {
            'project_id': project_id,
            'title': title,
            'priority': priority,
            'description': description,
            'assigned_to': assigned_to,
            'due_date': due_date
        }
        return self._request('POST', '/api/tasks', json=data)
    
    def get_project_tasks(self, project_id: str, status: str = None,
                         priority: str = None) -> Dict:
        """
        Get tasks for project
        
        Args:
            project_id: Project ID
            status: Filter by status (todo, in-progress, done)
            priority: Filter by priority (low, medium, high)
        """
        params = {}
        if status:
            params['status'] = status
        if priority:
            params['priority'] = priority
        
        return self._request('GET', f'/api/projects/{project_id}/tasks', 
                           params=params)
    
    def get_task(self, task_id: str) -> Dict:
        """Get specific task"""
        return self._request('GET', f'/api/tasks/{task_id}')
    
    def update_task(self, task_id: str, **kwargs) -> Dict:
        """
        Update task
        
        Args:
            task_id: Task ID
            **kwargs: Fields to update (title, description, status, priority, 
                     assigned_to, due_date, completion_percentage)
        """
        return self._request('PUT', f'/api/tasks/{task_id}', json=kwargs)
    
    def delete_task(self, task_id: str) -> Dict:
        """Delete task"""
        return self._request('DELETE', f'/api/tasks/{task_id}')
    
    # ============ STATISTICS ============
    
    def get_stats(self) -> Dict:
        """Get project statistics"""
        return self._request('GET', '/api/stats')


# ============ EXAMPLE USAGE ============

def main():
    """Example usage"""
    
    # Initialize client
    # Untuk lokal: http://localhost:5000
    # Untuk production: https://api.xyzco.com
    client = XYZCorpAPIClient("http://localhost:5000")
    
    print("=" * 60)
    print("XYZ Corp API Client - Example Usage")
    print("=" * 60)
    
    # 1. Health Check
    print("\n1. Health Check")
    print("-" * 60)
    try:
        health = client.health_check()
        print(f"Status: {health['status']}")
        print(f"Uptime: {health['uptime_seconds']} seconds")
        print(f"CPU: {health['metrics']['cpu_usage_percent']}%")
        print(f"Memory: {health['metrics']['memory_usage_percent']}%")
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # 2. Get Metrics
    print("\n2. System Metrics")
    print("-" * 60)
    try:
        metrics = client.get_metrics()
        cpu = metrics['cpu']
        memory = metrics['memory']
        print(f"CPU: {cpu['usage_percent']}% ({cpu['cores']} cores)")
        print(f"Memory: {memory['usage_percent']}% "
              f"({memory['used_mb']}MB / {memory['total_mb']}MB)")
    except Exception as e:
        print(f"Error: {e}")
    
    # 3. Create Project
    print("\n3. Create Project")
    print("-" * 60)
    try:
        project_response = client.create_project(
            name="Cloud Migration",
            owner="john@example.com",
            description="Migrate infrastructure to AWS",
            due_date="2024-12-31T23:59:59"
        )
        
        if project_response['success']:
            project = project_response['data']
            project_id = project['id']
            print(f"✓ Project created: {project['name']}")
            print(f"  ID: {project_id}")
            print(f"  Owner: {project['owner']}")
            print(f"  Status: {project['status']}")
        else:
            print(f"✗ Failed to create project")
            return
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # 4. Get Projects
    print("\n4. List All Projects")
    print("-" * 60)
    try:
        response = client.get_projects(page=1, per_page=5)
        print(f"Total projects: {response['pagination']['total']}")
        for proj in response['data']:
            print(f"  - {proj['name']} (Status: {proj['status']}, "
                  f"Tasks: {proj['task_count']})")
    except Exception as e:
        print(f"Error: {e}")
    
    # 5. Get Specific Project
    print("\n5. Get Specific Project")
    print("-" * 60)
    try:
        project = client.get_project(project_id)
        if project['success']:
            data = project['data']
            print(f"Name: {data['name']}")
            print(f"Owner: {data['owner']}")
            print(f"Status: {data['status']}")
            print(f"Created: {data['created_at']}")
    except Exception as e:
        print(f"Error: {e}")
    
    # 6. Create Tasks
    print("\n6. Create Tasks")
    print("-" * 60)
    tasks = []
    task_titles = [
        "Design database schema",
        "Setup infrastructure",
        "Implement API endpoints"
    ]
    
    for title in task_titles:
        try:
            response = client.create_task(
                project_id=project_id,
                title=title,
                priority="high",
                assigned_to="jane@example.com"
            )
            
            if response['success']:
                task_id = response['data']['id']
                tasks.append(task_id)
                print(f"✓ Task created: {title} (ID: {task_id[:8]}...)")
        except Exception as e:
            print(f"✗ Error creating task: {e}")
    
    # 7. Get Project Tasks
    print("\n7. Get Project Tasks")
    print("-" * 60)
    try:
        response = client.get_project_tasks(project_id)
        print(f"Tasks in project: {len(response['data'])}")
        for task in response['data']:
            print(f"  - {task['title']}")
            print(f"    Status: {task['status']}, Priority: {task['priority']}")
    except Exception as e:
        print(f"Error: {e}")
    
    # 8. Update Task
    if tasks:
        print("\n8. Update Task")
        print("-" * 60)
        try:
            response = client.update_task(
                task_id=tasks[0],
                status='in-progress',
                completion_percentage=50
            )
            
            if response['success']:
                task = response['data']
                print(f"✓ Task updated: {task['title']}")
                print(f"  Status: {task['status']}")
                print(f"  Completion: {task['completion_percentage']}%")
        except Exception as e:
            print(f"Error: {e}")
    
    # 9. Get Statistics
    print("\n9. Project Statistics")
    print("-" * 60)
    try:
        stats = client.get_stats()
        print(f"Projects:")
        print(f"  Total: {stats['projects']['total']}")
        print(f"  Active: {stats['projects']['active']}")
        print(f"  Completed: {stats['projects']['completed']}")
        print(f"Tasks:")
        print(f"  Total: {stats['tasks']['total']}")
        print(f"  Todo: {stats['tasks']['todo']}")
        print(f"  In Progress: {stats['tasks']['in_progress']}")
        print(f"  Completed: {stats['tasks']['completed']}")
    except Exception as e:
        print(f"Error: {e}")
    
    # 10. Update Project
    print("\n10. Update Project")
    print("-" * 60)
    try:
        response = client.update_project(
            project_id=project_id,
            status='on-hold',
            description="Deferred to Q3 2024"
        )
        
        if response['success']:
            project = response['data']
            print(f"✓ Project updated: {project['name']}")
            print(f"  Status: {project['status']}")
            print(f"  Description: {project['description']}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "=" * 60)
    print("Example completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
