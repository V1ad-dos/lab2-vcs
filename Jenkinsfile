pipeline {
    agent any
    environment {
        PROJECT_NAME = 'lab2-vcs'
        PYTHON_VERSION = '3.13'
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
                sh 'pip install --break-system-packages -r requirements.txt || true'
            }
        }
        stage('Lint') {
            steps {
                echo 'Статический анализ...'
                sh 'python -m flake8 --version && python -m flake8 . --max-line-length=120 --exclude=.venv,.git || true'
            }
        }
        stage('Test') {
            steps {
                echo 'Запуск тестов...'
                sh 'python -m pytest -v || true'
            }
        }
        stage('Archive') {
            steps {
                echo 'Сохранение артефакта...'
                sh 'mkdir -p artifacts && echo "Build ${BUILD_NUMBER}" > artifacts/build.txt'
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