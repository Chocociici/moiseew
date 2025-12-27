let currentUser = null;
let coins = 0;
let countdown = 60;
let timerInterval = null;
let selectedFishId = null;
let allFish = [];
let lastCoinUpdate = Date.now();

// Основная инициализация
document.addEventListener('DOMContentLoaded', function() {
    loadUserInfo();
    startCoinTimer();
    
    // Загружаем фон региона
    loadRegionBackground();
    
    // Обновляем интерфейс каждую секунду
    setInterval(updateUI, 1000);
});

// Загрузка информации пользователя
async function loadUserInfo() {
    try {
        const response = await fetch('/api/user_info');
        const user = await response.json();
        currentUser = user;
        coins = user.coins;
        
        // Обновляем отображение монет
        document.getElementById('coins').textContent = coins;
        
        // Если мы на главной странице, загружаем рыбок
        if (document.querySelector('.aquarium')) {
            loadAllFish();
        }
    } catch (error) {
        console.error('Ошибка загрузки пользователя:', error);
    }
}

// Таймер монет
function startCoinTimer() {
    updateCoinsDisplay();
    
    timerInterval = setInterval(() => {
        countdown--;
        
        if (countdown <= 0) {
            addCoin();
            countdown = 60;
        }
    }, 1000);
}

// Добавление монеты
async function addCoin() {
    try {
        const response = await fetch('/api/add_coins', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'}
        });
        const data = await response.json();
        if (data.success) {
            coins = data.coins;
            updateCoinsDisplay();
        }
    } catch (error) {
        console.error('Ошибка добавления монеты:', error);
    }
}

function updateCoinsDisplay() {
    const coinsElement = document.getElementById('coins');
    if (coinsElement) {
        coinsElement.textContent = coins;
    }
}

// Загрузка фона региона
async function loadRegionBackground() {
    try {
        const response = await fetch('/api/user_info');
        const data = await response.json();
        
        if (data.region) {
            updateRegionBackground(data.region);
        }
    } catch (error) {
        console.error('Ошибка загрузки фона:', error);
    }
}

function updateRegionBackground(region) {
    const regionBg = document.getElementById('region-bg');
    if (!regionBg) return;
    
    // Только Европа имеет картинку, остальные - цветной фон
    if (region === 'европа') {
        regionBg.style.backgroundImage = `url('/static/Europe.png')`;
        regionBg.style.backgroundColor = 'transparent';
    } else {
        regionBg.style.backgroundImage = 'none';
        
        // Устанавливаем цвет фона для других регионов
        const regionColors = {
            'азия': '#bdcfdf',
            'африка': '#e0d9bf',
            'америка': '#bfe0d9'
        };
        
        regionBg.style.backgroundColor = regionColors[region] || '#151c22';
    }
}

// Загрузка всех рыбок
async function loadAllFish() {
    try {
        const response = await fetch('/api/get_fish');
        allFish = await response.json();
        renderFish();
        startFishAnimation();
    } catch (error) {
        console.error('Ошибка загрузки рыбок:', error);
    }
}

// Отображение рыбок
function renderFish() {
    const aquarium = document.getElementById('aquarium');
    if (!aquarium) return;
    
    aquarium.innerHTML = '';
    
    allFish.forEach(fish => {
        const fishElement = createFishElement(fish);
        aquarium.appendChild(fishElement);
    });
}

// Создание элемента рыбки
function createFishElement(fish) {
    const fishDiv = document.createElement('div');
    fishDiv.className = 'fish';
    fishDiv.dataset.id = fish.id;
    
    // Случайная позиция при первой загрузке
    const x = fish.x || Math.random() * 80 + 10;
    const y = fish.y || Math.random() * 80 + 10;
    
    fishDiv.style.left = `${x}%`;
    fishDiv.style.top = `${y}%`;
    
    // Аватар рыбки
    const avatar = document.createElement('div');
    avatar.className = 'fish-avatar';
    
    // Применяем цвет к рыбке
    const hue = getHueFromColor(fish.color);
    avatar.style.filter = `hue-rotate(${hue}deg) saturate(1.2)`;
    avatar.style.backgroundImage = `url('/static/fish1.png')`;
    
    // Имя рыбки
    const name = document.createElement('div');
    name.className = 'fish-name';
    name.textContent = fish.name;
    name.style.borderColor = fish.color || '#FFD700';
    
    // Сообщение рыбки (если есть)
    if (fish.message) {
        const message = document.createElement('div');
        message.className = 'message-bubble';
        message.textContent = fish.message;
        fishDiv.appendChild(message);
    }
    
    fishDiv.appendChild(avatar);
    fishDiv.appendChild(name);
    
    // Клик по рыбке
    fishDiv.addEventListener('click', (e) => {
        e.stopPropagation();
        selectedFishId = fish.id;
        
        // Создаем всплывающее окно с информацией о рыбке
        createAndShowFishPopup(fish);
    });
    
    return fishDiv;
}

