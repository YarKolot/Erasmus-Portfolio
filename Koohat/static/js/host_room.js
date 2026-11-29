document.addEventListener('DOMContentLoaded', () => {
    const root = document.getElementById('host-room-root');
    if (!root) {
        return;
    }

    const quizId = root.dataset.quizId;
    const username = root.dataset.username || 'Host';
    const startBtn = document.getElementById('start-game-btn');
    const playersList = document.getElementById('players-list');
    const playersCount = document.getElementById('players-count');
    const lobbyCode = document.getElementById('lobby-code');

    const storageKey = `koohat-client-id:${quizId}`;
    let clientId = '';
    try {
        clientId = sessionStorage.getItem(storageKey) || '';
    } catch (_) {
        clientId = '';
    }

    if (!clientId) {
        clientId = (globalThis.crypto && crypto.randomUUID)
            ? crypto.randomUUID()
            : `${Date.now()}-${Math.random().toString(16).slice(2)}`;
        try {
            sessionStorage.setItem(storageKey, clientId);
        } catch (_) {
            // noop
        }
    }

    const wsProtocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    let socket = null;
    let reconnectTimer = null;
    let manuallyClosed = false;

    const renderParticipants = (participants) => {
        playersList.innerHTML = '';

        if (!participants || participants.length === 0) {
            const emptyItem = document.createElement('div');
            emptyItem.className = 'player-item';
            emptyItem.innerHTML = `
                <div class="player-info">
                    <div class="player-name">Waiting for players...</div>
                    <div class="player-status status-not-ready">Not Ready</div>
                </div>
            `;
            playersList.appendChild(emptyItem);
            return;
        }

        participants.forEach((participant) => {
            const item = document.createElement('div');
            item.className = 'player-item';

            const statusText = participant.is_host ? 'Host' : 'Ready';
            const statusClass = participant.is_host ? 'status-ready' : 'status-ready';

            item.innerHTML = `
                <div class="player-info">
                    <div class="player-name">${participant.username}</div>
                    <div class="player-status ${statusClass}">${statusText}</div>
                </div>
            `;
            playersList.appendChild(item);
        });
    };

    const connectSocket = () => {
        socket = new WebSocket(`${wsProtocol}://${window.location.host}/ws/quiz/${quizId}/`);

        socket.addEventListener('open', () => {
            if (reconnectTimer) {
                clearTimeout(reconnectTimer);
                reconnectTimer = null;
            }

            socket.send(JSON.stringify({
                action: 'join',
                username,
                client_id: clientId,
                is_host: true,
            }));
        });

        socket.addEventListener('message', (event) => {
            const data = JSON.parse(event.data);

            if (data.type === 'state_sync' || data.type === 'lobby_update') {
                if (data.room && lobbyCode) {
                    lobbyCode.textContent = data.room.code;
                }
                if (playersCount) {
                    playersCount.textContent = String((data.participants || []).length);
                }
                renderParticipants(data.participants || []);
                return;
            }

            if (data.type === 'quiz_started') {
                const target = `/play/${quizId}/?host=1&username=${encodeURIComponent(username)}`;
                window.location.href = target;
            }
        });

        socket.addEventListener('close', () => {
            if (manuallyClosed) {
                return;
            }

            if (!reconnectTimer) {
                reconnectTimer = setTimeout(() => {
                    reconnectTimer = null;
                    connectSocket();
                }, 1500);
            }
        });
    };

    connectSocket();

    if (startBtn) {
        startBtn.addEventListener('click', () => {
            if (!socket || socket.readyState !== WebSocket.OPEN) {
                return;
            }
            socket.send(JSON.stringify({ action: 'start_quiz' }));
        });
    }

    window.addEventListener('beforeunload', () => {
        manuallyClosed = true;
        if (socket && socket.readyState === WebSocket.OPEN) {
            socket.close();
        }
    });
});