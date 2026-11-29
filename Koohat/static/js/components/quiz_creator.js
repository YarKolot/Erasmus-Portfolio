document.addEventListener('DOMContentLoaded', () => {
    const questionCountEl = document.getElementById('questionCount');
    const questionsContainer = document.getElementById('questionsContainer');
    const template = document.getElementById('questionTemplate');
    const saveBtn = document.getElementById('saveQuiz');
    const titleEl = document.getElementById('quizTitle');
    const decreaseBtn = document.getElementById('decreaseBtn');
    const increaseBtn = document.getElementById('increaseBtn');

    const initialCount = clampNumber(parseInt(questionCountEl.value) || 1, 1, 40);
    questionCountEl.value = initialCount;
    buildQuestions(initialCount);

    questionCountEl.addEventListener('input', (e) => {
        let v = e.target.value.replace(/[^0-9]/g, ''); // only digits
        e.target.value = v; // allow empty during typing
    });

    questionCountEl.addEventListener('change', (e) => {
        let v = e.target.value;
        if (v === '') v = '1';
        v = clampNumber(parseInt(v) || 1, 1, 40);
        e.target.value = v;
        buildQuestions(parseInt(v));
    });

    questionCountEl.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            questionCountEl.blur(); // trigger change event
        }
    });

    decreaseBtn.addEventListener('click', () => {
        let v = parseInt(questionCountEl.value) || 1;
        const newV = Math.max(1, v - 1);
        if (newV !== v) {
            questionCountEl.value = newV;
            questionCountEl.dispatchEvent(new Event('change'));
        }
    });

    increaseBtn.addEventListener('click', () => {
        let v = parseInt(questionCountEl.value) || 1;
        const newV = Math.min(40, v + 1);
        if (newV !== v) {
            questionCountEl.value = newV;
            questionCountEl.dispatchEvent(new Event('change'));
        }
    });

    saveBtn.addEventListener('click', () => {
        const quiz = {
            title: (titleEl.value || '').trim(),
            questions: []
        };

        // helper: show inline message using same CSS classes as server messages
        function showMessage(type, text, autoHide = true) {
            // type: 'error' | 'success' | 'info' | 'warning'
            let container = document.querySelector('.quiz-settings');
            if (!container) {
                // insert after the nav or at top of body
                const nav = document.querySelector('nav');
                container = document.createElement('div');
                container.className = 'messages';
                if (nav && nav.parentNode) nav.parentNode.insertBefore(container, nav.nextSibling);
                else document.body.insertBefore(container, document.body.firstChild);
            }

            const msg = document.createElement('div');
            msg.className = 'message ' + (type || 'info');
            msg.innerHTML = `<span class="message-icon">${type === 'error' ? '✕' : type === 'success' ? '✓' : type === 'warning' ? '⚠' : type === 'info' ? 'ℹ' : '•'}</span><span class="message-content">${text}</span>`;
            container.appendChild(msg);

            // scroll into view
            msg.scrollIntoView({ behavior: 'smooth', block: 'center' });

            if (autoHide) {
                setTimeout(() => {
                    try { msg.remove(); } catch (e) {}
                }, 6000);
            }
        }

        if (!quiz.title) {
            showMessage('error', 'Wprowadź tytuł quizu.');
            titleEl.focus();
            return;
        }

        const blocks = questionsContainer.querySelectorAll('.question-block');
        for (let i = 0; i < blocks.length; i++) {
            const block = blocks[i];
            const textEl = block.querySelector('.question-text');
            const typeEl = block.querySelector('.question-type');
            const correctEl = block.querySelector('.correct-answer');

            const qtext = (textEl.value || '').trim();
            if (!qtext) {
                showMessage('error', `Wprowadź tekst pytania ${i + 1}.`);
                textEl.focus();
                return;
            }

            const optionCount = parseInt(typeEl.value);
            const opts = ['A', 'B', 'C', 'D'].slice(0, optionCount);
            const answers = {};

            for (const letter of opts) {
                const aEl = block.querySelector(`.answer-${letter}`);
                const aText = (aEl && aEl.value || '').trim();
                if (!aText) {
                    showMessage('error', `Wprowadź odpowiedź ${letter} dla pytania ${i + 1}.`);
                    aEl.focus();
                    return;
                }
                answers[letter] = aText;
            }

            quiz.questions.push({
                id: i + 1,
                text: qtext,
                type: optionCount === 2 ? 'AB' : optionCount === 3 ? 'ABC' : 'ABCD',
                answers,
                correctAnswer: correctEl.value
            });
        }

 //submit the hidden form to create the quiz in the DB
        try {
            const formTitle = document.getElementById('formTitle');
            const formData = document.getElementById('formData');
            const form = document.getElementById('quizForm');
            if (!formTitle || !formData || !form) throw new Error('Form elements missing');
            formTitle.value = quiz.title;
            formData.value = JSON.stringify(quiz);
            form.submit();
        } catch (err) {
            console.error('Could not submit quiz form', err);
            showMessage('error', 'Wystąpił błąd przy zapisywaniu quizu. Spróbuj odświeżyć stronę.');
        }
    });

    function buildQuestions(count) {
        questionsContainer.innerHTML = '';
        for (let i = 0; i < count; i++) {
            const block = createQuestionBlock(i);
            questionsContainer.appendChild(block);
        }
    }

    function createQuestionBlock(index) {
        const frag = template.content.cloneNode(true);
        const block = frag.querySelector('.question-block');
        if (!block) return null;
        block.querySelector('.question-number').textContent = index + 1;

        const typeEl = block.querySelector('.question-type');
        const answersContainer = block.querySelector('.answers-container');
        const correctEl = block.querySelector('.correct-answer');
        const textEl = block.querySelector('.question-text');

        // assign proper name attributes so Django can read them on POST
        textEl.name = `questions-${index}-text`;
        typeEl.name = `questions-${index}-type`;
        correctEl.name = `questions-${index}-correct`;

        // determine initial option count (may be overridden by server-provided OLD_QUIZ)
        let initialOptionCount = parseInt(typeEl.value) || 2;
        if (window.OLD_QUIZ && window.OLD_QUIZ.questions && window.OLD_QUIZ.questions[index]) {
            const oldQ = window.OLD_QUIZ.questions[index];
            if (oldQ.type === 'AB') initialOptionCount = 2;
            else if (oldQ.type === 'ABC') initialOptionCount = 3;
            else initialOptionCount = 4;
            typeEl.value = initialOptionCount;
        }

        populateAnswers(initialOptionCount, answersContainer, correctEl, index);

        typeEl.addEventListener('change', (ev) => {
            const v = parseInt(ev.target.value) || 2;
            populateAnswers(v, answersContainer, correctEl, index);
        });

        // if server provided old data (on validation error), prefill values
        if (window.OLD_QUIZ && window.OLD_QUIZ.questions && window.OLD_QUIZ.questions[index]) {
            const oldQ = window.OLD_QUIZ.questions[index];
            textEl.value = oldQ.text || '';
            const opts = ['A', 'B', 'C', 'D'].slice(0, initialOptionCount);
            for (const L of opts) {
                const input = answersContainer.querySelector(`input[name="questions-${index}-answer-${L}"]`);
                if (input) input.value = (oldQ.answers && oldQ.answers[L]) ? oldQ.answers[L] : '';
            }
            if (oldQ.correctAnswer) correctEl.value = oldQ.correctAnswer;
        }

        // add delete button handler
        const deleteBtn = block.querySelector('.delete-question-btn');
        deleteBtn.addEventListener('click', () => {
            block.remove();
            updateQuestionNumbers();
            const remaining = questionsContainer.querySelectorAll('.question-block').length;
            questionCountEl.value = remaining;
        });

        // add add next button handler
        const addBtn = block.querySelector('.add-next-btn');
        addBtn.addEventListener('click', () => {
            const newBlock = createQuestionBlock(index + 1);
            block.insertAdjacentElement('afterend', newBlock);
            updateQuestionNumbers();
            const currentCount = parseInt(questionCountEl.value) || 0;
            questionCountEl.value = currentCount + 1;
        });

        return block;
    }

    function buildQuestions(count) {
        questionsContainer.innerHTML = '';
        for (let i = 0; i < count; i++) {
            const block = createQuestionBlock(i);
            questionsContainer.appendChild(block);
        }
    }

    function updateQuestionNumbers() {
        const blocks = questionsContainer.querySelectorAll('.question-block');
        blocks.forEach((block, index) => {
            block.querySelector('.question-number').textContent = index + 1;
            // update names
            const textEl = block.querySelector('.question-text');
            const typeEl = block.querySelector('.question-type');
            const correctEl = block.querySelector('.correct-answer');
            textEl.name = `questions-${index}-text`;
            typeEl.name = `questions-${index}-type`;
            correctEl.name = `questions-${index}-correct`;
            // update answers names
            const answers = block.querySelectorAll('.answer-group input');
            answers.forEach((input, aIndex) => {
                const letter = ['A', 'B', 'C', 'D'][aIndex];
                input.name = `questions-${index}-answer-${letter}`;
            });
        });
    }

    function populateAnswers(optionCount, container, correctSelect, qIndex) {
        container.innerHTML = '';
        correctSelect.innerHTML = '';
        const letters = ['A', 'B', 'C', 'D'].slice(0, optionCount);
        for (const L of letters) {
            const wrapper = document.createElement('div');
            wrapper.className = 'answer-group';
            wrapper.innerHTML = `\n        <label class="form-label">Answer ${L}</label>\n        <input type="text" name="questions-${qIndex}-answer-${L}" class="answer-${L} form-input" placeholder="Enter answer ${L}">\n      `;
            container.appendChild(wrapper);

            const opt = document.createElement('option');
            opt.value = L;
            opt.textContent = L;
            correctSelect.appendChild(opt);
        }
    }

    function clampNumber(v, min, max) { return Math.max(min, Math.min(max, v)); }
    function slugify(s) { return (s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, ''); }
});
