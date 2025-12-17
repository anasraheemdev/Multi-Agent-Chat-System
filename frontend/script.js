/**
 * Multi-Agent Chat System - Enhanced Frontend JavaScript
 * Professional UI with improved UX and real-time updates
 */

// Configuration
const API_URL = 'http://localhost:5000';

// DOM Elements
const queryForm = document.getElementById('query-form');
const queryInput = document.getElementById('query-input');
const submitBtn = document.getElementById('submit-btn');
const chatMessages = document.getElementById('chat-messages');
const traceContent = document.getElementById('trace-content');
const traceHeader = document.getElementById('trace-header');
const toggleTraceBtn = document.getElementById('toggle-trace');
const loadingOverlay = document.getElementById('loading-overlay');
const queryCountEl = document.getElementById('query-count');
const avgConfidenceEl = document.getElementById('avg-confidence');
const apiStatusBtn = document.getElementById('api-status-btn');
const apiStatusText = document.getElementById('api-status-text');

// State
let isProcessing = false;
let traceExpanded = true;
let queryCount = 0;
let confidenceSum = 0;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkBackendHealth();
    focusInput();
});

/**
 * Setup event listeners
 */
function setupEventListeners() {
    queryForm.addEventListener('submit', handleSubmit);
    traceHeader.addEventListener('click', toggleTrace);

    // Example query buttons
    const exampleBtns = document.querySelectorAll('.example-btn');
    exampleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const query = btn.getAttribute('data-query');
            queryInput.value = query;
            queryForm.dispatchEvent(new Event('submit'));
        });
    });

    // Agent cards hover effects
    const agentCards = document.querySelectorAll('.agent-card');
    agentCards.forEach(card => {
        card.addEventListener('mouseenter', () => {
            const agent = card.getAttribute('data-agent');
            highlightAgentInTrace(agent);
        });
    });
}

/**
 * Handle form submission
 */
