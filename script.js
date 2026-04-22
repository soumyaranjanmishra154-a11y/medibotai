class MedibotAI {
    constructor() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.imageUpload = document.getElementById('imageUpload');
        this.previewContainer = document.getElementById('previewContainer');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.voiceBtn = document.getElementById('voiceBtn');
        this.chatContainer = document.querySelector('.chat-container');
        
        this.init();
    }

    init() {
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        this.imageUpload.addEventListener('change', (e) => this.handleImageUpload(e));
        this.voiceBtn.addEventListener('click', () => this.toggleVoice());
        
        // Auto-resize textarea
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 120) + 'px';
        });
    }

    // 🔥 FIXED SCROLL FUNCTION - Works Perfectly!
    scrollToBottom() {
        // Method 1: Smooth scroll to bottom
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        
        // Method 2: Ensure chat container also scrolls
        setTimeout(() => {
            if (this.chatContainer) {
                this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
            }
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        }, 100);
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message && this.previewContainer.children.length === 0) return;

        // Disable send button
        this.sendBtn.disabled = true;
        this.sendBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';

        // Add user message + SCROLL
        if (message) {
            this.addMessage(message, 'user');
        }

        // Clear input
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';
        this.previewContainer.innerHTML = '';

        // Show typing indicator + SCROLL
        this.showTypingIndicator();

        try {
            const formData = new FormData();
            formData.append('message', message || 'Analyzing uploaded files...');
            
            const files = this.imageUpload.files;
            for (let i = 0; i < files.length; i++) {
                formData.append('files', files[i]);
            }

            const response = await fetch('http://localhost:5000/chat', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            this.hideTypingIndicator();
            
            // Add bot response + SCROLL
            this.addMessage(data.response, 'bot');
            
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage("Sorry, server issue! Please refresh. 😅", 'bot');
        }

        this.sendBtn.disabled = false;
        this.sendBtn.innerHTML = '<i class="fas fa-paper-plane"></i>';
    }

    addMessage(content, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const avatar = sender === 'bot' 
            ? '<div class="bot-avatar"><i class="fas fa-user-md"></i></div>'
            : '<div class="user-avatar"><i class="fas fa-user"></i></div>';
            
        messageDiv.innerHTML = `
            ${avatar}
            <div class="message-content">
                <p>${this.formatMessage(content)}</p>
            </div>
        `;
        
        this.chatMessages.appendChild(messageDiv);
        
        // 🔥 AUTO SCROLL AFTER ADDING MESSAGE
        this.scrollToBottom();
    }

    formatMessage(content) {
        return content
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/`(.*?)`/g, '<code>$1</code>')
            .replace(/\n/g, '<br>')
            .replace(/🩺|💊|🏡|📅|🚨|📱|😊|👋|😅/g, match => `<span style="font-size:1.2em;">${match}</span>`);
    }

    handleImageUpload(event) {
        this.previewContainer.innerHTML = '';
        const files = event.target.files;
        
        for (let file of files) {
            if (file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    const img = document.createElement('img');
                    img.src = e.target.result;
                    img.className = 'preview-image';
                    this.previewContainer.appendChild(img);
                };
                reader.readAsDataURL(file);
            } else {
                const fileInfo = document.createElement('div');
                fileInfo.className = 'preview-image';
                fileInfo.style.background = 'linear-gradient(135deg, #667eea, #764ba2)';
                fileInfo.style.color = 'white';
                fileInfo.style.display = 'flex';
                fileInfo.style.alignItems = 'center';
                fileInfo.style.justifyContent = 'center';
                fileInfo.style.fontSize = '12px';
                fileInfo.style.fontWeight = 'bold';
                fileInfo.textContent = file.name.split('.')[0];
                this.previewContainer.appendChild(fileInfo);
            }
        }
    }

    showTypingIndicator() {
        this.typingIndicator.style.display = 'flex';
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        this.typingIndicator.style.display = 'none';
    }

    toggleVoice() {
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            this.addMessage("🎤 Voice not supported here. Type instead! 😊", 'bot');
            return;
        }

        const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        recognition.lang = 'en-US';
        recognition.interimResults = false;

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            this.messageInput.value = transcript;
            this.messageInput.focus();
        };

        recognition.onerror = () => {
            this.addMessage("🎤 Voice failed. Please type! 😅", 'bot');
        };

        recognition.start();
        this.voiceBtn.innerHTML = '<i class="fas fa-stop"></i>';
        
        recognition.onend = () => {
            this.voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        };
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    new MedibotAI();
    
    // Extra scroll fix for dynamic content
    window.addEventListener('resize', () => {
        setTimeout(() => {
            document.querySelector('.MedibotAI')?.scrollToBottom();
        }, 300);
    });
});