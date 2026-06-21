/* Smart Exam Evaluator - Main JavaScript */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    initializeTooltips();
    
    // Add confirm dialog for delete actions
    addDeleteConfirmation();
    
    // Enable form validation
    enableFormValidation();
});

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Add delete confirmation dialog
 */
function addDeleteConfirmation() {
    const deleteLinks = document.querySelectorAll('a[data-confirm]');
    deleteLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm') || 'Are you sure?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
}

/**
 * Enable form validation
 */
function enableFormValidation() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!this.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            this.classList.add('was-validated');
        }, false);
    });
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
    }
}

/**
 * Debounce function for search
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Highlight search results
 */
function highlightSearchResults(searchTerm) {
    const elements = document.querySelectorAll('[data-searchable]');
    elements.forEach(el => {
        if (el.textContent.toLowerCase().includes(searchTerm.toLowerCase())) {
            el.style.display = '';
            el.classList.add('highlight');
        } else {
            el.style.display = 'none';
        }
    });
}

/**
 * Format exam date
 */
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

/**
 * Calculate grade from percentage
 */
function getGrade(percentage) {
    if (percentage >= 90) return 'A';
    if (percentage >= 80) return 'B';
    if (percentage >= 70) return 'C';
    if (percentage >= 60) return 'D';
    return 'F';
}

/**
 * Get grade badge color
 */
function getGradeBadgeColor(grade) {
    const colors = {
        'A': 'success',
        'B': 'primary',
        'C': 'info',
        'D': 'warning',
        'F': 'danger'
    };
    return colors[grade] || 'secondary';
}

/**
 * Validate file size
 */
function validateFileSize(input, maxSizeMB = 30) {
    if (input.files && input.files[0]) {
        const fileSizeMB = input.files[0].size / (1024 * 1024);
        if (fileSizeMB > maxSizeMB) {
            showToast(`File size exceeds ${maxSizeMB}MB limit`, 'danger');
            input.value = '';
            return false;
        }
        return true;
    }
    return false;
}

/**
 * Validate file type
 */
function validateFileType(input, allowedTypes = ['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png']) {
    if (input.files && input.files[0]) {
        const fileName = input.files[0].name.toLowerCase();
        const fileExtension = fileName.split('.').pop();
        
        if (!allowedTypes.includes(fileExtension)) {
            showToast(`File type .${fileExtension} is not allowed`, 'danger');
            input.value = '';
            return false;
        }
        return true;
    }
    return false;
}

/**
 * Format marks with decimals
 */
function formatMarks(marks, decimals = 2) {
    return parseFloat(marks).toFixed(decimals);
}

/**
 * Show loading spinner
 */
function showLoadingSpinner(element) {
    if (element) {
        element.innerHTML = '<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div> Loading...';
    }
}

/**
 * Hide loading spinner
 */
function hideLoadingSpinner(element, text) {
    if (element) {
        element.innerHTML = text;
    }
}

/**
 * Handle AJAX requests
 */
async function makeRequest(url, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            }
        };
        
        if (data && method !== 'GET') {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(url, options);
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.error || 'An error occurred');
        }
        
        return result;
    } catch (error) {
        console.error('Request error:', error);
        showToast(error.message, 'danger');
        throw error;
    }
}

/**
 * Get CSRF token from cookies
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Enable real-time search
 */
function enableRealtimeSearch(inputSelector, resultsSelector) {
    const input = document.querySelector(inputSelector);
    const results = document.querySelector(resultsSelector);
    
    if (input && results) {
        input.addEventListener('keyup', debounce(function() {
            const searchTerm = this.value.trim();
            if (searchTerm) {
                highlightSearchResults(searchTerm);
            } else {
                document.querySelectorAll('[data-searchable]').forEach(el => {
                    el.style.display = '';
                    el.classList.remove('highlight');
                });
            }
        }, 300));
    }
}

/**
 * Export table to CSV
 */
function exportTableToCSV(tableId, filename = 'export.csv') {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    let csv = [];
    const rows = table.querySelectorAll('tr');
    
    rows.forEach(row => {
        let rowData = [];
        row.querySelectorAll('td, th').forEach(cell => {
            rowData.push('"' + cell.textContent + '"');
        });
        csv.push(rowData.join(','));
    });
    
    downloadCSV(csv.join('\n'), filename);
}

/**
 * Download CSV file
 */
function downloadCSV(csv, filename) {
    const csvFile = new Blob([csv], { type: 'text/csv' });
    const downloadLink = document.createElement('a');
    downloadLink.href = URL.createObjectURL(csvFile);
    downloadLink.download = filename;
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
}

console.log('Smart Exam Evaluator - Main JS Loaded');
