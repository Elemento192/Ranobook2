function createFloatingEmojis() {
    const emojis = ['😊', '✨', '🌟', '🎈', '💫', '🦄', '🐱', '🐶', '🌈', '🍭'];
    
    setInterval(() => {
        if (Math.random() > 0.7) {
            const emoji = document.createElement('div');
            emoji.textContent = emojis[Math.floor(Math.random() * emojis.length)];
            emoji.style.position = 'fixed';
            emoji.style.top = '-50px';
            emoji.style.left = `${Math.random() * 100}vw`;
            emoji.style.fontSize = `${20 + Math.random() * 20}px`;
            emoji.style.zIndex = '9998';
            emoji.style.pointerEvents = 'none';
            emoji.style.opacity = '0.7';
            emoji.style.animation = `emojiFloat ${4 + Math.random() * 3}s ease-in-out forwards`;
            
            document.body.appendChild(emoji);
            
            setTimeout(() => emoji.remove(), 7000);
        }
    }, 1500);
    
    const style = document.createElement('style');
    style.textContent = `
        @keyframes emojiFloat {
            0% { 
                transform: translateY(0) rotate(0deg) scale(0.5); 
                opacity: 0; 
            }
            10% { opacity: 0.7; }
            90% { opacity: 0.7; }
            100% { 
                transform: translateY(100vh) rotate(360deg) scale(1.2); 
                opacity: 0; 
            }
        }
    `;
    document.head.appendChild(style);
}

// 2. Мягкие пузырьки в шапке
function createHeaderBubbles() {
    const colors = ['#ffccd5', '#c9e4ff', '#d0f4de', '#fff3b0', '#e6ccff'];
    const header = document.querySelector('header');
    
    if (header) {
        for (let i = 0; i < 15; i++) {
            const bubble = document.createElement('div');
            bubble.style.position = 'absolute';
            bubble.style.top = `${10 + Math.random() * 20}px`;
            bubble.style.left = `${(i * 7)}%`;
            bubble.style.width = `${15 + Math.random() * 20}px`;
            bubble.style.height = bubble.style.width;
            bubble.style.backgroundColor = colors[i % colors.length];
            bubble.style.borderRadius = '50%';
            bubble.style.opacity = '0.4';
            bubble.style.filter = 'blur(1px)';
            bubble.style.animation = `bubbleFloat ${3 + Math.random() * 4}s infinite alternate ease-in-out`;
            header.appendChild(bubble);
        }
        
        const style = document.createElement('style');
        style.textContent = `
            @keyframes bubbleFloat {
                0% { transform: translateY(0px) scale(1); }
                100% { transform: translateY(-10px) scale(1.1); }
            }
        `;
        document.head.appendChild(style);
    }
}

// 3. Веселые сообщения
function showFunMessages() {
    const messages = [
        "🌟 Ура! Новые книги ждут!",
        "📖 Чтение делает день лучше!",
        "😊 Улыбнись, сегодня отличный день!",
        "✨ Ты молодец, что читаешь!",
        "🌈 Пусть сегодня будет ярко!"
    ];
    
    setInterval(() => {
        if (Math.random() > 0.8) {
            const message = messages[Math.floor(Math.random() * messages.length)];
            const toast = document.createElement('div');
            toast.textContent = message;
            toast.style.position = 'fixed';
            toast.style.bottom = '20px';
            toast.style.right = '20px';
            toast.style.background = 'linear-gradient(135deg, #a8d0e6, #f8c8dc)';
            toast.style.color = '#333';
            toast.style.padding = '12px 18px';
            toast.style.borderRadius = '20px';
            toast.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
            toast.style.zIndex = '10000';
            toast.style.fontWeight = '500';
            toast.style.animation = 'toastSlide 3s forwards';
            toast.style.border = '2px dashed #ffb6c1';
            
            document.body.appendChild(toast);
            
            setTimeout(() => toast.remove(), 3000);
        }
    }, 15000);
    
    const style = document.createElement('style');
    style.textContent = `
        @keyframes toastSlide {
            0% { opacity: 0; transform: translateX(100px); }
            20% { opacity: 1; transform: translateX(0); }
            80% { opacity: 1; transform: translateX(0); }
            100% { opacity: 0; transform: translateX(100px); }
        }
    `;
    document.head.appendChild(style);
}