// Создание и показ всплывающего окна с информацией о рыбке
function createAndShowFishPopup(fish) {
    // Удаляем старое всплывающее окно, если есть
    const oldPopup = document.querySelector('.fish-popup-overlay');
    if (oldPopup) {
        oldPopup.remove();
    }
    
    // Создаем overlay
    const overlay = document.createElement('div');
    overlay.className = 'fish-popup-overlay';
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0,0,0,0.7);
        z-index: 1000;
        display: flex;
        align-items: center;
        justify-content: center;
    `;
    
    // Создаем контент попапа
    const popupContent = document.createElement('div');
    popupContent.className = 'fish-popup-content';
    popupContent.style.cssText = `
        background: white;
        padding: 25px;
        border-radius: 15px;
        min-width: 280px;
        max-width: 350px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        text-align: center;
        border: 2px solid #4a90e2;
    `;
    
    // Создаем HTML контент
    let popupHTML = `
        <h3 style="margin-bottom: 15px; color: #333;">${fish.name}</h3>
        <div style="text-align: left; margin-bottom: 20px;">
            <div style="margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid #eee;">
                <span style="font-weight: bold; color: #555; display: inline-block; width: 100px;">Владелец:</span>
                <span>${fish.owner}</span>
            </div>
            <div style="margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid #eee;">
                <span style="font-weight: bold; color: #555; display: inline-block; width: 100px;">Дата создания:</span>
                <span>${fish.created_at || 'Неизвестно'}</span>
            </div>
            <div style="margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid #eee;">
                <span style="font-weight: bold; color: #555; display: inline-block; width: 100px;">Цвет:</span>
                <span>${fish.color}</span>
                <span style="display: inline-block; width: 20px; height: 20px; border-radius: 4px; vertical-align: middle; margin-left: 10px; border: 1px solid #ddd; background-color: ${fish.color};"></span>
            </div>
            <div style="margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid #eee;">
                <span style="font-weight: bold; color: #555; display: inline-block; width: 100px;">Регион:</span>
                <span>${fish.region}</span>
            </div>
        </div>
    `;
    
    // Проверяем, является ли рыбка пользователя
    if (currentUser && fish.user_id === currentUser.id) {
        popupHTML += `
            <button id="delete-fish-btn" style="width: 100%; padding: 12px; background: #ff6b6b; color: white; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; transition: all 0.3s; font-size: 14px; margin-bottom: 10px;">
                Удалить рыбку
            </button>
        `;
    }
    
    popupHTML += `
        <button id="close-popup-btn" style="width: 100%; padding: 12px; background: #4a90e2; color: white; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; transition: all 0.3s;">
            Закрыть
        </button>
    `;
    
    popupContent.innerHTML = popupHTML;
    overlay.appendChild(popupContent);
    document.body.appendChild(overlay);
    
    // Добавляем обработчики событий
    const closeBtn = popupContent.querySelector('#close-popup-btn');
    const deleteBtn = popupContent.querySelector('#delete-fish-btn');
    
    // Обработчик закрытия
    closeBtn.addEventListener('click', function() {
        overlay.remove();
        selectedFishId = null;
    });
    
    // Обработчик удаления
    if (deleteBtn) {
        deleteBtn.addEventListener('click', function() {
            deleteFish(fish.id, overlay);
        });
    }
    
    // Закрытие при клике вне попапа
    overlay.addEventListener('click', function(e) {
        if (e.target === overlay) {
            overlay.remove();
            selectedFishId = null;
        }
    });
}

// Функция удаления рыбки
async function deleteFish(fishId, overlay) {
    if (!confirm('Вы уверены, что хотите удалить эту рыбку?')) {
        return;
    }
    
    const deleteBtn = overlay.querySelector('#delete-fish-btn');
    if (deleteBtn) {
        deleteBtn.disabled = true;
        deleteBtn.textContent = 'Удаление...';
    }
    
    try {
        const response = await fetch(`/api/delete_fish/${fishId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('Рыбка успешно удалена!');
            
            // Удаляем попап
            if (overlay) {
                overlay.remove();
            }
            
            // Перезагружаем список рыбок
            loadAllFish();
        } else {
            alert('Ошибка удаления рыбки. Возможно, это не ваша рыбка.');
            if (deleteBtn) {
                deleteBtn.disabled = false;
                deleteBtn.textContent = 'Удалить рыбку';
            }
        }
    } catch (error) {
        alert('Ошибка сети при удалении');
        if (deleteBtn) {
            deleteBtn.disabled = false;
            deleteBtn.textContent = 'Удалить рыбку';
        }
    }
}

