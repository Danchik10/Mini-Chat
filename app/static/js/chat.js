// Переменные
let selectedUserId = null;  // Хранит ID пользователя, с которым мы общаемся в чате
let socket = null;          // Хранит объект WebSocket для соединения с сервером

// Функция для выхода из аккаунта
async function logout() {
    try {
        const response = await fetch('/auth/logout', {
            method: 'POST',
            credentials: 'include'
        });

        if (response.ok) {
            window.location.href = '/auth/login/';
        } else {
            console.error('Ошибка при выходе');
        }
    } catch (error) {
        console.error('Ошибка при выполнении запроса:', error);
    }
}

// Функция для добавления обработчиков клика на пользователей
function addUserClickListeners() {
    document.querySelectorAll('.user-item').forEach(item => {
        item.onclick = event => selectUser(
            item.getAttribute('data-user-id'),
            item.textContent,
            event
        );
    });
}

// Выбор пользователя для общения
async function selectUser(userId, userName, event) {
    selectedUserId = userId;
    document.getElementById('chatHeader').innerHTML = `<span>Чат с ${userName}</span><button class="logout-button" id="logoutButton">Выход</button>`;
    document.getElementById('messageInput').disabled = false;
    document.getElementById('sendButton').disabled = false;

    document.querySelectorAll('.user-item').forEach(item => item.classList.remove('active'));
    event.target.classList.add('active');

    const messagesContainer = document.getElementById('messages');
    messagesContainer.innerHTML = '';
    messagesContainer.style.display = 'block';

    document.getElementById('logoutButton').onclick = logout;

    await loadMessages(userId);
    connectWebSocket();
}

// Загрузка предыдущих сообщений
async function loadMessages(userId) {
    try {
        const response = await fetch(`/message/${userId}/`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const messages = await response.json();

        const messagesContainer = document.getElementById('messages');
        messagesContainer.innerHTML = messages.map(message =>
            createMessageElement(message.content, message.sender_id)
        ).join('');

        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    } catch (error) {
        console.error('Ошибка загрузки сообщений:', error);
    }
}

// Соединение с WebSocket
function connectWebSocket() {
    if (socket) {
        socket.close();
    }

    // Подключаемся с ID ТЕКУЩЕГО пользователя, чтобы получать сообщения
    socket = new WebSocket(`wss://${window.location.host}/ws/${currentUserId}/`);

    socket.onopen = () => {
        console.log('WebSocket соединение установлено для пользователя:', currentUserId);
    };

    socket.onmessage = (event) => {
        try {
            const incomingMessage = JSON.parse(event.data);
            console.log('Получено сообщение через WebSocket:', incomingMessage);

            // Проверяем, что сообщение относится к текущему выбранному чату
            if (incomingMessage.sender_id === selectedUserId || incomingMessage.recipient_id === selectedUserId) {
                addMessage(incomingMessage.content, incomingMessage.sender_id);
            }
        } catch (error) {
            console.error('Ошибка обработки WebSocket сообщения:', error);
        }
    };

    socket.onclose = (event) => {
        console.log('WebSocket соединение закрыто:', event.code, event.reason);

        // Пытаемся переподключиться через 3 секунды
        setTimeout(() => {
            if (selectedUserId) {
                console.log('Пытаемся переподключиться...');
                connectWebSocket();
            }
        }, 3000);
    };

    socket.onerror = (error) => {
        console.error('WebSocket ошибка:', error);
    };
}

// Отправка сообщения
async function sendMessage() {
    const messageInput = document.getElementById('messageInput');
    const message = messageInput.value.trim();

    if (message && selectedUserId) {
        const payload = {
            recipient_id: selectedUserId,
            content: message
        };

        try {
            const response = await fetch('/message/message_add/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            // Добавляем сообщение в чат сразу (не дожидаясь WebSocket)
            addMessage(message, currentUserId);
            messageInput.value = '';

            console.log('Сообщение отправлено:', payload);
        } catch (error) {
            console.error('Ошибка при отправке сообщения:', error);
            alert('Ошибка при отправке сообщения');
        }
    }
}

// Добавление нового сообщения в чат
function addMessage(text, sender_id) {
    const messagesContainer = document.getElementById('messages');
    messagesContainer.insertAdjacentHTML('beforeend', createMessageElement(text, sender_id));
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Формирование HTML-элемента для сообщения
function createMessageElement(text, sender_id) {
    const messageClass = sender_id === currentUserId ? 'my-message' : 'other-message';
    return `<div class="message ${messageClass}">${text}</div>`;
}

// функция для получения списка пользователей
async function fetchUsers() {
    try {
        const response = await fetch('/auth/all_users');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const users = await response.json();
        const userList = document.getElementById('userList');

        // Очищаем текущий список пользователей
        userList.innerHTML = '';

        // Создаем элемент "Избранное" для текущего пользователя
        const favoriteElement = document.createElement('div');
        favoriteElement.classList.add('user-item');
        favoriteElement.setAttribute('data-user-id', currentUserId);
        favoriteElement.textContent = 'Избранное';

        // Добавляем "Избранное" в начало списка
        userList.appendChild(favoriteElement);

        // Генерация списка остальных пользователей
        users.forEach(user => {
            if (user.id !== currentUserId) {
                const userElement = document.createElement('div');
                userElement.classList.add('user-item');
                userElement.setAttribute('data-user-id', user.id);
                userElement.textContent = user.name;
                userList.appendChild(userElement);
            }
        });

        // Повторно добавляем обработчики событий для каждого пользователя
        addUserClickListeners();

        console.log('Список пользователей обновлен');
    } catch (error) {
        console.error('Ошибка при загрузке списка пользователей:', error);
    }
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    console.log('Инициализация чата для пользователя:', currentUserId);

    addUserClickListeners();
    fetchUsers();

    document.getElementById('sendButton').onclick = sendMessage;

    document.getElementById('messageInput').addEventListener('keypress', async (e) => {
        if (e.key === 'Enter') {
            await sendMessage();
        }
    });

    // Устанавливаем начальное WebSocket соединение
    connectWebSocket();
});

// Обновление списка пользователей каждые 30 секунд (вместо 10)
setInterval(fetchUsers, 30000);