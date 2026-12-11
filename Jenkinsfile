pipeline {
    agent any
    environment {
        PROJECT_NAME = 'lab2-vcs'
        PYTHON_VERSION = '3.13'
        PYTHONIOENCODING = 'utf-8'
    }
    stages {
        stage('Checkout') {
            steps {
                echo "Клонирование проекта ${env.PROJECT_NAME}..."
                checkout scm
            }
        }
        stage('Setup') {
            steps {
                echo 'Установка зависимостей...'
                sh 'python --version'
                sh 'pip install --break-system-packages -q -r requirements.txt || true'
            }
        }
        stage('Lint') {
            steps {
                echo 'Static analysis...'
                sh 'pip install --break-system-packages -q pylint flake8 mypy bandit || true'
                // Quality gate: оценка pylint не ниже 8.0, flake8 без замечаний
                sh 'python -m pylint app main.py tests --fail-under=8.0 > pylint_report.txt; rc=$?; cat pylint_report.txt; exit $rc'
                sh 'python -m flake8 . --max-line-length=100 --exclude=.venv,.git,logs'
                sh 'python -m mypy app main.py || true'
                sh 'python -m bandit -r app main.py -f json -o bandit_report.json || true'
                sh 'python -m bandit -r app main.py -q || true'
            }
            post {
                always {
                    archiveArtifacts artifacts: 'bandit_report.json, pylint_report.txt', allowEmptyArchive: true
                }
            }
        }
        stage('Test') {
            steps {
                echo 'Запуск тестов...'
                sh 'python -m pytest -v'
            }
        }
        stage('Archive') {
            steps {
                echo 'Сохранение артефактов...'
                sh 'mkdir -p artifacts && echo "Build ${BUILD_NUMBER}" > artifacts/build.txt'
                sh 'python main.py > artifacts/run_output.txt && cp logs/*.log artifacts/'
                archiveArtifacts artifacts: 'artifacts/**', allowEmptyArchive: true
            }
        }
    }
    post {
        always {
            echo "Pipeline завершён. Номер сборки: ${env.BUILD_NUMBER}"
        }
        success {
            echo 'Все этапы прошли успешно!'
        }
        failure {
            echo 'Один из этапов завершился с ошибкой'
        }
    }
}
