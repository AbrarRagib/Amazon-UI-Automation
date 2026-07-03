pipeline {
    agent any

    parameters {
        choice(name: 'BROWSER', choices: ['chrome', 'firefox', 'edge'],
               description: 'Browser for this run')
        choice(name: 'SUITE', choices: ['smoke', 'regression', 'validation', 'data_driven', 'all'],
               description: 'Marker-based suite selection')
    }

    options {
        timestamps()
        timeout(time: 45, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        HEADLESS = 'true'
        BROWSER  = "${params.BROWSER}"
        RUN_AUTH_TESTS = 'false'
        RUN_CHECKOUT_TESTS = 'false'
        RUN_PROFILE_TESTS = 'false'
    }

    stages {
        stage('Setup') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . .venv/bin/activate
                    if [ "$SUITE" = "all" ]; then
                        pytest --reruns 1 --reruns-delay 3
                    else
                        pytest -m "$SUITE" --reruns 1 --reruns-delay 3
                    fi
                '''
            }
        }
    }

    post {
        always {
            publishHTML(target: [
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'Pytest HTML Report',
                keepAll: true, allowMissing: true, alwaysLinkToLastBuild: true
            ])
            allure(results: [[path: 'reports/allure-results']])
            archiveArtifacts artifacts: 'reports/screenshots/**, reports/test_run.log',
                             allowEmptyArchive: true
        }
    }
}
