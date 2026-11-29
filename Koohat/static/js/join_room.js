document.addEventListener('DOMContentLoaded', () => {
    const joinBtn = document.getElementById('joinBtn');
    const codeInput = document.getElementById('joinCode');
    const errorBox = document.getElementById('joinError');
    const defaultUsernameInput = document.getElementById('defaultUsername');
    const usernameModal = document.getElementById('usernameModal');
    const usernameInput = document.getElementById('usernameInput');
    const usernameError = document.getElementById('usernameError');
    const usernameConfirmBtn = document.getElementById('usernameConfirmBtn');
    const usernameCancelBtn = document.getElementById('usernameCancelBtn');

    const usernameStorageKey = 'koohat-username';
    const savedUsername = localStorage.getItem(usernameStorageKey) || '';
    const defaultUsername = defaultUsernameInput ? defaultUsernameInput.value : '';

    let usernameResolve = null;

    const showError = (message) => {
        if (!errorBox) return;
        errorBox.textContent = message;
        errorBox.classList.remove('hidden');
    };

    const hideError = () => {
        if (!errorBox) return;
        errorBox.textContent = '';
        errorBox.classList.add('hidden');
    };

    const showUsernameError = (message) => {
        if (!usernameError) return;
        usernameError.textContent = message;
        usernameError.classList.remove('hidden');
    };

    const hideUsernameError = () => {
        if (!usernameError) return;
        usernameError.textContent = '';
        usernameError.classList.add('hidden');
    };

    const closeUsernameModal = () => {
        if (!usernameModal) return;
        usernameModal.classList.add('hidden');
        usernameModal.setAttribute('aria-hidden', 'true');
        hideUsernameError();
    };

    const openUsernameModal = (suggestedUsername) => {
        if (!usernameModal || !usernameInput) {
            return Promise.resolve(null);
        }

        usernameInput.value = suggestedUsername || '';
        usernameModal.classList.remove('hidden');
        usernameModal.setAttribute('aria-hidden', 'false');
        hideUsernameError();

        setTimeout(() => usernameInput.focus(), 20);

        return new Promise((resolve) => {
            usernameResolve = resolve;
        });
    };

    const resolveUsernameModal = (value) => {
        if (!usernameResolve) return;
        const resolver = usernameResolve;
        usernameResolve = null;
        closeUsernameModal();
        resolver(value);
    };

    usernameConfirmBtn?.addEventListener('click', () => {
        const value = (usernameInput?.value || '').trim();
        if (!value) {
            showUsernameError('Username is required.');
            return;
        }
        resolveUsernameModal(value);
    });

    usernameCancelBtn?.addEventListener('click', () => {
        resolveUsernameModal(null);
    });

    usernameModal?.addEventListener('click', (event) => {
        if (event.target === usernameModal) {
            resolveUsernameModal(null);
        }
    });

    usernameInput?.addEventListener('keydown', (event) => {
        if (event.key === 'Enter') {
            event.preventDefault();
            usernameConfirmBtn?.click();
        }
        if (event.key === 'Escape') {
            event.preventDefault();
            resolveUsernameModal(null);
        }
    });
    
    joinBtn.addEventListener('click', async function(e) {
        const button = e.currentTarget;
        const circle = document.createElement('span');
        const diameter = Math.max(button.clientWidth, button.clientHeight);
        const radius = diameter / 2;
        
        circle.style.width = circle.style.height = `${diameter}px`;
        circle.style.left = `${e.clientX - button.offsetLeft - radius}px`;
        circle.style.top = `${e.clientY - button.offsetTop - radius}px`;
        circle.classList.add('ripple');
        
        const ripple = button.getElementsByClassName('ripple')[0];
        if (ripple) {
            ripple.remove();
        }
        
        button.appendChild(circle);
        setTimeout(() => circle.remove(), 620);

        hideError();
        const code = (codeInput?.value || '').trim().toUpperCase();
        if (!code) {
            showError('Enter room code.');
            return;
        }

        const suggestedUsername = defaultUsername || savedUsername || 'Player';
        const username = await openUsernameModal(suggestedUsername);
        if (!username) {
            showError('Username is required.');
            return;
        }

        const normalizedUsername = username.trim();
        localStorage.setItem(usernameStorageKey, normalizedUsername);

        try {
            const res = await fetch(`/join/resolve/?code=${encodeURIComponent(code)}`);
            const payload = await res.json();
            if (!res.ok || !payload.ok) {
                showError(payload.message || 'Room not found.');
                return;
            }

            window.location.href = `/play/${payload.quiz_id}/?room_code=${encodeURIComponent(payload.room_code)}&username=${encodeURIComponent(normalizedUsername)}`;
        } catch (error) {
            showError('Cannot join room right now. Try again.');
        }
    });
});