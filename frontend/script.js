/**
 * AI Sanity Check - Enhanced Frontend JavaScript
 * Production-ready with accessibility, keyboard shortcuts, filtering, and toasts
 */

// API Configuration
const API_BASE = window.location.origin;
const API_VERIFY = `${API_BASE}/api/verify`;
const API_STATS = `${API_BASE}/api/stats`;

// DOM Elements
const codeInput = document.getElementById('code-input');
const lineNumbers = document.getElementById('line-numbers');
const verifyBtn = document.getElementById('verify-btn');
const verifyText = document.getElementById('verify-text');
const btnSpinner = document.getElementById('btn-spinner');
const clearBtn = document.getElementById('clear-btn');
const exampleBtn = document.getElementById('example-btn');
const resultsSection = document.getElementById('results-section');
const resultsList = document.getElementById('results-list');
const summaryBadge = document.getElementById('summary-badge');
const summaryMessage = document.getElementById('summary-message');
const loadingEl = document.getElementById('loading');
const errorEl = document.getElementById('error');
const errorMessage = document.getElementById('error-message');
const retryBtn = document.getElementById('retry-btn');
const indexCount = document.getElementById('index-count');
const toastContainer = document.getElementById('toast-container');

// Stats elements
const statVerified = document.getElementById('stat-verified');
const statCaution = document.getElementById('stat-caution');
const statHallucination = document.getElementById('stat-hallucination');

// Filter elements
const filterTabs = document.querySelectorAll('.filter-tab');
const countAll = document.getElementById('count-all');
const countIssues = document.getElementById('count-issues');
const countVerified = document.getElementById('count-verified');

// Store current results for filtering
let currentResults = [];
let currentFilter = 'all';

// Example code with hallucination
const EXAMPLE_CODE = `import boto3
from datetime import datetime
import pandas as pd

# Create S3 client
s3 = boto3.client('s3')

# ✓ REAL method - list_buckets exists
buckets = s3.list_buckets()

# ✗ HALLUCINATION - createTemporaryLink does NOT exist!
# The AI invented this method
download_link = s3.createTemporaryLink(
    Bucket='my-bucket',
    Key='receipt.pdf',
    ExpiresIn=3600
)

# ✓ REAL method - The correct way to do this
# real_link = s3.generate_presigned_url('get_object', ...)

# ✓ REAL pandas method
df = pd.read_csv('data.csv')
df.head()

# Print results
print(f"Generated at: {datetime.now()}")
print(f"Found {len(buckets['Buckets'])} buckets")
`;

/**
 * Initialize the application
 */
async function init() {
    updateLineNumbers();
    await loadStats();
    setupEventListeners();
    setupFilterTabs();
}

/**
 * Load and display index statistics
 */
async function loadStats() {
    try {
        const response = await fetch(API_STATS);
        if (response.ok) {
            const data = await response.json();
            indexCount.textContent = `${data.total_functions.toLocaleString()} functions indexed`;
        }
    } catch (e) {
        indexCount.textContent = 'Index ready';
    }
}

/**
 * Setup all event listeners
 */
function setupEventListeners() {
    // Button events
    verifyBtn.addEventListener('click', verifyCode);
    clearBtn.addEventListener('click', clearAll);
    exampleBtn.addEventListener('click', loadExample);
    retryBtn.addEventListener('click', verifyCode);

    // Code input events
    codeInput.addEventListener('input', updateLineNumbers);
    codeInput.addEventListener('scroll', syncLineNumbersScroll);
    codeInput.addEventListener('keydown', handleKeyDown);
}

/**
 * Setup filter tab functionality
 */
function setupFilterTabs() {
    filterTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const filter = tab.dataset.filter;
            setActiveFilter(filter);
            filterResults(filter);
        });
    });
}

/**
 * Set active filter tab
 */