// Анимация плавания рыбок
function startFishAnimation() {
    const fishElements = document.querySelectorAll('.fish');
    
    fishElements.forEach(fish => {
        animateFish(fish);
    });
}

function animateFish(fish) {
    let x = parseFloat(fish.style.left);
    let y = parseFloat(fish.style.top);
    let direction = Math.random() * 360;
    let speed = 0.05 + Math.random() * 0.1;
    
    function move() {
        const rad = direction * Math.PI / 180;
        x += Math.cos(rad) * speed;
        y += Math.sin(rad) * speed;
        
        // Отскок от границ
        if (x < 5 || x > 95) {
            direction = 180 - direction;
            x = Math.max(5, Math.min(95, x));
        }
        if (y < 5 || y > 95) {
            direction = -direction;
            y = Math.max(5, Math.min(95, y));
        }
        
        fish.style.left = `${x}%`;
        fish.style.top = `${y}%`;
        
        requestAnimationFrame(move);
    }
    
    move();
    
    // Случайное изменение направления
    setInterval(() => {
        direction += (Math.random() - 0.5) * 60;
        speed = 0.05 + Math.random() * 0.1;
    }, 5000 + Math.random() * 5000);
}

// Отправка сообщения
async function sendMessage() {
    if (!selectedFishId) {
        alert('Выберите рыбку, кликнув по ней!');
        return;
    }
    
    const messageInput = document.getElementById('message-input');
    const message = messageInput.value.trim();
    
    if (!message) {
        alert('Введите сообщение!');
        return;
    }
    
    if (message.length > 12) {
        alert('Сообщение должно быть до 12 символов!');
        return;
    }
    
    const sendBtn = document.getElementById('send-button');
    sendBtn.disabled = true;
    
    try {
        const response = await fetch('/api/send_message', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                fish_id: selectedFishId,
                message: message
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            messageInput.value = '';
            alert('Сообщение отправлено!');
            loadAllFish(); // Обновляем рыбок
        } else {
            alert('Ошибка: ' + data.error);
        }
    } catch (error) {
        alert('Ошибка отправки сообщения');
    } finally {
        sendBtn.disabled = false;
    }
}

// Вспомогательная функция для конвертации цвета в hue-rotate
function getHueFromColor(color) {
    if (!color || !color.startsWith('#')) return '0deg';
    
    const colorMap = {
        '#FFD700': '0deg',    // желтый
        '#FF6B6B': '0deg',    // красный
        '#4ECDC4': '180deg',  // бирюзовый
        '#FF9FF3': '300deg'   // розовый
    };
    
    if (colorMap[color]) {
        return colorMap[color];
    }
    
    try {
        const r = parseInt(color.slice(1, 3), 16);
        const g = parseInt(color.slice(3, 5), 16);
        const b = parseInt(color.slice(5, 7), 16);
        
        const max = Math.max(r, g, b);
        const min = Math.min(r, g, b);
        
        if (max === min) return '0deg';
        
        let h = 0;
        if (max === r) {
            h = (g - b) / (max - min);
        } else if (max === g) {
            h = 2 + (b - r) / (max - min);
        } else {
            h = 4 + (r - g) / (max - min);
        }
        
        h = h * 60;
        if (h < 0) h += 360;
        
        return `${Math.round(h)}deg`;
    } catch (e) {
        return '0deg';
    }
}

// Помощь
function showHelp() {
    alert('Помощь по сайту:\n\n' +
          '⌂ - Главный экран с рыбками\n' +
          '! - Создание новой рыбки\n' +
          '? - Помощь (это окно)\n' +
          '☺ - Личный кабинет\n' +
          '🚪 - Выход\n\n' +
          'Кликните по рыбке, чтобы увидеть её информацию\n' +
          'Удалить можно только своих рыбок\n' +
          'Монеты накапливаются автоматически: 1 монета в минуту\n' +
          'Сообщение можно отправлять раз в 30 секунд\n' +
          'Имя рыбки - до 8 символов\n' +
          'Сообщение - до 12 символов');
}

// Обновление UI
function updateUI() {
    const now = Date.now();
    if (now - lastCoinUpdate > 60000) { // 1 минута
        lastCoinUpdate = now;
        addCoin();
    }
}

// Экспортируем функции для использования в base.html
window.showHelp = showHelp;
window.sendMessage = sendMessage;