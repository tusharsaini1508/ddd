// Global variables
let currentMatches = [];
let currentMatchIndex = 0;
let currentChatMatchId = null;

// Login
function showLogin() {
    document.getElementById('login-form').style.display = 'block';
    document.getElementById('register-link').style.display = 'block';
    document.querySelectorAll('.auth-tab')[0].classList.add('active');
    document.querySelectorAll('.auth-tab')[1].classList.remove('active');
}

function showRegister() {
    window.location.href = '/register';
}

async function login() {
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    
    const response = await fetch('/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
    });
    
    const result = await response.json();
    
    if (result.success) {
        window.location.href = '/matches';
    } else {
        document.getElementById('login-error').textContent = result.message;
    }
}

// Registration
let currentStep = 1;

function nextStep(step) {
    document.querySelector(`.form-step[data-step="${currentStep}"]`).classList.remove('active');
    document.querySelector(`.form-step[data-step="${step}"]`).classList.add('active');
    currentStep = step;
}

function prevStep(step) {
    nextStep(step);
}

async function submitRegistration() {
    const data = {
        name: document.getElementById('name').value,
        email: document.getElementById('email').value,
        password: document.getElementById('password').value,
        gender: document.getElementById('gender').value,
        age: document.getElementById('age').value,
        dob: document.getElementById('dob').value,
        time_of_birth: document.getElementById('time_of_birth').value,
        place_of_birth: document.getElementById('place_of_birth').value,
        looking_for: document.getElementById('looking_for').value,
        min_age: document.getElementById('min_age').value,
        max_age: document.getElementById('max_age').value,
        bio: document.getElementById('bio').value
    };
    
    document.getElementById('loading-message').style.display = 'block';
    
    const response = await fetch('/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });
    
    const result = await response.json();
    
    document.getElementById('loading-message').style.display = 'none';
    
    if (result.success) {
        window.location.href = '/matches';
    } else {
        document.getElementById('register-error').textContent = result.message;
    }
}

// Matches/Swipe
async function loadMatches() {
    const response = await fetch('/api/get-matches');
    currentMatches = await response.json();
    
    if (currentMatches.length === 0) {
        document.getElementById('no-matches').style.display = 'block';
        document.getElementById('card-stack').style.display = 'none';
        return;
    }
    
    displayCurrentCard();
}

function displayCurrentCard() {
    if (currentMatchIndex >= currentMatches.length) {
        document.getElementById('no-matches').style.display = 'block';
        document.getElementById('card-stack').innerHTML = '';
        return;
    }
    
    const match = currentMatches[currentMatchIndex];
    
    const card = document.createElement('div');
    card.className = 'swipe-card';
    card.innerHTML = `
        <div class="card-image">
            <span style="font-size: 5em;">👤</span>
        </div>
        <div class="card-info">
            <div class="card-name">${match.name}, ${match.age}</div>
            <div class="card-details">
                🌟 ${match.nakshatra} | ${match.element}
            </div>
            <div class="card-details">${match.bio || 'No bio yet'}</div>
            <div class="compatibility-meter">
                <div style="font-size: 0.9em; color: #666;">Cosmic Compatibility</div>
                <div class="compatibility-score">${match.compatibility}%</div>
            </div>
        </div>
    `;
    
    document.getElementById('card-stack').innerHTML = '';
    document.getElementById('card-stack').appendChild(card);
}

async function swipeLeft() {
    await swipe('dislike');
}

async function swipeRight() {
    await swipe('like');
}

async function superLike() {
    await swipe('super_like');
}

async function swipe(action) {
    if (currentMatchIndex >= currentMatches.length) return;
    
    const match = currentMatches[currentMatchIndex];
    
    const response = await fetch('/api/swipe', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            target_id: match.user_id,
            action: action
        })
    });
    
    const result = await response.json();
    
    if (result.message === "It's a match!") {
        showMatchModal(match);
    }
    
    currentMatchIndex++;
    displayCurrentCard();
}

function showMatchModal(match) {
    document.getElementById('match-name').textContent = match.name;
    document.getElementById('match-percentage').textContent = match.compatibility;
    document.getElementById('match-modal').classList.add('show');
}

function closeMatchModal() {
    document.getElementById('match-modal').classList.remove('show');
}

// My Matches & Chat
async function loadMyMatches() {
    const response = await fetch('/api/my-matches');
    const matches = await response.json();
    
    const container = document.getElementById('matches-list-content');
    container.innerHTML = '';
    
    matches.forEach(match => {
        const item = document.createElement('div');
        item.className = 'match-item';
        item.onclick = () => openChat(match);
        item.innerHTML = `
            <div class="match-avatar">👤</div>
            <div class="match-info">
                <h4>${match.name}, ${match.age}</h4>
                <span class="match-compatibility-badge">${match.compatibility}% Match</span>
            </div>
        `;
        container.appendChild(item);
    });
}

async function openChat(match) {
    currentChatMatchId = match.match_id;
    
    document.getElementById('chat-header').style.display = 'block';
    document.getElementById('chat-user-name').textContent = `${match.name}, ${match.age}`;
    document.getElementById('chat-user-compatibility').textContent = `${match.compatibility}% Compatible • ${match.nakshatra}`;
    document.getElementById('message-input-container').style.display = 'flex';
    
    await loadMessages();
    
    setInterval(loadMessages, 3000);
}

async function loadMessages() {
    if (!currentChatMatchId) return;
    
    const response = await fetch(`/api/get-messages/${currentChatMatchId}`);
    const messages = await response.json();
    
    const container = document.getElementById('messages-container');
    container.innerHTML = '';
    
    messages.forEach(msg => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${msg.sender_id === 'current_user' ? 'sent' : 'received'}`;
        messageDiv.textContent = msg.message;
        container.appendChild(messageDiv);
    });
    
    container.scrollTop = container.scrollHeight;
}

async function sendMessage() {
    const input = document.getElementById('message-input');
    const message = input.value.trim();
    
    if (!message) return;
    
    await fetch('/api/send-message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            match_id: currentChatMatchId,
            message: message
        })
    });
    
    input.value = '';
    await loadMessages();
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    if (document.querySelector('.matches-page')) {
        loadMatches();
    }
    
    if (document.querySelector('.chat-page')) {
        loadMyMatches();
    }
    
    // Enter key for sending messages
    const messageInput = document.getElementById('message-input');
    if (messageInput) {
        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    }
});