function setActiveFilter(filter) {
    currentFilter = filter;
    filterTabs.forEach(tab => {
        tab.classList.toggle('active', tab.dataset.filter === filter);
        tab.setAttribute('aria-selected', tab.dataset.filter === filter);
    });
}

/**
 * Filter displayed results
 */
function filterResults(filter) {
    const cards = resultsList.querySelectorAll('.result-card');

    cards.forEach(card => {
        if (filter === 'all') {
            card.style.display = '';
        } else if (filter === 'hallucination') {
            const isIssue = card.classList.contains('hallucination') || card.classList.contains('caution');
            card.style.display = isIssue ? '' : 'none';
        } else if (filter === 'verified') {
            card.style.display = card.classList.contains('verified') ? '' : 'none';
        }
    });
}

/**
 * Update filter counts
 */
function updateFilterCounts(results) {
    const counts = {
        all: results.length,
        issues: results.filter(r => r.status === 'hallucination' || r.status === 'caution').length,
        verified: results.filter(r => r.status === 'verified').length
    };

    countAll.textContent = counts.all;
    countIssues.textContent = counts.issues;
    countVerified.textContent = counts.verified;
}

/**
 * Update line numbers in the code editor
 */
function updateLineNumbers() {
    const lines = codeInput.value.split('\n').length;
    const numbers = Array.from({ length: lines }, (_, i) => i + 1).join('\n');
    lineNumbers.textContent = numbers;
}

/**
 * Sync line numbers scroll with textarea
 */
function syncLineNumbersScroll() {
    lineNumbers.scrollTop = codeInput.scrollTop;
}

/**
 * Handle keyboard shortcuts
 */
function handleKeyDown(e) {
    // Ctrl/Cmd + Enter to verify
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        verifyCode();
    }

    // Tab key for indentation
    if (e.key === 'Tab') {
        e.preventDefault();
        const start = codeInput.selectionStart;
        const end = codeInput.selectionEnd;
        codeInput.value = codeInput.value.substring(0, start) + '    ' + codeInput.value.substring(end);
        codeInput.selectionStart = codeInput.selectionEnd = start + 4;
        updateLineNumbers();
    }
}

/**
 * Show loading state
 */
function showLoading() {
    loadingEl.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    errorEl.classList.add('hidden');
    verifyBtn.disabled = true;
    verifyText.textContent = 'Analyzing...';
    btnSpinner.classList.remove('hidden');
}

/**
 * Hide loading state
 */
function hideLoading() {
    loadingEl.classList.add('hidden');
    verifyBtn.disabled = false;
    verifyText.textContent = 'Verify Code';
    btnSpinner.classList.add('hidden');
}

/**
 * Show error message
 */
