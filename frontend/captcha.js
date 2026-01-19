/**
 * ML-Based CAPTCHA - Frontend Behavior Collector
 * Invisibly tracks user behavior and sends to backend for analysis
 */

class BehaviorCollector {
    constructor() {
        // Behavioral data storage
        this.data = {
            mouseMoves: [],
            clicks: [],
            keystrokes: [],
            scrolls: [],
            focusChanges: [],
            timeOnPage: 0,
            focusChangeCount: 0
        };

        // Start time tracking
        this.startTime = Date.now();

        // Initialize event listeners
        this.initializeTracking();

        // Update UI metrics
        this.startMetricsUpdate();
    }

    initializeTracking() {
        // Track mouse movements
        document.addEventListener('mousemove', (e) => {
            this.data.mouseMoves.push({
                x: e.clientX,
                y: e.clientY,
                timestamp: Date.now()
            });
        });

        // Track clicks
        document.addEventListener('click', (e) => {
            this.data.clicks.push({
                x: e.clientX,
                y: e.clientY,
                timestamp: Date.now(),
                target: e.target.tagName
            });
        });

        // Track keystrokes
        document.addEventListener('keydown', (e) => {
            this.data.keystrokes.push({
                key: e.key.length === 1 ? 'char' : 'special', // Don't log actual keys for privacy
                timestamp: Date.now()
            });
        });

        // Track scrolling
        document.addEventListener('scroll', (e) => {
            this.data.scrolls.push({
                scrollY: window.scrollY,
                deltaY: e.deltaY || 0,
                timestamp: Date.now()
            });
        });

        // Track focus/blur events
        window.addEventListener('focus', () => {
            this.data.focusChanges.push({
                type: 'focus',
                timestamp: Date.now()
            });
            this.data.focusChangeCount++;
        });

        window.addEventListener('blur', () => {
            this.data.focusChanges.push({
                type: 'blur',
                timestamp: Date.now()
            });
            this.data.focusChangeCount++;
        });

        console.log('✓ Behavior tracking initialized');
    }

    startMetricsUpdate() {
        // Update UI metrics every 100ms
        setInterval(() => {
            this.updateMetricsDisplay();
        }, 100);
    }

    updateMetricsDisplay() {
        const timeElapsed = (Date.now() - this.startTime) / 1000;

        document.getElementById('mouseCount').textContent = this.data.mouseMoves.length;
        document.getElementById('clickCount').textContent = this.data.clicks.length;
        document.getElementById('keystrokeCount').textContent = this.data.keystrokes.length;
        document.getElementById('timeCount').textContent = timeElapsed.toFixed(1);
    }

    collectData() {
        // Calculate time on page
        this.data.timeOnPage = Date.now() - this.startTime;

        // Return copy of data
        return JSON.parse(JSON.stringify(this.data));
    }

    reset() {
        // Reset all data
        this.data = {
            mouseMoves: [],
            clicks: [],
            keystrokes: [],
            scrolls: [],
            focusChanges: [],
            timeOnPage: 0,
            focusChangeCount: 0
        };
        this.startTime = Date.now();
    }
}

// Initialize collector
const collector = new BehaviorCollector();

// API Configuration
const API_URL = 'http://localhost:5000/api/verify';

// Form submission handler
document.getElementById('demoForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    // Get form data
    const formData = new FormData(e.target);
    const username = formData.get('username');
    const email = formData.get('email');
    const message = formData.get('message');

    // Validate form
    if (!username || !email || !message) {
        alert('Please fill all fields');
        return;
    }

    // Show loading state
    const submitBtn = document.getElementById('submitBtn');
    submitBtn.disabled = true;
    submitBtn.querySelector('.btn-text').style.display = 'none';
    submitBtn.querySelector('.btn-loader').style.display = 'flex';
    submitBtn.querySelector('.btn-loader').style.alignItems = 'center';
    submitBtn.querySelector('.btn-loader').style.justifyContent = 'center';

    // Collect behavioral data
    const behaviorData = collector.collectData();

    console.log('Sending behavioral data:', {
        mouseMoves: behaviorData.mouseMoves.length,
        clicks: behaviorData.clicks.length,
        keystrokes: behaviorData.keystrokes.length,
        scrolls: behaviorData.scrolls.length,
        timeOnPage: behaviorData.timeOnPage
    });

    try {
        // Send to backend
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(behaviorData)
        });

        const result = await response.json();

        console.log('Backend response:', result);

        // Display result
        displayResult(result, { username, email, message });

    } catch (error) {
        console.error('Error:', error);

        // Show error
        displayError(error.message);
    } finally {
        // Reset button
        submitBtn.disabled = false;
        submitBtn.querySelector('.btn-text').style.display = 'inline';
        submitBtn.querySelector('.btn-loader').style.display = 'none';
    }
});

