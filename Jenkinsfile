pipeline {
    agent any

    options {
        skipDefaultCheckout(true)      // we do the checkout in our own stage
        disableConcurrentBuilds()      // only one deployment at a time
        quietPeriod(180)               // lets the GitHub Actions deployment finish first
        timeout(time: 40, unit: 'MINUTES')
    }

    triggers {
        pollSCM('H/2 * * * *')         // looks for new commits about every 2 minutes
    }

    environment {
        IMAGE          = 'abbaskhalil10/hostel-complaint-system'
        TAG            = "jenkins-${env.BUILD_NUMBER}"
        APP_NAME       = 'hostel-complaints-abbas'
        RESOURCE_GROUP = 'hostel-rg'
        APP_URL        = 'https://hostel-complaints-abbas-gmesh2gqbcathxh8.koreacentral-01.azurewebsites.net'
    }

    stages {
        stage('1. Checkout') {
            steps {
                checkout scm
            }
        }

        stage('2. Install dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --quiet -r requirements.txt
                '''
            }
        }

        stage('3. Build') {
            steps {
                sh '''
                    .venv/bin/python -m compileall -q app run.py
                    DATABASE_PATH=build-check.db .venv/bin/python -c "import run; print('Application starts correctly')"
                '''
            }
        }

        stage('4. Test') {
            steps {
                sh '.venv/bin/python -m pytest -v --junitxml=test-results.xml'
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-results.xml'
                }
            }
        }

        stage('5. Docker build') {
            steps {
                sh 'docker build --platform linux/amd64 --build-arg APP_VERSION="$TAG" -t "$IMAGE:$TAG" .'
            }
        }

        stage('6. Publish image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'HUB_USER', passwordVariable: 'HUB_TOKEN')]) {
                    sh '''
                        echo "$HUB_TOKEN" | docker login --username "$HUB_USER" --password-stdin
                        docker push "$IMAGE:$TAG"
                        docker logout
                    '''
                }
            }
        }

        stage('7. Deploy to Azure') {
            steps {
                withCredentials([
                    usernamePassword(credentialsId: 'azure', usernameVariable: 'AZ_USER', passwordVariable: 'AZ_PASSWORD'),
                    string(credentialsId: 'azure-tenant', variable: 'AZ_TENANT')
                ]) {
                    sh '''
                        az login --service-principal --username "$AZ_USER" --password="$AZ_PASSWORD" --tenant "$AZ_TENANT" --output none
                        az webapp sitecontainers update --name "$APP_NAME" --resource-group "$RESOURCE_GROUP" --container-name main --image "index.docker.io/$IMAGE:$TAG" --output none
                        az webapp restart --name "$APP_NAME" --resource-group "$RESOURCE_GROUP"
                        az logout
                    '''
                }
            }
        }

        stage('8. Verify') {
            steps {
                sh '''
                    for attempt in $(seq 1 40); do
                        reply=$(curl -s --max-time 20 "$APP_URL/health" || true)
                        if echo "$reply" | grep -q "version.*$TAG[^0-9]"; then
                            echo "Version $TAG is live at $APP_URL"
                            exit 0
                        fi
                        echo "Attempt $attempt: not ready yet"
                        sleep 15
                    done
                    echo "Version $TAG did not start in time"
                    exit 1
                '''
            }
        }
    }

    post {
        success { echo "Deployed ${env.TAG} to ${env.APP_URL}" }
        failure { echo 'Pipeline failed. Open the red stage to see why.' }
    }
}
