// ===== Configuration =====
const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

// ===== State =====
let state = {
    user: null,
    token: null,
    conversationId: null,
    messages: [],
    isTyping: false,
    autoPlayVoice: false
};

// ===== DOM Elements =====
const elements = {
    // Auth Screen
    authScreen: document.getElementById('authScreen'),
    chatScreen: document.getElementById('chatScreen'),
    loginTab: document.getElementById('loginTab'),
    registerTab: document.getElementById('registerTab'),
    loginForm: document.getElementById('loginForm'),
    registerForm: document.getElementById('registerForm'),
    authMessage: document.getElementById('authMessage'),
    
    // Chat Screen
    sidebar: document.getElementById('sidebar'),
    messagesContainer: document.getElementById('messagesContainer'),
    chatInput: document.getElementById('messageInput'),
    sendBtn: document.getElementById('sendBtn'),
    typingStatus: document.getElementById('typingStatus'),
    userDisplayName: document.getElementById('userDisplayName'),
    
    // Modals
    profileModal: document.getElementById('profileModal'),
    emojiPicker: document.getElementById('emojiPicker'),
    
    // Profile Form
    profileDisplayName: document.getElementById('profileName'),
    profileNickname: document.getElementById('profileCompanionName'),
    profileUserInitial: document.getElementById('sidebarUserInitial')
};

// ===== Initialize =====
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    setupEventListeners();
});

// ===== Auth Functions =====
function checkAuth() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
    if (token && user) {
        state.token = token;
        state.user = JSON.parse(user);
        showChatScreen();
        loadProfile();
    } else {
        showAuthScreen();
    }
}

async function login(email, password) {
    try {
        showAuthMessage('Logging in...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Login failed');
        }
        
        // Save auth data
        state.token = data.access_token;
        state.user = { id: data.user_id, email: email };
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user', JSON.stringify(state.user));
        
        showAuthMessage('Login successful!');
        setTimeout(() => {
            showChatScreen();
            loadProfile();
        }, 500);
        
    } catch (error) {
        showAuthMessage(error.message, 'error');
    }
}

async function register(displayName, email, password) {
    try {
        showAuthMessage('Creating account...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                email, 
                password,
                name: displayName
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Registration failed');
        }
        
        // Save auth data
        state.token = data.access_token;
        state.user = { id: data.user_id, email: email };
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user', JSON.stringify(state.user));
        
        showAuthMessage('Account created successfully!', 'success');
        setTimeout(() => {
            showChatScreen();
            createProfile(displayName);
        }, 500);
        
    } catch (error) {
        showAuthMessage(error.message, 'error');
    }
}

function logout() {
    state = {
        user: null,
        token: null,
        conversationId: null,
        messages: [],
        isTyping: false
    };
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    showAuthScreen();
}

// ===== Profile Functions =====
async function loadProfile() {
    try {
        const response = await fetch(`${API_BASE_URL}/user/profile`, {
            headers: { 'Authorization': `Bearer ${state.token}` }
        });
        
        if (response.ok) {
            const profile = await response.json();
            updateUIWithProfile(profile);
        }
    } catch (error) {
        console.error('Failed to load profile:', error);
    }
}

async function createProfile(displayName) {
    try {
        const response = await fetch(`${API_BASE_URL}/user/profile`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${state.token}`
            },
            body: JSON.stringify({
                name: displayName,
                companion_name: 'Priya'
            })
        });
        
        if (response.ok) {
            const profile = await response.json();
            updateUIWithProfile(profile);
        }
    } catch (error) {
        console.error('Failed to create profile:', error);
    }
}

async function updateProfile(displayName, nickname) {
    try {
        const response = await fetch(`${API_BASE_URL}/user/profile`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${state.token}`
            },
            body: JSON.stringify({
                name: displayName,
                companion_name: nickname
            })
        });
        
        if (response.ok) {
            const profile = await response.json();
            updateUIWithProfile(profile);
            closeProfileModal();
        }
    } catch (error) {
        console.error('Failed to update profile:', error);
    }
}

