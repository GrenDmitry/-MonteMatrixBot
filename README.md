# 🤖 Матрица табаков Монте-Кристо - Telegram Bot

Полностью готовый к развертыванию Telegram бот для управления матрицей табаков кальянной с PostgreSQL базой данных.

## 📋 Функции

✅ **Для всех пользователей:**
- `/start` - Справка и команды
- `/matrix` - Показать все бренды с количеством ароматов
- `/search [аромат]` - Поиск ароматов по названию
- `/stats` - Статистика базы
- Обычный поиск - просто напишите название аромата/бренда

✅ **Для администратора:**
- `/add_brand [название] [крепость] [сигарный]` - Добавить бренд
- `/add_flavor [бренд] [аромат]` - Добавить аромат к бренду
- `/delete_brand [название]` - Удалить бренд и все его ароматы
- `/delete_flavor [бренд] [аромат]` - Удалить конкретный аромат

## 📦 Файлы проекта

- `main.py` - Основной код бота
- `requirements.txt` - Python зависимости
- `Dockerfile` - Docker образ
- `.env.example` - Пример переменных окружения
- `railway.json` - Конфиг для Railway

## 🚀 Развертывание на Railway

### Способ 1: Через Railway CLI (быстро)

```bash
# 1. Установить Railway CLI
npm i -g @railway/cli

# 2. Логин
railway login

# 3. Создать новый проект
railway init

# 4. Добавить PostgreSQL
railway add --plugin=postgresql

# 5. Загрузить переменные окружения
railway variables set BOT_TOKEN=8246974554:AAFi_-htmrEDDDCTHVWpNvh1OHjTmWoC6zA
railway variables set ADMIN_ID=6016275429

# 6. Развернуть
railway up
```

### Способ 2: Через GitHub (рекомендуется)

1. **Создать GitHub репозиторий:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/monte-cristo-bot.git
   git push -u origin main
   ```

2. **На сайте Railway:**
   - Зайти на [railway.app](https://railway.app)
   - Нажать "New Project" → "Deploy from GitHub repo"
   - Выбрать ваш репозиторий

3. **Добавить сервисы:**
   - PostgreSQL базу (Railway автоматически создаст `DATABASE_URL`)
   - В переменных окружения добавить:
     - `BOT_TOKEN` = ваш токен
     - `ADMIN_ID` = ваш ID

4. **Развернуть:**
   - Railway автоматически развернет из `Dockerfile`

## 🔧 Локальная разработка

### Требования:
- Python 3.11+
- PostgreSQL

### Установка:

```bash
# 1. Клонировать репозиторий
git clone <your-repo-url>
cd monte-cristo-bot

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Создать .env файл
cp .env.example .env
# Отредактировать .env с вашими данными

# 5. Запустить
python main.py
```

## 📊 Структура базы данных

### Таблица `brands`
```
id          INTEGER PRIMARY KEY
name        VARCHAR(255) UNIQUE NOT NULL
strength    INTEGER (1-5) DEFAULT 2
cigar       BOOLEAN DEFAULT FALSE
created_at  TIMESTAMP
```

### Таблица `flavors`
```
id          INTEGER PRIMARY KEY
brand_id    INTEGER FOREIGN KEY
name        VARCHAR(255)
created_at  TIMESTAMP
UNIQUE (brand_id, name)
```

## 🔐 Безопасность

⚠️ **Важно:**
- Никогда не коммитьте `.env` файл с реальными токенами
- Используйте `.env.example` как шаблон
- На Railway переменные окружения хранятся в защищенном виде

## 📝 Примеры использования

```
Пользователь: /start
Бот: 🍁 Привет! Добро пожаловать в матрицу табаков...

Пользователь: mango
Бот: 🔍 Результаты поиска 'mango':
     💨 *Endorphin:* Mango
     🔥 *MustHave:* Mango Tango

Админ: /add_brand Endorphin 2 0
Бот: ✅ Бренд добавлен! 💨 *Endorphin*

Админ: /add_flavor Endorphin mango
Бот: ✅ Аромат добавлен! 🌿 *Endorphin:* mango

Пользователь: /matrix
Бот: 🍁 *Матрица табаков:*
     
     💨 *Endorphin*
      └ 5 ароматов | Средняя
     🔥 *MustHave*
      └ 12 ароматов | Выше среднего
```

## 🎯 Значения крепости

- 1️⃣ `🌿` Лёгкая
- 2️⃣ `💨` Средняя
- 3️⃣ `🔥` Выше среднего
- 4️⃣ `⚡` Крепкая
- 5️⃣ `💀` Очень крепкая

## 🆘 Решение проблем

### Ошибка подключения к БД:
```
DATABASE_URL неправильный или БД не запущена
→ Проверить переменные окружения на Railway
→ Убедиться что PostgreSQL добавлена в проект
```

### Бот не отвечает:
```
→ Проверить логи: railway logs
→ Убедиться что BOT_TOKEN правильный
→ Проверить что бот активен в BotFather
```

### Права администратора не работают:
```
→ Проверить ADMIN_ID совпадает с вашим Telegram ID
→ Перезапустить бота после изменения переменных
```

## 📚 Полезные ссылки

- [python-telegram-bot docs](https://python-telegram-bot.readthedocs.io/)
- [Railway docs](https://docs.railway.app/)
- [PostgreSQL docs](https://www.postgresql.org/docs/)

## 📄 Лицензия

MIT

---

**Создано для кальянной Монте-Кристо** 🍁