// 4. Мягкая смена фона
function changeSoftBackgrounds() {
    const backgrounds = [
        'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
        'linear-gradient(135deg, #ffdfd6 0%, #fbc2eb 100%)',
        'linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%)',
        'linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%)',
        'linear-gradient(135deg, #fad0c4 0%, #ffd1ff 100%)'
    ];
    
    let current = 0;
    const body = document.body;
    body.style.transition = 'background 2s ease';
    
    setInterval(() => {
        current = (current + 1) % backgrounds.length;
        body.style.background = backgrounds[current];
    }, 45000);
}

// 5. Инициализация графика прогресса
function initProgressChart() {
    const statsElement = document.getElementById('stats-data');
    
    if (!statsElement) {
        console.log('Элемент статистики не найден');
        return;
    }
    
    const totalBooks = parseInt(statsElement.dataset.total) || 0;
    const readBooks = parseInt(statsElement.dataset.read) || 0;
    const readingBooks = parseInt(statsElement.dataset.reading) || 0;
    const plannedBooks = parseInt(statsElement.dataset.planned) || 0;
    
    function calculatePercentage(value) {
        if (totalBooks === 0 || isNaN(value)) return 0;
        return Math.round((value / totalBooks) * 100);
    }
    
    setTimeout(() => {
        const bars = [
            { id: 'chart-read', percent: calculatePercentage(readBooks), label: 'Прочитано', color: '#a8d0e6' },
            { id: 'chart-reading', percent: calculatePercentage(readingBooks), label: 'Читаю сейчас', color: '#f8c8dc' },
            { id: 'chart-planned', percent: calculatePercentage(plannedBooks), label: 'Запланировано', color: '#d0f4de' }
        ];
        
        bars.forEach(bar => {
            const barElement = document.getElementById(bar.id);
            if (barElement) {
                barElement.style.width = '0%';
                barElement.style.backgroundColor = bar.color;
                setTimeout(() => {
                    barElement.style.transition = 'width 1.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
                    barElement.style.width = bar.percent + '%';
                }, 300);
                
                barElement.innerHTML = `
                    <span class="bar-label">${bar.label}</span>
                    <span class="bar-percentage">${bar.percent}%</span>
                `;
            }
        });
    }, 500);
}

// 6. Анимация карточек статистики
function animateStats() {
    const statCards = document.querySelectorAll('.stat-card-christmas');
    statCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'scale(0.8)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
            card.style.opacity = '1';
            card.style.transform = 'scale(1)';
        }, index * 150);
    });
}

// 7. Эффекты для карточек книг
function initBookCardEffects() {
    const bookCards = document.querySelectorAll('.book-card-christmas');
    
    bookCards.forEach(card => {
        card.style.transition = 'transform 0.3s ease, box-shadow 0.3s ease';
        
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-8px) rotate(1deg)';
            this.style.boxShadow = '0 15px 30px rgba(0,0,0,0.15)';
            
            for (let i = 0; i < 2; i++) {
                setTimeout(() => createSparkle(this), i * 200);
            }
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) rotate(0deg)';
            this.style.boxShadow = '';
        });
    });
    
    const style = document.createElement('style');
    style.textContent = `
        @keyframes sparklePop {
            0% { 
                transform: scale(0) rotate(0deg); 
                opacity: 0; 
            }
            50% { opacity: 1; }
            100% { 
                transform: scale(1.5) rotate(180deg); 
                opacity: 0; 
            }
        }
        
        .bar-percentage {
            margin-left: auto;
            font-size: 0.9em;
            font-weight: bold;
        }
        
        .book-card-christmas {
            border-radius: 16px;
            overflow: hidden;
            border: 2px solid transparent;
            background: linear-gradient(white, white) padding-box,
                      linear-gradient(135deg, #a8d0e6, #f8c8dc) border-box;
        }
    `;
    document.head.appendChild(style);
}