function updateUIWithProfile(profile) {
    const displayName = profile.name || state.user?.email?.split('@')[0] || 'User';
    const initial = displayName.charAt(0).toUpperCase();
    
    elements.userDisplayName.textContent = displayName;
    
    // Update sidebar avatar with initial
    const sidebarAvatar = document.getElementById('sidebarUserInitial');
    if (sidebarAvatar) sidebarAvatar.innerHTML = initial;
    
    // Update profile form
    elements.profileDisplayName.value = displayName;
    elements.profileNickname.value = profile.companion_name || 'Priya';
    
    // Update companion name in header and welcome
    const companionName = profile.companion_name || 'Priya';
    document.getElementById('companionDisplayName').textContent = companionName;
    const welcomeName = document.getElementById('welcomeCompanionName');
    if (welcomeName) welcomeName.textContent = companionName;
}

// ===== Chat Functions =====
async function sendMessage(content) {
    if (!content.trim() || state.isTyping) return;
    
    // Add user message
    addMessage(content, 'user');
    elements.chatInput.value = '';
    elements.sendBtn.disabled = true;
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat/send`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${state.token}`
            },
            body: JSON.stringify({
                message: content,
                conversation_id: state.conversationId
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to send message');
        }
        
        // Save conversation ID
        state.conversationId = data.conversation_id;
        
        // Hide typing and add response WITH emotion
        hideTypingIndicator();
        addMessage(data.response, 'companion', data.emotion);
        
    } catch (error) {
        hideTypingIndicator();
        addMessage('Oops! Something went wrong. Please try again.', 'companion', 'caring');
        console.error('Chat error:', error);
    }
    
    elements.sendBtn.disabled = false;
}

function addMessage(content, sender, emotion = 'loving') {
    const message = {
        content,
        sender,
        emotion,
        timestamp: new Date()
    };
    state.messages.push(message);
    
    // Remove welcome message if present
    const welcomeMsg = elements.messagesContainer.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }
    
    // Create message element
    const messageEl = document.createElement('div');
    messageEl.className = `message ${sender}`;
    
    const avatarHtml = sender === 'companion' 
        ? `<div class="message-avatar"><img src="https://api.dicebear.com/7.x/lorelei/svg?seed=priya&backgroundColor=fce4ec" alt="Priya"></div>`
        : '';
    
    // Add voice button for companion messages - pass emotion for consistent tone
    const voiceBtn = sender === 'companion' 
        ? `<button class="voice-play-btn" onclick="playVoice(this, '${escapeForAttr(content)}', '${emotion}')" title="Play voice">
               <i class="fas fa-volume-up"></i>
           </button>`
        : '';
    
    messageEl.innerHTML = `
        ${avatarHtml}
        <div class="message-content">
            <div class="message-bubble">${escapeHtml(content)}${voiceBtn}</div>
            <span class="message-time">${formatTime(message.timestamp)}</span>
        </div>
    `;
    
    elements.messagesContainer.appendChild(messageEl);
    scrollToBottom();
    
    // Auto-play voice for new companion messages if enabled
    if (sender === 'companion' && state.autoPlayVoice) {
        const btn = messageEl.querySelector('.voice-play-btn');
        if (btn) playVoice(btn, content, emotion);
    }
}