async function handleSubmit(e) {
    e.preventDefault();

    const query = queryInput.value.trim();

    if (!query || isProcessing) {
        return;
    }

    // Clear welcome card on first query
    const welcomeCard = document.querySelector('.welcome-card');
    if (welcomeCard) {
        welcomeCard.style.display = 'none';
    }

    // Add user message
    addUserMessage(query);

    // Clear input
    queryInput.value = '';

    // Show loading state
    setProcessing(true);

    try {
        // Send request to backend
        const response = await fetch(`${API_URL}/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });

        if (!response.ok) {
            throw new Error(`Server responded with status ${response.status}`);
        }

        const data = await response.json();

        // Handle response
        if (data.success) {
            addAgentMessage(data.response, data.confidence, data.agents_used);
            displayTrace(data.trace);
            updateAgentStatus(data.agents_used);
            updateStats(data.confidence);
        } else {
            addErrorMessage(data.error || 'An error occurred while processing your query.');
        }

    } catch (error) {
        console.error('Error:', error);
        addErrorMessage(
            `Failed to connect to the backend server. Please ensure the server is running on ${API_URL}`
        );
    } finally {
        setProcessing(false);
        focusInput();
    }
}

/**
 * Add user message to chat
 */
function addUserMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user-message';
    messageDiv.innerHTML = `
        <div class="message-content">
            ${escapeHtml(text)}
        </div>
    `;
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

/**
 * Add agent response to chat
 */
function addAgentMessage(text, confidence, agentsUsed = []) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message agent-message';

    // Format the response text
    const formattedText = formatResponse(text);

    // Determine confidence level
    const confidenceClass = confidence >= 0.8 ? 'high' : confidence >= 0.5 ? 'medium' : 'low';
    const confidenceLabel = confidence >= 0.8 ? 'High' : confidence >= 0.5 ? 'Medium' : 'Low';

    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="message-header">
                <div class="agent-avatar">
                    <svg viewBox="0 0 24 24" fill="none">
                        <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2"/>
                        <path d="M2 17L12 22L22 17M2 12L12 17L22 12" stroke="currentColor" stroke-width="2"/>
                    </svg>
                </div>
                <span class="agent-label">AI Response</span>
            </div>
            <div class="message-text">${formattedText}</div>
            <div class="confidence-container">
                <div class="confidence-badge confidence-${confidenceClass}">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none">
                        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                        <path d="M8 12L11 15L16 9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                    ${confidenceLabel} Confidence (${(confidence * 100).toFixed(0)}%)
                </div>
                ${agentsUsed.length > 0 ? `
                    <div class="agents-used">
                        <svg viewBox="0 0 24 24" fill="none">
                            <path d="M17 21V19C17 17.9391 16.5786 16.9217 15.8284 16.1716C15.0783 15.4214 14.0609 15 13 15H5C3.93913 15 2.92172 15.4214 2.17157 16.1716C1.42143 16.9217 1 17.9391 1 19V21" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <circle cx="9" cy="7" r="4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M23 21V19C22.9993 18.1137 22.7044 17.2528 22.1614 16.5523C21.6184 15.8519 20.8581 15.3516 20 15.13" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                            <path d="M16 3.13C16.8604 3.35031 17.623 3.85071 18.1676 4.55232C18.7122 5.25392 19.0078 6.11683 19.0078 7.005C19.0078 7.89318 18.7122 8.75608 18.1676 9.45769C17.623 10.1593 16.8604 10.6597 16 10.88" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                        ${agentsUsed.join(', ')}
                    </div>
                ` : ''}
            </div>
        </div>
    `;
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

/**
 * Add error message
 */
function addErrorMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'error-message';
    messageDiv.innerHTML = `
        <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <path d="M12 8V12M12 16H12.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <div>
            <strong>Error:</strong> ${escapeHtml(text)}
        </div>
    `;
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

/**
 * Display agent collaboration trace
 */
function displayTrace(trace) {
    // Clear existing trace
    traceContent.innerHTML = '';

    if (!trace || trace.length === 0) {
        traceContent.innerHTML = '<div class="trace-empty">No trace data available</div>';
        return;
    }

    // Add trace entries
    trace.forEach(entry => {
        const traceDiv = document.createElement('div');

        const agentClass = entry.agent.toLowerCase().replace(/agent|_/g, '');
        const levelClass = entry.level === 'ERROR' ? 'error' : '';

        traceDiv.className = `trace-entry ${agentClass} ${levelClass}`;

        const timestamp = new Date(entry.timestamp).toLocaleTimeString();

        traceDiv.innerHTML = `
            <span class="trace-timestamp">${timestamp}</span>
            <span class="trace-agent">${entry.agent}:</span>
            <span class="trace-message">${escapeHtml(entry.message)}</span>
        `;

        traceContent.appendChild(traceDiv);
    });

    // Scroll trace to bottom
    traceContent.scrollTop = traceContent.scrollHeight;

    // Ensure trace is expanded
    if (!traceExpanded) {
        toggleTrace();
    }
}

/**
 * Toggle trace panel
 */
function toggleTrace() {
    traceExpanded = !traceExpanded;

    if (traceExpanded) {
        traceContent.classList.remove('hidden');
        toggleTraceBtn.classList.remove('collapsed');
    } else {
        traceContent.classList.add('hidden');
        toggleTraceBtn.classList.add('collapsed');
    }
}

/**
 * Update agent status dynamically
 */
function updateAgentStatus(agentsUsed) {
    const agentCards = document.querySelectorAll('.agent-card');

    // Reset all to ready
    agentCards.forEach(card => {
        const status = card.querySelector('.agent-status');
        status.className = 'agent-status ready';
        status.textContent = 'Ready';
    });

    // Highlight used agents temporarily
    agentsUsed.forEach(agentName => {
        const agentType = agentName.toLowerCase().replace('agent', '');
        const card = document.querySelector(`[data-agent="${agentType}"]`);
        if (card) {
            const status = card.querySelector('.agent-status');
            status.className = 'agent-status working';
            status.textContent = 'Working';

            setTimeout(() => {
                status.className = 'agent-status ready';
                status.textContent = 'Ready';
            }, 2000);
        }
    });
}

/**
 * Update statistics
 */
function updateStats(confidence) {
    queryCount++;
    confidenceSum += confidence;
    const avgConfidence = confidenceSum / queryCount;

    queryCountEl.textContent = queryCount;
    avgConfidenceEl.textContent = (avgConfidence * 100).toFixed(0) + '%';
}

/**
 * Set processing state
 */
function setProcessing(processing) {
    isProcessing = processing;

    if (processing) {
        submitBtn.disabled = true;
        queryInput.disabled = true;
        loadingOverlay.classList.remove('hidden');
    } else {
        submitBtn.disabled = false;
        queryInput.disabled = false;
        loadingOverlay.classList.add('hidden');
    }
}

/**
 * Scroll chat to bottom
 */
function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Focus input field
 */
function focusInput() {
    queryInput.focus();
}

/**
 * Highlight agent in trace
 */
function highlightAgentInTrace(agent) {
    const entries = document.querySelectorAll(`.trace-entry.${agent}`);
    entries.forEach(entry => {
        entry.style.background = 'var(--bg-elevated)';
        setTimeout(() => {
            entry.style.background = '';
        }, 1000);
    });
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Format response text with markdown-like formatting
 */
function formatResponse(text) {
    let formatted = escapeHtml(text);

    // Bold
    formatted = formatted.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    // Italic
    formatted = formatted.replace(/\*(.+?)\*/g, '<em>$1</em>');

    // Line breaks
    formatted = formatted.replace(/\n/g, '<br>');

    // Lists
    formatted = formatted.replace(/^- (.+)$/gm, '<li>$1</li>');
    formatted = formatted.replace(/(<li>.*<\/li>(?:<br>)?)+/g, '<ul>$&</ul>');
    formatted = formatted.replace(/<ul>(<li>.*<\/li>)<br>/g, '<ul>$1');
    formatted = formatted.replace(/<br><\/ul>/g, '</ul>');
    formatted = formatted.replace(/<li>(.*)<\/li><br>/g, '<li>$1</li>');

    return formatted;
}

/**
 * Check backend server health
 */
async function checkBackendHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);
        if (response.ok) {
            console.log('✓ Backend server is running');
            const data = await response.json();

            // Update API status based on agents
            if (data.agents && data.agents.research) {
                apiStatusText.textContent = 'Groq AI Active';
                apiStatusBtn.style.borderColor = 'rgba(16, 185, 129, 0.3)';
                apiStatusBtn.style.background = 'rgba(16, 185, 129, 0.1)';
            }
        }
    } catch (error) {
        console.warn('⚠ Backend server is not responding.');
        apiStatusText.textContent = 'Backend Offline';
        apiStatusBtn.style.borderColor = 'rgba(239, 68, 68, 0.3)';
        apiStatusBtn.style.background = 'rgba(239, 68, 68, 0.1)';
    }
}

// Check backend health periodically
setInterval(checkBackendHealth, 30000);