function createSparkle(card) {
    const sparkle = document.createElement('div');
    sparkle.innerHTML = '✨';
    sparkle.style.position = 'absolute';
    sparkle.style.left = Math.random() * 80 + 10 + '%';
    sparkle.style.top = Math.random() * 80 + 10 + '%';
    sparkle.style.fontSize = '16px';
    sparkle.style.opacity = '0';
    sparkle.style.animation = 'sparklePop 0.8s ease-out forwards';
    sparkle.style.pointerEvents = 'none';
    sparkle.style.zIndex = '10';
    
    card.appendChild(sparkle);
    
    setTimeout(() => {
        if (sparkle.parentNode) {
            sparkle.remove();
        }
    }, 800);
}

// 8. Функция для установки целей
function setReadingGoals() {
    const readingGoal = document.getElementById('reading_goal')?.value;
    const readingTime = document.getElementById('reading_time')?.value;
    
    if (readingGoal && readingTime) {
        createConfettiEffect();
        
        const message = `🎯 Отлично! Цели установлены!\n\n📚 Книг в год: ${readingGoal}\n⏰ Чтения в день: ${readingTime} минут\n\nУ тебя всё получится! 💪`;
        
        const modal = document.createElement('div');
        modal.style.position = 'fixed';
        modal.style.top = '50%';
        modal.style.left = '50%';
        modal.style.transform = 'translate(-50%, -50%)';
        modal.style.background = 'linear-gradient(135deg, #ffdfd6, #c2e9fb)';
        modal.style.padding = '2rem';
        modal.style.borderRadius = '24px';
        modal.style.boxShadow = '0 20px 40px rgba(0,0,0,0.2)';
        modal.style.zIndex = '10001';
        modal.style.textAlign = 'center';
        modal.style.maxWidth = '400px';
        modal.style.border = '3px dashed #ffb6c1';
        
        modal.innerHTML = `
            <div style="font-size: 48px; margin-bottom: 1rem;">🎉</div>
            <h3 style="margin: 0 0 1rem 0; color: #333;">Цели установлены!</h3>
            <p style="color: #555; line-height: 1.5;">${message.split('\n').join('<br>')}</p>
            <button style="margin-top: 1.5rem; padding: 10px 30px; background: #a8d0e6; border: none; border-radius: 20px; color: white; font-weight: bold; cursor: pointer; transition: transform 0.2s;">
                Понятно!
            </button>
        `;
        
        document.body.appendChild(modal);
        
        modal.querySelector('button').addEventListener('click', function() {
            modal.style.opacity = '0';
            modal.style.transform = 'translate(-50%, -50%) scale(0.9)';
            setTimeout(() => modal.remove(), 300);
        });
        
        localStorage.setItem('reading_goal', readingGoal);
        localStorage.setItem('reading_time', readingTime);
    } else {
        alert('😊 Пожалуйста, заполните оба поля!');
    }
}

function createConfettiEffect() {
    const emojis = ['🎉', '✨', '🌟', '🎈', '💫', '📚', '😊', '🌈'];
    
    for (let i = 0; i < 25; i++) {
        setTimeout(() => {
            const confetti = document.createElement('div');
            confetti.innerHTML = emojis[Math.floor(Math.random() * emojis.length)];
            confetti.style.position = 'fixed';
            confetti.style.left = Math.random() * 100 + 'vw';
            confetti.style.top = '-50px';
            confetti.style.fontSize = Math.random() * 20 + 15 + 'px';
            confetti.style.zIndex = '10000';
            confetti.style.animation = `confettiFloat ${Math.random() * 2 + 1}s forwards ease-out`;
            confetti.style.pointerEvents = 'none';
            
            document.body.appendChild(confetti);
            
            setTimeout(() => confetti.remove(), 3000);
        }, i * 50);
    }
    
    if (!document.querySelector('style[data-confetti]')) {
        const style = document.createElement('style');
        style.setAttribute('data-confetti', 'true');
        style.textContent = `
            @keyframes confettiFloat {
                0% { 
                    transform: translateY(0) rotate(0deg); 
                    opacity: 1; 
                }
                100% { 
                    transform: translateY(100vh) rotate(720deg); 
                    opacity: 0; 
                }
            }
        `;
        document.head.appendChild(style);
    }
}