function showTypingIndicator() {
    state.isTyping = true;
    elements.typingStatus.textContent = 'typing...';
    elements.typingStatus.classList.add('typing');
    
    // Add typing indicator bubble
    const typingEl = document.createElement('div');
    typingEl.className = 'message companion';
    typingEl.id = 'typingIndicator';
    typingEl.innerHTML = `
        <div class="message-avatar">
            <img src="https://api.dicebear.com/7.x/lorelei/svg?seed=priya&backgroundColor=fce4ec" alt="Priya">
        </div>
        <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;
    elements.messagesContainer.appendChild(typingEl);
    scrollToBottom();
}

function hideTypingIndicator() {
    state.isTyping = false;
    elements.typingStatus.textContent = 'Online';
    elements.typingStatus.classList.remove('typing');
    
    const typingEl = document.getElementById('typingIndicator');
    if (typingEl) {
        typingEl.remove();
    }
}

function scrollToBottom() {
    elements.messagesContainer.scrollTop = elements.messagesContainer.scrollHeight;
}

// ===== UI Functions =====
function showAuthScreen() {
    elements.authScreen.classList.remove('hidden');
    elements.chatScreen.classList.add('hidden');
    clearAuthForms();
}

function showChatScreen() {
    elements.authScreen.classList.add('hidden');
    elements.chatScreen.classList.remove('hidden');
}

function switchTab(tab) {
    if (tab === 'login') {
        elements.loginTab.classList.add('active');
        elements.registerTab.classList.remove('active');
        elements.loginForm.classList.remove('hidden');
        elements.registerForm.classList.add('hidden');
    } else {
        elements.loginTab.classList.remove('active');
        elements.registerTab.classList.add('active');
        elements.loginForm.classList.add('hidden');
        elements.registerForm.classList.remove('hidden');
    }
    elements.authMessage.classList.add('hidden');
}

function showAuthMessage(message, type) {
    elements.authMessage.textContent = message;
    elements.authMessage.className = `auth-message ${type}`;
    elements.authMessage.classList.remove('hidden');
}

function clearAuthForms() {
    document.querySelectorAll('.auth-form input').forEach(input => input.value = '');
    elements.authMessage.classList.add('hidden');
}

function openProfileModal() {
    elements.profileModal.classList.remove('hidden');
}

function closeProfileModal() {
    elements.profileModal.classList.add('hidden');
}

function toggleEmojiPicker() {
    elements.emojiPicker.classList.toggle('hidden');
}

function insertEmoji(emoji) {
    elements.chatInput.value += emoji;
    elements.chatInput.focus();
    elements.emojiPicker.classList.add('hidden');
}

function toggleSidebar() {
    elements.sidebar.classList.toggle('open');
}

// ===== Event Listeners =====
function setupEventListeners() {
    // Auth tabs
    elements.loginTab.addEventListener('click', () => switchTab('login'));
    elements.registerTab.addEventListener('click', () => switchTab('register'));
    
    // Login form
    elements.loginForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const email = document.getElementById('loginEmail').value;
        const password = document.getElementById('loginPassword').value;
        login(email, password);
    });
    
    // Register form
    elements.registerForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const name = document.getElementById('registerName').value;
        const email = document.getElementById('registerEmail').value;
        const password = document.getElementById('registerPassword').value;
        register(name, email, password);
    });
    
    // Chat input
    elements.chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(elements.chatInput.value);
        }
    });
    
    elements.sendBtn.addEventListener('click', () => {
        sendMessage(elements.chatInput.value);
    });
    
    // Menu buttons
    document.getElementById('profileBtn').addEventListener('click', () => {
        openProfileModal();
        toggleSidebar();
    });
    
    document.getElementById('newChatBtn').addEventListener('click', () => {
        state.conversationId = null;
        state.messages = [];
        elements.messagesContainer.innerHTML = `
            <div class="welcome-message">
                <div class="companion-avatar-large">
                    <img src="https://api.dicebear.com/7.x/lorelei/svg?seed=priya&backgroundColor=fce4ec" alt="Priya">
                </div>
                <h3>Hey there! 💕</h3>
                <p>I'm so happy to see you! How's your day going?</p>
            </div>
        `;
        toggleSidebar();
    });
    
    document.getElementById('logoutBtn').addEventListener('click', logout);
    
    // Mobile menu
    document.getElementById('menuBtn').addEventListener('click', toggleSidebar);
    document.getElementById('closeSidebar').addEventListener('click', toggleSidebar);
    
    // Profile modal
    document.getElementById('closeProfileModal').addEventListener('click', closeProfileModal);
    
    document.getElementById('profileForm').addEventListener('submit', (e) => {
        e.preventDefault();
        const displayName = elements.profileDisplayName.value;
        const nickname = elements.profileNickname.value;
        updateProfile(displayName, nickname);
    });
    
    // Emoji picker
    document.getElementById('emojiBtn').addEventListener('click', toggleEmojiPicker);
    
    document.querySelectorAll('.emoji-grid span').forEach(emoji => {
        emoji.addEventListener('click', () => insertEmoji(emoji.textContent));
    });
    
    // Close emoji picker when clicking outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.emoji-picker') && !e.target.closest('#emojiBtn')) {
            elements.emojiPicker.classList.add('hidden');
        }
    });
}

// ===== Utility Functions =====
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatTime(date) {
    return date.toLocaleTimeString('en-US', {
        hour: 'numeric',
        minute: '2-digit',
        hour12: true
    });
}

function escapeForAttr(text) {
    return text.replace(/'/g, "\\'").replace(/"/g, '\\"').replace(/\n/g, ' ');
}

// ===== Voice Functions =====
let currentAudio = null;
let audioCache = new Map(); // Cache audio for better playback

async function playVoice(btn, text, emotion = 'loving') {
    // Stop any currently playing audio
    if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0;
        currentAudio = null;
        document.querySelectorAll('.voice-play-btn').forEach(b => {
            b.innerHTML = '<i class="fas fa-volume-up"></i>';
            b.classList.remove('playing');
        });
    }
    
    // If this button was already playing, just stop
    if (btn.classList.contains('playing')) {
        btn.classList.remove('playing');
        return;
    }
    
    try {
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
        btn.classList.add('loading');
        
        // Create cache key
        const cacheKey = `${text}_${emotion}`;
        let audioUrl;
        
        // Check cache first
        if (audioCache.has(cacheKey)) {
            audioUrl = audioCache.get(cacheKey);
        } else {
            // Use OpenAI TTS with Hindi Phonetic Correction Layer!
            const response = await fetch(`${API_BASE_URL}/voice/synthesize?text=${encodeURIComponent(text)}&emotion=${emotion}&voice=nova&tts_engine=openai`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${state.token}`
                }
            });
            
            if (!response.ok) {
                throw new Error('Failed to generate voice');
            }
            
            const audioBlob = await response.blob();
            audioUrl = URL.createObjectURL(audioBlob);
            
            // Cache the audio URL
            audioCache.set(cacheKey, audioUrl);
            
            // Limit cache size to 20 items
            if (audioCache.size > 20) {
                const firstKey = audioCache.keys().next().value;
                URL.revokeObjectURL(audioCache.get(firstKey));
                audioCache.delete(firstKey);
            }
        }
        
        currentAudio = new Audio(audioUrl);
        
        // IMPORTANT: Wait for audio to be fully loaded before playing
        await new Promise((resolve, reject) => {
            currentAudio.oncanplaythrough = resolve;
            currentAudio.onerror = reject;
            currentAudio.load(); // Force load
        });
        
        btn.innerHTML = '<i class="fas fa-pause"></i>';
        btn.classList.remove('loading');
        btn.classList.add('playing');
        
        // Now play the fully loaded audio
        await currentAudio.play();
        
        currentAudio.onended = () => {
            btn.innerHTML = '<i class="fas fa-volume-up"></i>';
            btn.classList.remove('playing');
            currentAudio = null;
        };
        
    } catch (error) {
        console.error('Voice playback error:', error);
        btn.innerHTML = '<i class="fas fa-volume-up"></i>';
        btn.classList.remove('loading', 'playing');
    }
}