function showError(message) {
    hideLoading();
    errorEl.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    errorMessage.textContent = message;
    showToast(message, 'error');
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <span class="toast-icon">${type === 'success' ? '✓' : type === 'error' ? '✗' : 'ℹ'}</span>
        <span class="toast-message">${escapeHtml(message)}</span>
    `;

    toastContainer.appendChild(toast);

    // Auto-remove after 4 seconds
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

/**
 * Create a result card element
 */
function createResultCard(result, index) {
    const card = document.createElement('div');
    card.className = `result-card ${result.status}`;
    card.style.animationDelay = `${index * 50}ms`;
    card.setAttribute('role', 'listitem');

    let suggestionsHtml = '';
    if (result.suggestions && result.suggestions.length > 0) {
        suggestionsHtml = `
            <div class="result-suggestions">
                <div class="result-suggestions-label">💡 Did you mean:</div>
                ${result.suggestions.map(s => `<span class="suggestion-tag">${escapeHtml(s)}</span>`).join('')}
            </div>
        `;
    }

    const statusIcon = {
        green: '✓',
        yellow: '⚡',
        red: '✗',
        gray: '?'
    }[result.color] || '?';

    card.innerHTML = `
        <div class="result-header">
            <div class="result-status ${result.color}" title="${result.status}" aria-label="${result.status}"></div>
            <span class="result-function">${escapeHtml(result.function_call)}</span>
            <span class="result-line">Line ${result.line_number}</span>
        </div>
        <div class="result-message">${escapeHtml(result.message)}</div>
        ${suggestionsHtml}
    `;

    return card;
}

/**
 * Display verification results
 */
function displayResults(data) {
    hideLoading();
    resultsSection.classList.remove('hidden');
    errorEl.classList.add('hidden');

    // Store results for filtering
    currentResults = data.results;

    // Update stats
    statVerified.textContent = data.summary.verified;
    statCaution.textContent = data.summary.caution;
    statHallucination.textContent = data.summary.hallucination;

    // Update filter counts
    updateFilterCounts(data.results);

    // Update summary message
    summaryMessage.textContent = data.summary.message;

    // Update summary badge
    if (data.summary.hallucination > 0) {
        summaryBadge.textContent = '⚠️ Issues Found';
        summaryBadge.className = 'summary-badge danger';
        showToast(`Found ${data.summary.hallucination} potential hallucination(s)`, 'error');
    } else if (data.summary.caution > 0) {
        summaryBadge.textContent = '⚡ Needs Review';
        summaryBadge.className = 'summary-badge warning';
        showToast('Some functions need manual review', 'info');
    } else if (data.summary.verified > 0) {
        summaryBadge.textContent = '✓ All Clear';
        summaryBadge.className = 'summary-badge success';
        showToast('All functions verified!', 'success');
    } else {
        summaryBadge.textContent = 'No Results';
        summaryBadge.className = 'summary-badge';
    }

    // Clear and populate results list
    resultsList.innerHTML = '';

    if (data.results.length === 0) {
        resultsList.innerHTML = `
            <div class="result-card">
                <div class="result-message">No function calls found in the code.</div>
            </div>
        `;
        return;
    }

    // Sort results: hallucinations first, then caution, then verified
    const sortOrder = { hallucination: 0, caution: 1, unknown: 2, verified: 3 };
    const sortedResults = [...data.results].sort((a, b) =>
        (sortOrder[a.status] ?? 99) - (sortOrder[b.status] ?? 99)
    );

    sortedResults.forEach((result, index) => {
        resultsList.appendChild(createResultCard(result, index));
    });

    // Reset filter to 'all'
    setActiveFilter('all');

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Verify the code in the input
 */
async function verifyCode() {
    const code = codeInput.value.trim();

    if (!code) {
        showToast('Please enter some Python code to verify', 'error');
        codeInput.focus();
        return;
    }

    showLoading();

    try {
        const response = await fetch(API_VERIFY, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code }),
        });

        if (response.status === 429) {
            throw new Error('Rate limit exceeded. Please wait a moment and try again.');
        }

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Server error: ${response.status}`);
        }

        const data = await response.json();
        displayResults(data);

    } catch (error) {
        console.error('Verification error:', error);

        if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
            showError('Could not connect to the server. Make sure the backend is running.');
        } else {
            showError(error.message || 'An unexpected error occurred.');
        }
    }
}

/**
 * Clear the input and results
 */
function clearAll() {
    codeInput.value = '';
    updateLineNumbers();
    resultsSection.classList.add('hidden');
    errorEl.classList.add('hidden');
    currentResults = [];
    codeInput.focus();
    showToast('Cleared', 'info');
}

/**
 * Load example code
 */
function loadExample() {
    codeInput.value = EXAMPLE_CODE;
    updateLineNumbers();
    resultsSection.classList.add('hidden');
    errorEl.classList.add('hidden');
    codeInput.focus();
    showToast('Example loaded - click Verify to analyze', 'info');
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', init);

// Log initialization
console.log('%c🔍 AI Sanity Check', 'font-size: 20px; font-weight: bold; color: #6366f1');
console.log('%cDetect AI hallucinations in your code', 'font-size: 12px; color: #a1a1aa');