// 9. Загрузка сохраненных целей
function loadSavedGoals() {
    const savedGoal = localStorage.getItem('reading_goal');
    const savedTime = localStorage.getItem('reading_time');
    
    if (savedGoal && document.getElementById('reading_goal')) {
        document.getElementById('reading_goal').value = savedGoal;
    }
    
    if (savedTime && document.getElementById('reading_time')) {
        document.getElementById('reading_time').value = savedTime;
    }
}

// 10. Приветственное сообщение
function showWelcomeMessage() {
    const username = document.querySelector('.username-christmas')?.textContent || 'читатель';
    const totalBooks = document.getElementById('stats-data')?.dataset.total || '0';
    const readBooks = document.getElementById('stats-data')?.dataset.read || '0';
    
    console.log(`%c👋 Привет, ${username}!`, 'font-size: 16px; color: #a8d0e6; font-weight: bold;');
    console.log(`%cТвоя библиотека: 📚 ${totalBooks} книг | ✅ ${readBooks} прочитано`, 'font-size: 14px; color: #f8c8dc;');
    
    if (parseInt(readBooks) >= 3) {
        createAchievementPopup(`🎊 Ух ты!`, `Ты уже прочитал ${readBooks} книг! Так держать!`);
    }
}

function createAchievementPopup(title, message) {
    const existingPopup = document.querySelector('.achievement-popup');
    if (existingPopup) return;
    
    const popup = document.createElement('div');
    popup.className = 'achievement-popup';
    popup.innerHTML = `
        <div class="popup-content">
            <div class="popup-icon" style="font-size: 48px; margin-bottom: 1rem;">🎉</div>
            <h4 style="margin: 0 0 0.5rem 0; color: #333;">${title}</h4>
            <p style="color: #555; margin: 0;">${message}</p>
        </div>
    `;
    
    popup.style.position = 'fixed';
    popup.style.top = '30px';
    popup.style.right = '30px';
    popup.style.background = 'linear-gradient(135deg, #ffdfd6, #c2e9fb)';
    popup.style.color = '#333';
    popup.style.padding = '1.5rem';
    popup.style.borderRadius = '20px';
    popup.style.boxShadow = '0 10px 30px rgba(0,0,0,0.15)';
    popup.style.zIndex = '10000';
    popup.style.animation = 'popupSlide 0.5s ease-out';
    popup.style.border = '2px solid #ffb6c1';
    popup.style.maxWidth = '300px';
    
    document.body.appendChild(popup);
    
    setTimeout(() => {
        popup.style.animation = 'popupSlideOut 0.5s ease-out forwards';
        setTimeout(() => popup.remove(), 500);
    }, 4000);
    
    if (!document.querySelector('style[data-popup]')) {
        const style = document.createElement('style');
        style.setAttribute('data-popup', 'true');
        style.textContent = `
            @keyframes popupSlide {
                from { 
                    transform: translateX(100%) translateY(-20px); 
                    opacity: 0; 
                }
                to { 
                    transform: translateX(0) translateY(0); 
                    opacity: 1; 
                }
            }
            
            @keyframes popupSlideOut {
                from { 
                    transform: translateX(0) translateY(0); 
                    opacity: 1; 
                }
                to { 
                    transform: translateX(100%) translateY(-20px); 
                    opacity: 0; 
                }
            }
        `;
        document.head.appendChild(style);
    }
}

