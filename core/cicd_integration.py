# core/cicd_integration.py
"""
CI/CD Integration Module
Tự động sinh cấu hình cho GitHub Actions, GitLab CI, Jenkins
"""

import yaml
import json
from datetime import datetime
from pathlib import Path
from loguru import logger


class CICDIntegration:
    """Tích hợp CI/CD pipelines"""
    
    def __init__(self, project_name="AutoTestPro"):
        self.project_name = project_name
    
    def generate_github_actions(self, output_dir=".github/workflows"):
        """Tạo GitHub Actions workflow"""
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        workflow = {
            'name': f'{self.project_name} - Automated Testing',
            'on': {
                'push': {
                    'branches': ['main', 'develop']
                },
                'pull_request': {
                    'branches': ['main']
                },
                'schedule': [
                    {'cron': '0 6 * * *'},  # Mỗi ngày 6AM
                    {'cron': '0 0 * * 0'}    # Mỗi Chủ Nhật
                ],
                'workflow_dispatch': {}  # Cho phép chạy thủ công
            },
            'jobs': {
                'web_test': {
                    'runs-on': 'ubuntu-latest',
                    'steps': [
                        {'uses': 'actions/checkout@v3'},
                        {
                            'name': 'Setup Python',
                            'uses': 'actions/setup-python@v4',
                            'with': {'python-version': '3.12'}
                        },
                        {
                            'name': 'Install dependencies',
                            'run': 'pip install -r requirements.txt'
                        },
                        {
                            'name': 'Run Web Tests',
                            'run': 'python main.py --test-web'
                        },
                        {
                            'name': 'Upload Web Test Report',
                            'uses': 'actions/upload-artifact@v3',
                            'with': {
                                'name': 'web-test-report',
                                'path': 'reports/'
                            }
                        }
                    ]
                },
                'security_scan': {
                    'runs-on': 'ubuntu-latest',
                    'needs': 'web_test',
                    'steps': [
                        {'uses': 'actions/checkout@v3'},
                        {
                            'name': 'Setup Python',
                            'uses': 'actions/setup-python@v4',
                            'with': {'python-version': '3.12'}
                        },
                        {
                            'name': 'Install dependencies',
                            'run': 'pip install -r requirements.txt'
                        },
                        {
                            'name': 'Install SQLMap',
                            'run': 'pip install sqlmap'
                        },
                        {
                            'name': 'Run Security Scan',
                            'run': 'python main.py --test-security'
                        },
                        {
                            'name': 'Upload Security Report',
                            'uses': 'actions/upload-artifact@v3',
                            'with': {
                                'name': 'security-report',
                                'path': 'reports/'
                            }
                        }
                    ]
                },
                'performance_test': {
                    'runs-on': 'ubuntu-latest',
                    'needs': 'web_test',
                    'steps': [
                        {'uses': 'actions/checkout@v3'},
                        {
                            'name': 'Setup Python',
                            'uses': 'actions/setup-python@v4',
                            'with': {'python-version': '3.12'}
                        },
                        {
                            'name': 'Install dependencies',
                            'run': 'pip install -r requirements.txt'
                        },
                        {
                            'name': 'Run Performance Tests',
                            'run': 'python main.py --test-performance'
                        },
                        {
                            'name': 'Upload Performance Report',
                            'uses': 'actions/upload-artifact@v3',
                            'with': {
                                'name': 'performance-report',
                                'path': 'reports/'
                            }
                        }
                    ]
                },
                'notify': {
                    'runs-on': 'ubuntu-latest',
                    'needs': ['web_test', 'security_scan', 'performance_test'],
                    'if': 'always()',
                    'steps': [
                        {
                            'name': 'Notify Results',
                            'run': 'echo "Tests completed! Check artifacts for reports."'
                        }
                    ]
                }
            }
        }
        
        filepath = Path(output_dir) / "autotestpro-ci.yml"
        with open(filepath, 'w') as f:
            yaml.dump(workflow, f, default_flow_style=False, allow_unicode=True)
        
        logger.info(f"✅ GitHub Actions workflow created: {filepath}")
        return str(filepath)
    
    def generate_gitlab_ci(self, output_path=".gitlab-ci.yml"):
        """Tạo GitLab CI config"""
        ci_config = f"""
# {self.project_name} - GitLab CI/CD Configuration
# Auto-generated by AutoTestPro

stages:
  - test
  - security
  - performance
  - report

variables:
  PIP_CACHE_DIR: "$CI_PROJECT_DIR/.cache/pip"

cache:
  paths:
    - .cache/pip
    - venv/

before_script:
  - python --version
  - pip install --upgrade pip
  - pip install -r requirements.txt

web_test:
  stage: test
  script:
    - python main.py --test-web
  artifacts:
    when: always
    paths:
      - reports/
      - screenshots/
    expire_in: 30 days
  only:
    - main
    - develop
    - merge_requests

security_scan:
  stage: security
  script:
    - pip install sqlmap
    - python main.py --test-security
  artifacts:
    when: always
    paths:
      - reports/
    expire_in: 30 days
  only:
    - main
    - develop
    - merge_requests

performance_test:
  stage: performance
  script:
    - python main.py --test-performance
  artifacts:
    when: always
    paths:
      - reports/
    expire_in: 30 days
  only:
    - main
    - develop

generate_report:
  stage: report
  script:
    - python -c "from core.report_generator import ReportGenerator; print('Reports ready')"
  artifacts:
    paths:
      - reports/
    expire_in: 90 days
  only:
    - main
"""
        
        with open(output_path, 'w') as f:
            f.write(ci_config)
        
        logger.info(f"✅ GitLab CI config created: {output_path}")
        return output_path
    
    def generate_jenkinsfile(self, output_path="Jenkinsfile"):
        """Tạo Jenkinsfile"""
        jenkinsfile = f"""// {self.project_name} - Jenkins Pipeline
// Auto-generated by AutoTestPro

pipeline {{
    agent any
    
    environment {{
        PYTHON_ENV = 'venv'
    }}
    
    triggers {{
        cron('0 6 * * *')  // Mỗi ngày 6AM
    }}
    
    stages {{
        stage('Setup') {{
            steps {{
                echo 'Setting up environment...'
                sh 'python --version'
                sh 'pip install --upgrade pip'
                sh 'pip install -r requirements.txt'
            }}
        }}
        
        stage('Web Testing') {{
            steps {{
                echo 'Running Web Functional Tests...'
                sh 'python main.py --test-web'
            }}
            post {{
                always {{
                    archiveArtifacts artifacts: 'reports/**', fingerprint: true
                    archiveArtifacts artifacts: 'screenshots/**', fingerprint: true
                }}
            }}
        }}
        
        stage('Security Scan') {{
            steps {{
                echo 'Running Security Vulnerability Scan...'
                sh 'pip install sqlmap'
                sh 'python main.py --test-security'
            }}
            post {{
                always {{
                    archiveArtifacts artifacts: 'reports/**', fingerprint: true
                }}
            }}
        }}
        
        stage('Performance Testing') {{
            steps {{
                echo 'Running Performance Tests...'
                sh 'python main.py --test-performance'
            }}
            post {{
                always {{
                    archiveArtifacts artifacts: 'reports/**', fingerprint: true
                }}
            }}
        }}
        
        stage('Generate Summary') {{
            steps {{
                echo 'Generating test summary...'
                sh 'python -c "from datetime import datetime; print(f\\"Tests completed: {datetime.now()}\\")"'
            }}
        }}
    }}
    
    post {{
        success {{
            echo 'All tests passed successfully!'
        }}
        failure {{
            echo 'Some tests failed. Check reports for details.'
        }}
        always {{
            cleanWs()
        }}
    }}
}}
"""
        
        with open(output_path, 'w') as f:
            f.write(jenkinsfile)
        
        logger.info(f"✅ Jenkinsfile created: {output_path}")
        return output_path
    
    def generate_docker_compose(self, output_path="docker-compose.test.yml"):
        """Tạo Docker Compose cho testing environment"""
        docker_compose = f"""# {self.project_name} - Testing Environment
# Auto-generated by AutoTestPro

version: '3.8'

services:
  autotestpro:
    build: .
    volumes:
      - ./reports:/app/reports
      - ./screenshots:/app/screenshots
      - ./tests:/app/tests
    environment:
      - PYTHONUNBUFFERED=1
      - HEADLESS=true
    command: python main.py --test-web
    
  selenium-hub:
    image: selenium/hub:latest
    container_name: selenium-hub
    ports:
      - "4442:4442"
      - "4443:4443"
      - "4444:4444"
    environment:
      - SE_SESSION_REQUEST_TIMEOUT=300
      - SE_SESSION_RETRY_INTERVAL=5
    
  chrome-node:
    image: selenium/node-chrome:latest
    depends_on:
      - selenium-hub
    environment:
      - SE_EVENT_BUS_HOST=selenium-hub
      - SE_EVENT_BUS_PUBLISH_PORT=4442
      - SE_EVENT_BUS_SUBSCRIBE_PORT=4443
      - SE_NODE_MAX_SESSIONS=5
    
  firefox-node:
    image: selenium/node-firefox:latest
    depends_on:
      - selenium-hub
    environment:
      - SE_EVENT_BUS_HOST=selenium-hub
      - SE_EVENT_BUS_PUBLISH_PORT=4442
      - SE_EVENT_BUS_SUBSCRIBE_PORT=4443
      - SE_NODE_MAX_SESSIONS=5
    
  edge-node:
    image: selenium/node-edge:latest
    depends_on:
      - selenium-hub
    environment:
      - SE_EVENT_BUS_HOST=selenium-hub
      - SE_EVENT_BUS_PUBLISH_PORT=4442
      - SE_EVENT_BUS_SUBSCRIBE_PORT=4443
      - SE_NODE_MAX_SESSIONS=5
    
  zap:
    image: owasp/zap2docker-stable:latest
    ports:
      - "8080:8080"
    command: zap.sh -daemon -host 0.0.0.0 -port 8080 -config api.addrs.addr.name=.* -config api.addrs.addr.regex=true
"""
        
        with open(output_path, 'w') as f:
            f.write(docker_compose)
        
        logger.info(f"✅ Docker Compose created: {output_path}")
        return output_path
    
    def generate_all(self):
        """Tạo tất cả cấu hình CI/CD"""
        results = {}
        
        try:
            results['github_actions'] = self.generate_github_actions()
        except Exception as e:
            results['github_actions'] = f"Error: {e}"
        
        try:
            results['gitlab_ci'] = self.generate_gitlab_ci()
        except Exception as e:
            results['gitlab_ci'] = f"Error: {e}"
        
        try:
            results['jenkinsfile'] = self.generate_jenkinsfile()
        except Exception as e:
            results['jenkinsfile'] = f"Error: {e}"
        
        try:
            results['docker_compose'] = self.generate_docker_compose()
        except Exception as e:
            results['docker_compose'] = f"Error: {e}"
        
        logger.info(f"✅ Generated {len(results)} CI/CD configurations")
        return results


# Chạy độc lập
if __name__ == "__main__":
    cicd = CICDIntegration()
    results = cicd.generate_all()
    print(json.dumps(results, indent=2))