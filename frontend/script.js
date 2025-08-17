// frontend/script.js

document.addEventListener('DOMContentLoaded', () => {
    const zipFileInput = document.getElementById('zipFileInput');
    const buildButton = document.getElementById('buildButton');
    const validateButton = document.getElementById('validateButton');
    const simulateStartButton = document.getElementById('simulateStartButton');
    const simulatePauseButton = document.getElementById('simulatePauseButton');
    const simulateResumeButton = document.getElementById('simulateResumeButton');
    const injectFailureButton = document.getElementById('injectFailureButton');
    const recommendButton = document.getElementById('recommendButton');

    const topologyFrame = document.getElementById('topologyFrame');
    const reportOutput = document.getElementById('reportOutput');
    const logOutput = document.getElementById('logOutput');

    let logInterval = null;

    function disableAllButtons() {
        validateButton.disabled = true;
        simulateStartButton.disabled = true;
        simulatePauseButton.disabled = true;
        simulateResumeButton.disabled = true;
        injectFailureButton.disabled = true;
        recommendButton.disabled = true;
    }

    function enablePostBuildButtons() {
        validateButton.disabled = false;
        simulateStartButton.disabled = false;
        recommendButton.disabled = false;
        injectFailureButton.disabled = false;
    }

    function showTab(tabName) {
        document.querySelectorAll('.tab-content').forEach(tab => tab.style.display = 'none');
        document.querySelectorAll('.tab-button').forEach(button => button.classList.remove('active'));
        document.getElementById(`${tabName}-tab`).style.display = 'block';
        document.querySelector(`.tab-button[onclick="showTab('${tabName}')"]`).classList.add('active');
    }

    window.showTab = showTab; // Expose to global scope for HTML onclick

    buildButton.addEventListener('click', async () => {
        const file = zipFileInput.files[0];
        if (!file) {
            alert("Please select a ZIP file.");
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        reportOutput.textContent = 'Building topology...';
        disableAllButtons();
        
        try {
            const response = await fetch('http://127.0.0.1:5000/upload-configs', {
                method: 'POST',
                body: formData
            });
            const result = await response.json();
            
            if (response.ok) {
                reportOutput.textContent = result.message;
                topologyFrame.src = result.topology_html;
                enablePostBuildButtons();
            } else {
                reportOutput.textContent = `Error: ${result.error}`;
            }
        } catch (error) {
            reportOutput.textContent = `Error: Could not connect to backend.`;
        }
    });

    validateButton.addEventListener('click', async () => {
        reportOutput.textContent = 'Validating...';
        showTab('report');
        try {
            const response = await fetch('/validate');
            const result = await response.json();
            
            if (response.ok) {
                reportOutput.textContent = "--- Validation Report ---\n\n" + JSON.stringify(result, null, 2);
            } else {
                reportOutput.textContent = `Error: ${result.error}`;
            }
        } catch (error) {
            reportOutput.textContent = `Error: Could not connect to backend.`;
        }
    });

    simulateStartButton.addEventListener('click', async () => {
        logOutput.textContent = 'Starting simulation...';
        showTab('logs');
        try {
            const response = await fetch('/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action: 'start' })
            });
            const result = await response.json();
            
            if (response.ok) {
                logOutput.textContent = result.message + '\n';
                simulateStartButton.disabled = true;
                simulatePauseButton.disabled = false;
                simulateResumeButton.disabled = true;
                
                // Start polling for logs
                if (logInterval) clearInterval(logInterval);
                logInterval = setInterval(async () => {
                    const logsResponse = await fetch('/logs');
                    const logs = await logsResponse.json();
                    let allLogs = '';
                    for (const node in logs) {
                        allLogs += `--- ${node} Logs ---\n` + logs[node].join('\n') + '\n\n';
                    }
                    logOutput.textContent = allLogs;
                    logOutput.scrollTop = logOutput.scrollHeight;
                }, 1000); // Poll every 1 second
                
            } else {
                logOutput.textContent = `Error: ${result.error}`;
            }
        } catch (error) {
            logOutput.textContent = `Error: Could not connect to backend.`;
        }
    });

    simulatePauseButton.addEventListener('click', async () => {
        logOutput.textContent += '\nPausing simulation...';
        try {
            await fetch('/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action: 'pause' })
            });
            simulatePauseButton.disabled = true;
            simulateResumeButton.disabled = false;
            logOutput.textContent += '\nSimulation paused.';
        } catch (error) {
            logOutput.textContent += `\nError: Could not connect to backend.`;
        }
    });

    simulateResumeButton.addEventListener('click', async () => {
        logOutput.textContent += '\nResuming simulation...';
        try {
            await fetch('/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action: 'resume' })
            });
            simulatePauseButton.disabled = false;
            simulateResumeButton.disabled = true;
            logOutput.textContent += '\nSimulation resumed.';
        } catch (error) {
            logOutput.textContent += `\nError: Could not connect to backend.`;
        }
    });
    
    injectFailureButton.addEventListener('click', async () => {
        const target = document.getElementById('failureTarget').value;
        if (!target) {
            alert("Please specify a target node (e.g., R1,R2) for failure injection.");
            return;
        }
        logOutput.textContent += `\nInjecting failure on ${target}...`;
        try {
            const targetsArray = target.split(',').map(t => t.trim());
            const response = await fetch('/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action: 'inject_failure', targets: targetsArray })
            });
            const result = await response.json();
            logOutput.textContent += `\n${result.message}`;
        } catch (error) {
            logOutput.textContent += `\nError: Could not connect to backend.`;
        }
    });

    recommendButton.addEventListener('click', async () => {
        reportOutput.textContent = 'Generating recommendations...';
        showTab('report');
        try {
            const response = await fetch('/recommend');
            const result = await response.json();
            
            if (response.ok) {
                reportOutput.textContent = "--- Recommendations ---\n\n" + JSON.stringify(result, null, 2);
            } else {
                reportOutput.textContent = `Error: ${result.error}`;
            }
        } catch (error) {
            reportOutput.textContent = `Error: Could not connect to backend.`;
        }
    });
});