// Voice Input (Speech Recognition)
let recognition = null;
let isRecording = false;

function initVoiceInput() {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = true;
        recognition.lang = 'en-US'; // Also supports 'hi-IN' for Hindi
        
        recognition.onresult = (event) => {
            const transcript = Array.from(event.results)
                .map(result => result[0].transcript)
                .join('');
            
            elements.chatInput.value = transcript;
        };
        
        recognition.onend = () => {
            isRecording = false;
            const micBtn = document.getElementById('micBtn');
            if (micBtn) {
                micBtn.innerHTML = '<i class="fas fa-microphone"></i>';
                micBtn.classList.remove('recording');
            }
        };
        
        recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            isRecording = false;
        };
    }
}

function toggleVoiceInput() {
    if (!recognition) {
        alert('Speech recognition not supported in this browser');
        return;
    }
    
    const micBtn = document.getElementById('micBtn');
    
    if (isRecording) {
        recognition.stop();
        isRecording = false;
        micBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        micBtn.classList.remove('recording');
    } else {
        recognition.start();
        isRecording = true;
        micBtn.innerHTML = '<i class="fas fa-stop"></i>';
        micBtn.classList.add('recording');
    }
}

// Toggle auto-play voice
function toggleAutoVoice() {
    state.autoPlayVoice = !state.autoPlayVoice;
    const autoVoiceBtn = document.getElementById('autoVoiceBtn');
    if (autoVoiceBtn) {
        autoVoiceBtn.classList.toggle('active', state.autoPlayVoice);
    }
}

// Initialize voice on load
document.addEventListener('DOMContentLoaded', () => {
    initVoiceInput();
});

