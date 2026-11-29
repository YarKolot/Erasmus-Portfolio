document.addEventListener('DOMContentLoaded', () => {
  const root = document.getElementById('play-quiz-root');
  if (!root) {
    return;
  }

  const timeBar = document.getElementById('time-bar');
  const questionTitle = document.getElementById('question-title');
  const answersContainer = document.getElementById('answers-container');
  const quizInfo = document.getElementById('quiz-info');
  const quizContainer = document.getElementById('quiz-container');
  const leaderboardPanel = document.getElementById('leaderboard-panel');
  const summaryPanel = document.getElementById('summary-panel');
  const leaderboardTemplate = document.getElementById('leaderboard-template');
  const summaryTemplate = document.getElementById('summary-template');
  const leaderboardRowTemplate = document.getElementById('leaderboard-row-template');
  const summaryRowTemplate = document.getElementById('summary-row-template');
  const questionTransitionOverlay = document.getElementById('question-transition-overlay');
  const timerPulse = document.getElementById('timer-pulse');
  const phaseOverlay = document.getElementById('phase-overlay');

  const quizId = root.dataset.quizId;
  const username = root.dataset.username || 'Player';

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

  let hasAnsweredCurrent = false;
  let countdownTimer = null;
  let currentQuestionIndex = null;
  let gameFinished = false;

  const wsProtocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
  let socket = null;
  let reconnectTimer = null;
  let manuallyClosed = false;

  const setInfo = (text, type = 'default') => {
    if (quizInfo) {
      quizInfo.textContent = text || '';
      quizInfo.classList.remove('info-accepted');
      if (type === 'accepted') {
        quizInfo.classList.add('info-accepted');
      }
    }
  };

  const clearCountdown = () => {
    if (countdownTimer) {
      clearInterval(countdownTimer);
      countdownTimer = null;
    }
  };

  const showElement = (element) => {
    if (!element) return;
    element.classList.remove('hidden');
  };

  const hideElement = (element) => {
    if (!element) return;
    element.classList.add('hidden');
  };

  const triggerQuestionTransition = () => {
    if (questionTransitionOverlay) {
      questionTransitionOverlay.classList.remove('active');
      void questionTransitionOverlay.offsetWidth;
      questionTransitionOverlay.classList.add('active');
      setTimeout(() => questionTransitionOverlay.classList.remove('active'), 520);
    }
  };

  const triggerPhaseTransition = () => {
    if (phaseOverlay) {
      phaseOverlay.classList.remove('active');
      void phaseOverlay.offsetWidth;
      phaseOverlay.classList.add('active');
      setTimeout(() => phaseOverlay.classList.remove('active'), 680);
    }
  };

  const startCountdown = (durationSeconds, startedAtIso) => {
    clearCountdown();
    if (!timeBar) {
      return;
    }

    const startedAt = new Date(startedAtIso).getTime();
    const endAt = startedAt + Number(durationSeconds) * 1000;

    const tick = () => {
      const now = Date.now();
      const remainingMs = Math.max(0, endAt - now);
      const ratio = Number(durationSeconds) > 0 ? remainingMs / (Number(durationSeconds) * 1000) : 0;
      timeBar.style.width = `${Math.max(0, Math.min(1, ratio)) * 100}%`;

      if (timerPulse) {
        if (ratio <= 0.2 && ratio > 0) {
          timerPulse.classList.add('active');
        } else {
          timerPulse.classList.remove('active');
        }
      }

      if (remainingMs <= 0) {
        clearCountdown();
        if (timerPulse) {
          timerPulse.classList.remove('active');
        }
        setInfo('Time is up. Waiting for next question...');
      }
    };

    tick();
    countdownTimer = setInterval(tick, 150);
  };

  const renderWaitingState = () => {
    clearCountdown();
    currentQuestionIndex = null;
    if (timeBar) {
      timeBar.style.width = '100%';
    }
    if (timerPulse) {
      timerPulse.classList.remove('active');
    }
    if (questionTitle) {
      questionTitle.textContent = 'Waiting for host to start the game...';
    }
    if (answersContainer) {
      answersContainer.innerHTML = '';
    }
    showElement(quizContainer);
    hideElement(leaderboardPanel);
    hideElement(summaryPanel);
    setInfo('');
  };

  const renderQuestion = (question) => {
    if (!question) return;

    triggerQuestionTransition();
    hasAnsweredCurrent = false;
    currentQuestionIndex = Number(question.index);
    gameFinished = false;

    showElement(quizContainer);
    hideElement(leaderboardPanel);
    hideElement(summaryPanel);

    if (questionTitle) {
      questionTitle.textContent = `Question ${Number(question.index) + 1}/${question.total}: ${question.text}`;
    }

    if (answersContainer) {
      answersContainer.innerHTML = '';
      const answers = question.answers || {};
      Object.keys(answers).forEach((key) => {
        const button = document.createElement('button');
        button.className = 'answer-btn';
        button.dataset.answer = key;
        button.textContent = `${key}: ${answers[key]}`;

        button.addEventListener('click', () => {
          if (hasAnsweredCurrent || gameFinished || currentQuestionIndex === null) {
            return;
          }
          hasAnsweredCurrent = true;

          const allButtons = answersContainer.querySelectorAll('.answer-btn');
          allButtons.forEach((btn) => {
            btn.classList.remove('selected-answer');
          });
          button.classList.add('selected-answer');

          const selectedButton = button;
          allButtons.forEach((btn) => {
            btn.disabled = true;
          });

          if (selectedButton) {
            selectedButton.classList.add('selected-answer');
          }

          if (socket && socket.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify({
              action: 'submit_answer',
              answer: key,
              question_index: currentQuestionIndex,
            }));
          }
        });

        answersContainer.appendChild(button);
      });
    }

    setInfo('Choose one answer.');
    startCountdown(question.duration, question.started_at);
  };

  const renderLeaderboard = (leaderboard = []) => {
    triggerPhaseTransition();
    clearCountdown();
    gameFinished = true;
    if (timeBar) {
      timeBar.style.width = '0%';
    }

    hideElement(quizContainer);
    showElement(leaderboardPanel);

    const sorted = [...leaderboard].sort((a, b) => Number(b.score) - Number(a.score));
    leaderboardPanel.innerHTML = '';
    const view = leaderboardTemplate.content.firstElementChild.cloneNode(true);
    const tbody = view.querySelector('tbody');

    sorted.forEach((entry, index) => {
      const row = leaderboardRowTemplate.content.firstElementChild.cloneNode(true);
      row.querySelector('.place-cell').textContent = String(index + 1);
      row.querySelector('.name-cell').textContent = entry.username;
      row.querySelector('.score-cell').textContent = String(entry.score);

      if (index === 0) row.classList.add('place-gold');
      if (index === 1) row.classList.add('place-silver');
      if (index === 2) row.classList.add('place-bronze');

      row.style.animationDelay = `${Math.min(index * 0.08, 0.7)}s`;
      row.classList.add('row-enter');
      tbody.appendChild(row);
    });

    leaderboardPanel.appendChild(view);
    setInfo('Quiz finished. Final ranking shown to all players.');
  };

  const renderSummary = (summary = []) => {
    showElement(summaryPanel);
    summaryPanel.innerHTML = '';

    const view = summaryTemplate.content.firstElementChild.cloneNode(true);
    const tbody = view.querySelector('tbody');

    summary.forEach((entry, index) => {
      const row = summaryRowTemplate.content.firstElementChild.cloneNode(true);
      row.querySelector('.question-cell').textContent = entry.question_text || '—';

      const userAnswerCell = row.querySelector('.user-answer-cell');
      if (entry.user_key) {
        userAnswerCell.textContent = `${entry.user_key}: ${entry.user_text || ''}`;
      } else {
        userAnswerCell.textContent = '—';
      }

      const correctAnswerCell = row.querySelector('.correct-answer-cell');
      if (entry.correct_key) {
        correctAnswerCell.textContent = `${entry.correct_key}: ${entry.correct_text || ''}`;
      } else {
        correctAnswerCell.textContent = '—';
      }

      const resultCell = row.querySelector('.result-cell');
      resultCell.textContent = entry.is_correct ? 'Correct' : 'Incorrect';

      row.classList.add(entry.is_correct ? 'summary-correct' : 'summary-wrong');
      row.classList.add('row-enter');
      row.style.animationDelay = `${Math.min(index * 0.05, 0.6)}s`;

      tbody.appendChild(row);
    });

    summaryPanel.appendChild(view);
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
        is_host: root.dataset.isHost === '1',
      }));
    });

    socket.addEventListener('message', (event) => {
      const data = JSON.parse(event.data);

      if (data.type === 'state_sync') {
        if (data.leaderboard) {
          renderLeaderboard(data.leaderboard);
          if (Array.isArray(data.summary)) {
            renderSummary(data.summary);
          } else if (socket && socket.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify({ action: 'get_summary' }));
          }
          return;
        }
        if (data.active_question) {
          renderQuestion(data.active_question);
          return;
        }
        renderWaitingState();
        return;
      }

      if (data.type === 'quiz_started' || data.type === 'question') {
        renderQuestion(data.question);
        return;
      }

      if (data.type === 'answer_ack') {
        if (!data.accepted) {
          const reason = data.reason || 'not_accepted';
          if (reason === 'question_locked') {
            setInfo('Time is over for this question.');
          } else if (reason === 'stale_question') {
            setInfo('Question already changed.');
          } else if (reason === 'already_answered') {
            setInfo('You already answered this question.');
          } else {
            setInfo('Answer was not accepted.');
          }
        } else {
          setInfo('Answer accepted', 'accepted');
        }
        return;
      }

      if (data.type === 'quiz_finished') {
        renderLeaderboard(data.leaderboard || []);
        if (Array.isArray(data.summary)) {
          renderSummary(data.summary);
        } else if (socket && socket.readyState === WebSocket.OPEN) {
          socket.send(JSON.stringify({ action: 'get_summary' }));
        }
        return;
      }

      if (data.type === 'summary') {
        renderSummary(data.summary || []);
        return;
      }
    });

    socket.addEventListener('close', () => {
      clearCountdown();
      if (manuallyClosed) {
        return;
      }

      setInfo('Connection lost. Reconnecting...');
      if (!reconnectTimer) {
        reconnectTimer = setTimeout(() => {
          reconnectTimer = null;
          connectSocket();
        }, 1500);
      }
    });
  };

  connectSocket();

  renderWaitingState();

  window.addEventListener('beforeunload', () => {
    manuallyClosed = true;
    if (socket && socket.readyState === WebSocket.OPEN) {
      socket.close();
    }
  });
});