// 11. Советы по чтению
let timeOnProfile = 0;
setInterval(() => {
    timeOnProfile += 1;
    
    if (timeOnProfile % 45 === 0) {
        showRandomTip();
    }
}, 1000);

function showRandomTip() {
    const tips = [
        "💡 Не забывай делать перерывы во время чтения!",
        "🌈 Попробуй читать в разных местах — это весело!",
        "✨ Записывай свои мысли о книге",
        "😊 Делись книгами с друзьями — это удваивает удовольствие!"
    ];
    
    const randomTip = tips[Math.floor(Math.random() * tips.length)];
    console.log(`%c${randomTip}`, 'font-size: 14px; color: #96e6a1; font-weight: bold;');
}

// 12. Интерактивные элементы
function initInteractiveElements() {
    // Кнопки
    document.querySelectorAll('button, .btn-christmas-explore, .btn-set-goals').forEach(btn => {
        btn.style.transition = 'all 0.3s ease';
        btn.style.cursor = 'pointer';
        
        btn.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.05)';
            this.style.boxShadow = '0 5px 15px rgba(0,0,0,0.1)';
        });
        
        btn.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
            this.style.boxShadow = '';
        });
        
        btn.addEventListener('click', function() {
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = 'scale(1.05)';
            }, 100);
        });
    });
    
    // Инпут поля
    document.querySelectorAll('input').forEach(input => {
        input.style.transition = 'all 0.3s ease';
        
        input.addEventListener('focus', function() {
            this.style.transform = 'scale(1.02)';
            this.style.boxShadow = '0 0 0 3px rgba(168, 208, 230, 0.3)';
        });
        
        input.addEventListener('blur', function() {
            this.style.transform = 'scale(1)';
            this.style.boxShadow = '';
        });
    });
}

// 13. Мягкие тени и скругления
function applySoftStyles() {
    const style = document.createElement('style');
    style.textContent = `
        * {
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            transition: background 1s ease;
        }
        
        .stat-card-christmas {
            border-radius: 20px;
            overflow: hidden;
            transition: all 0.4s ease;
            border: 2px solid #f0f0f0;
        }
        
        .stat-card-christmas:hover {
            border-color: #a8d0e6;
        }
        
        .chart-container {
            border-radius: 16px;
            padding: 1.5rem;
            background: white;
            box-shadow: 0 8px 25px rgba(0,0,0,0.08);
        }
        
        .progress-bar {
            border-radius: 10px;
            overflow: hidden;
            height: 30px;
            background: #f5f5f5;
        }
        
        .bar-percentage {
            padding: 0 10px;
            font-weight: 600;
        }
        
        .bar-label {
            padding-left: 10px;
            font-weight: 500;
        }
        
        /* Анимации для плавного появления */
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .container, .profile-header, .books-section {
            animation: fadeIn 0.6s ease-out;
        }
    `;
    document.head.appendChild(style);
}

// Главная функция инициализации
document.addEventListener('DOMContentLoaded', function() {
    // Основные эффекты
    createHeaderBubbles();
    createFloatingEmojis();
    showFunMessages();
    changeSoftBackgrounds();
    applySoftStyles();
    initInteractiveElements();
    
    // Эффекты для профиля
    if (document.getElementById('stats-data')) {
        initProgressChart();
        animateStats();
        initBookCardEffects();
        showWelcomeMessage();
        loadSavedGoals();
    }
    
    // Обработчик для кнопки установки целей
    const setGoalsBtn = document.querySelector('.btn-set-goals');
    if (setGoalsBtn) {
        setGoalsBtn.addEventListener('click', setReadingGoals);
    }
    
    // Веселый курсор
    document.body.style.cursor = "default";
});

// Экспортируем функции
window.funEffects = {
    createHeaderBubbles,
    createFloatingEmojis,
    showFunMessages,
    changeSoftBackgrounds,
    initProgressChart,
    animateStats,
    initBookCardEffects,
    setReadingGoals,
    showWelcomeMessage,
    loadSavedGoals
};