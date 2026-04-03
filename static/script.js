// VoidDNS - JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('scanForm');
    const scanButton = document.getElementById('scanButton');
    const progressContainer = document.getElementById('progressContainer');
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    const errorContainer = document.getElementById('errorContainer');
    const errorText = document.getElementById('errorText');
    const successContainer = document.getElementById('successContainer');
    const successText = document.getElementById('successText');

    // Hide messages on input
    const domainInput = document.getElementById('domain');
    domainInput.addEventListener('input', function() {
        hideMessages();
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        // Get form values
        const domain = document.getElementById('domain').value.trim();
        const enableSubdomainDiscovery = document.getElementById('enableSubdomainDiscovery').checked;
        const customResolver = document.getElementById('customResolver').value.trim();

        // Validate domain
        if (!domain) {
            showError('Please enter a domain name');
            return;
        }

        // Basic domain validation
        if (!isValidDomain(domain)) {
            showError('Please enter a valid domain name (e.g., example.com)');
            return;
        }

        // Hide messages
        hideMessages();

        // Prepare request body
        const requestBody = {
            domain: domain,
            enable_subdomain_discovery: enableSubdomainDiscovery
        };

        if (customResolver) {
            requestBody.custom_resolver = customResolver;
        }

        // Disable button and show progress
        scanButton.disabled = true;
        showProgress('Initializing scan...', 10);

        try {
            // Simulate progress updates
            const progressInterval = setInterval(() => {
                const currentWidth = parseInt(progressBar.style.width || '10');
                if (currentWidth < 90) {
                    const newWidth = Math.min(currentWidth + 5, 90);
                    updateProgress(newWidth);

                    // Update message based on progress
                    if (newWidth < 30) {
                        updateProgressText('Detecting wildcard DNS...');
                    } else if (newWidth < 60) {
                        updateProgressText('Discovering subdomains...');
                    } else {
                        updateProgressText('Scanning DNS records...');
                    }
                }
            }, 500);

            // Make API request
            const response = await fetch('/scan', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestBody)
            });

            // Clear progress interval
            clearInterval(progressInterval);

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Scan failed');
            }

            // Get filename from headers
            const contentDisposition = response.headers.get('Content-Disposition');
            let filename = 'dns_report.xlsx';
            if (contentDisposition) {
                const filenameMatch = contentDisposition.match(/filename="?(.+)"?/);
                if (filenameMatch) {
                    filename = filenameMatch[1];
                }
            }

            // Download the file
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            // Show success
            updateProgress(100);
            updateProgressText('Scan complete!');
            setTimeout(() => {
                hideProgress();
                showSuccess(`Successfully scanned ${domain}. Excel file downloaded.`);
            }, 1000);

        } catch (error) {
            hideProgress();
            showError(error.message || 'An error occurred during the scan');
        } finally {
            scanButton.disabled = false;
        }
    });

    // Helper functions
    function isValidDomain(domain) {
        // Basic domain validation regex
        const domainRegex = /^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$/;

        // Remove common prefixes if present
        domain = domain.replace(/^https?:\/\//, '').replace(/^www\./, '');

        return domainRegex.test(domain);
    }

    function showProgress(message, progress) {
        progressContainer.style.display = 'block';
        progressText.textContent = message;
        progressBar.style.width = progress + '%';
    }

    function hideProgress() {
        progressContainer.style.display = 'none';
        progressBar.style.width = '0%';
    }

    function updateProgress(progress) {
        progressBar.style.width = progress + '%';
    }

    function updateProgressText(message) {
        progressText.textContent = message;
    }

    function showError(message) {
        errorContainer.style.display = 'flex';
        errorText.textContent = message;
    }

    function hideError() {
        errorContainer.style.display = 'none';
        errorText.textContent = '';
    }

    function showSuccess(message) {
        successContainer.style.display = 'flex';
        successText.textContent = message;
    }

    function hideSuccess() {
        successContainer.style.display = 'none';
        successText.textContent = '';
    }

    function hideMessages() {
        hideError();
        hideSuccess();
    }
});