function displayResult(result, formData) {
    const resultCard = document.getElementById('resultCard');
    const resultTitle = document.getElementById('resultTitle');
    const resultMessage = document.getElementById('resultMessage');
    const resultDetails = document.getElementById('resultDetails');

    // Hide form
    document.querySelector('.demo-card').style.display = 'none';

    // Show result
    resultCard.style.display = 'block';

    if (result.isHuman) {
        // Human verified
        resultCard.className = 'result-card success';
        resultTitle.textContent = 'Verification Successful!';
        resultMessage.textContent = `Welcome, ${formData.username}! Your behavior appears human.`;

        resultDetails.innerHTML = `
            <h4>Verification Details</h4>
            <ul>
                <li><strong>Status:</strong> Human Verified ✓</li>
                <li><strong>Confidence:</strong> ${(result.confidence * 100).toFixed(1)}%</li>
                <li><strong>ML Prediction:</strong> ${result.details.ml_prediction}</li>
                <li><strong>Mouse Movements:</strong> ${result.details.metrics_summary.mouse_moves}</li>
                <li><strong>Clicks:</strong> ${result.details.metrics_summary.clicks}</li>
                <li><strong>Keystrokes:</strong> ${result.details.metrics_summary.keystrokes}</li>
                <li><strong>Time Spent:</strong> ${result.details.metrics_summary.time_spent.toFixed(1)}s</li>
            </ul>
        `;
    } else {
        // Bot detected
        resultCard.className = 'result-card bot-detected';
        resultTitle.textContent = 'Bot Behavior Detected';
        resultMessage.textContent = 'Your interaction patterns suggest automated behavior.';

        const flags = result.details.rule_based_flags || [];
        const flagsList = flags.length > 0
            ? flags.map(f => `<li>${f}</li>`).join('')
            : '<li>General bot-like patterns detected</li>';

        resultDetails.innerHTML = `
            <h4>Detection Details</h4>
            <ul>
                <li><strong>Status:</strong> Bot Detected 🤖</li>
                <li><strong>Confidence:</strong> ${(result.confidence * 100).toFixed(1)}%</li>
                <li><strong>ML Prediction:</strong> ${result.details.ml_prediction}</li>
            </ul>
            <h4 style="margin-top: 16px;">Detected Patterns</h4>
            <ul>
                ${flagsList}
            </ul>
            <h4 style="margin-top: 16px;">Behavioral Metrics</h4>
            <ul>
                <li><strong>Mouse Movements:</strong> ${result.details.metrics_summary.mouse_moves}</li>
                <li><strong>Clicks:</strong> ${result.details.metrics_summary.clicks}</li>
                <li><strong>Keystrokes:</strong> ${result.details.metrics_summary.keystrokes}</li>
                <li><strong>Time Spent:</strong> ${result.details.metrics_summary.time_spent.toFixed(1)}s</li>
            </ul>
        `;
    }
}

function displayError(errorMsg) {
    const resultCard = document.getElementById('resultCard');
    const resultTitle = document.getElementById('resultTitle');
    const resultMessage = document.getElementById('resultMessage');
    const resultDetails = document.getElementById('resultDetails');

    document.querySelector('.demo-card').style.display = 'none';
    resultCard.style.display = 'block';
    resultCard.className = 'result-card';

    resultTitle.textContent = 'Error Occurred';
    resultMessage.textContent = 'Unable to verify behavior. Please check if the backend server is running.';

    resultDetails.innerHTML = `
        <h4>Error Details</h4>
        <ul>
            <li><strong>Message:</strong> ${errorMsg}</li>
            <li><strong>Solution:</strong> Ensure Flask backend is running on http://localhost:5000</li>
            <li><strong>Command:</strong> cd backend && python app.py</li>
        </ul>
    `;
}

function resetDemo() {
    // Hide result
    document.getElementById('resultCard').style.display = 'none';

    // Show form
    document.querySelector('.demo-card').style.display = 'block';

    // Reset form
    document.getElementById('demoForm').reset();

    // Reset collector
    collector.reset();

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Health check on load
window.addEventListener('load', async () => {
    try {
        const response = await fetch('http://localhost:5000/api/health');
        const data = await response.json();
        console.log('✓ Backend connected:', data);

        if (!data.ml_model_loaded) {
            console.warn('⚠ ML model not loaded. Run: cd ml_training && python train_model.py');
        }
    } catch (error) {
        console.error('✗ Backend not reachable. Start it with: cd backend && python app.py');
    }
});