import os
import logging
from typing import List, Dict, Optional
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

# ========== ЛОГИРОВАНИЕ ==========
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ========== КОНФИГ ==========
BOT_TOKEN = os.getenv('BOT_TOKEN', '8246974554:AAFi_-htmrEDDDCTHVWpNvh1OHjTmWoC6zA')
ADMIN_ID = int(os.getenv('ADMIN_ID', '6016275429'))
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/monte_cristo')

# ========== БАЗА ДАННЫХ ==========
def get_connection():
    """Получить соединение с PostgreSQL"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        logger.error(f"Ошибка подключения к БД: {e}")
        return None

def init_db():
    """Инициализировать базу данных"""
    conn = get_connection()
    if not conn:
        logger.error("Не удалось подключиться к БД")
        return
    
    cursor = conn.cursor()
    
    try:
        # Таблица брендов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS brands (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) UNIQUE NOT NULL,
                strength INTEGER NOT NULL DEFAULT 2,
                cigar BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица ароматов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS flavors (
                id SERIAL PRIMARY KEY,
                brand_id INTEGER NOT NULL REFERENCES brands(id) ON DELETE CASCADE,
                name VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(brand_id, name)
            )
        ''')
        
        conn.commit()
        logger.info("✅ База данных инициализирована")
    except Exception as e:
        logger.error(f"Ошибка при инициализации БД: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

# ========== ФУНКЦИИ БД ==========
def add_brand(name: str, strength: int = 2, cigar: bool = False) -> Optional[int]:
    """Добавить новый бренд"""
    conn = get_connection()
    if not conn:
        return None
    
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO brands (name, strength, cigar) VALUES (%s, %s, %s) RETURNING id",
            (name, strength, cigar)
        )
        brand_id = cursor.fetchone()[0]
        conn.commit()
        return brand_id
    except psycopg2.IntegrityError:
        conn.rollback()
        return None
    except Exception as e:
        logger.error(f"Ошибка при добавлении бренда: {e}")
        conn.rollback()
        return None
    finally:
        cursor.close()
        conn.close()

def get_all_brands() -> List[Dict]:
    """Получить все бренды"""
    conn = get_connection()
    if not conn:
        return []
    
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("SELECT * FROM brands ORDER BY name")
        return cursor.fetchall()
    except Exception as e:
        logger.error(f"Ошибка при получении брендов: {e}")
        return []
    finally:
        cursor.close()
        conn.close()

def get_brand_id_by_name(name: str) -> Optional[int]:
    """Получить ID бренда по названию"""
    conn = get_connection()
    if not conn:
        return None
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM brands WHERE name = %s", (name,))
        row = cursor.fetchone()
        return row[0] if row else None
    except Exception as e:
        logger.error(f"Ошибка при получении ID бренда: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def get_brand_flavors(brand_id: int) -> List[str]:
    """Получить ароматы бренда"""
    conn = get_connection()
    if not conn:
        return []
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT name FROM flavors WHERE brand_id = %s ORDER BY name", (brand_id,))
        return [row[0] for row in cursor.fetchall()]
    except Exception as e:
        logger.error(f"Ошибка при получении ароматов: {e}")
        return []
    finally:
        cursor.close()
        conn.close()

def add_flavor(brand_name: str, flavor_name: str) -> bool:
    """Добавить аромат"""
    brand_id = get_brand_id_by_name(brand_name)
    if not brand_id:
        return False
    
    conn = get_connection()
    if not conn:
        return False
    
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO flavors (brand_id, name) VALUES (%s, %s)",
            (brand_id, flavor_name)
        )
        conn.commit()
        return True
    except psycopg2.IntegrityError:
        conn.rollback()
        return False
    except Exception as e:
        logger.error(f"Ошибка при добавлении аромата: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def search_flavors(query: str) -> List[Dict]:
    """Поиск ароматов по названию"""
    conn = get_connection()
    if not conn:
        return []
    
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute('''
            SELECT f.name as flavor, b.name as brand, b.strength, b.cigar
            FROM flavors f
            JOIN brands b ON f.brand_id = b.id
            WHERE LOWER(f.name) LIKE LOWER(%s) OR LOWER(b.name) LIKE LOWER(%s)
            ORDER BY b.name, f.name
        ''', (f'%{query}%', f'%{query}%'))
        return cursor.fetchall()
    except Exception as e:
        logger.error(f"Ошибка при поиске: {e}")
        return []
    finally:
        cursor.close()
        conn.close()

def get_stats() -> Dict:
    """Получить статистику"""
    conn = get_connection()
    if not conn:
        return {}
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM brands")
        total_brands = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM flavors")
        total_flavors = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM brands WHERE cigar = TRUE")
        cigar_brands = cursor.fetchone()[0]
        
        return {
            'total_brands': total_brands,
            'total_flavors': total_flavors,
            'cigar_brands': cigar_brands
        }
    except Exception as e:
        logger.error(f"Ошибка при получении статистики: {e}")
        return {}
    finally:
        cursor.close()
        conn.close()

def delete_brand(brand_name: str) -> bool:
    """Удалить бренд"""
    conn = get_connection()
    if not conn:
        return False
    
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM brands WHERE name = %s", (brand_name,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        logger.error(f"Ошибка при удалении бренда: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def delete_flavor(brand_name: str, flavor_name: str) -> bool:
    """Удалить аромат"""
    brand_id = get_brand_id_by_name(brand_name)
    if not brand_id:
        return False
    
    conn = get_connection()
    if not conn:
        return False
    
    cursor = conn.cursor()
    try:
        cursor.execute(
            "DELETE FROM flavors WHERE brand_id = %s AND name = %s",
            (brand_id, flavor_name)
        )
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        logger.error(f"Ошибка при удалении аромата: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========
def get_strength_emoji(strength: int) -> str:
    """Получить эмодзи крепости"""
    emojis = {1: '🌿', 2: '💨', 3: '🔥', 4: '⚡', 5: '💀'}
    return emojis.get(strength, '💨')

def get_strength_text(strength: int) -> str:
    """Получить текст крепости"""
    texts = {1: 'Лёгкая', 2: 'Средняя', 3: 'Выше среднего', 4: 'Крепкая', 5: 'Очень крепкая'}
    return texts.get(strength, 'Средняя')

# ========== КОМАНДЫ БОТА ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    text = f"""
🍁 Привет, {user.first_name}!

Добро пожаловать в матрицу табаков *Монте-Кристо*!

*Основные команды:*

/matrix - Показать все бренды
/search [аромат] - Поиск ароматов
/stats - Статистика

*Примеры:*
• Напишите `Endorphin` для поиска
• Или `/search mango`
• Или `/matrix` для всех брендов
"""
    
    if user.id == ADMIN_ID:
        text += "\n\n⚙️ *Администратору доступно:*"
        text += "\n/add_brand [название] [крепость] [сигарный]"
        text += "\n/add_flavor [бренд] [аромат]"
        text += "\n/delete_brand [название]"
        text += "\n/delete_flavor [бренд] [аромат]"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def show_matrix(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /matrix"""
    brands = get_all_brands()
    
    if not brands:
        await update.message.reply_text("📭 В базе пока нет брендов.")
        return
    
    text = "🍁 *Матрица табаков:*\n\n"
    
    for brand in brands:
        flavors = get_brand_flavors(brand['id'])
        emoji = get_strength_emoji(brand['strength'])
        cigar_text = " 🎯" if brand['cigar'] else ""
        text += f"{emoji} *{brand['name']}*{cigar_text}\n"
        text += f" └ {len(flavors)} ароматов | {get_strength_text(brand['strength'])}\n\n"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /search"""
    if not context.args:
        await update.message.reply_text("🔍 *Использование:* `/search mango`", parse_mode=ParseMode.MARKDOWN)
        return
    
    query = " ".join(context.args)
    results = search_flavors(query)
    
    if not results:
        await update.message.reply_text(f"🔍 По запросу *{query}* ничего не найдено.", parse_mode=ParseMode.MARKDOWN)
        return
    
    text = f"🔍 *Результаты поиска '{query}':*\n\n"
    
    for result in results:
        emoji = get_strength_emoji(result['strength'])
        cigar_text = " 🎯" if result['cigar'] else ""
        text += f"{emoji}{cigar_text} *{result['brand']}:* {result['flavor']}\n"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка обычных сообщений (поиск)"""
    query = update.message.text
    results = search_flavors(query)
    
    if not results:
        await update.message.reply_text(f"🔍 По запросу *{query}* ничего не найдено.", parse_mode=ParseMode.MARKDOWN)
        return
    
    text = f"🔍 *Результаты поиска '{query}':*\n\n"
    
    for result in results[:10]:
        emoji = get_strength_emoji(result['strength'])
        cigar_text = " 🎯" if result['cigar'] else ""
        text += f"{emoji}{cigar_text} *{result['brand']}:* {result['flavor']}\n"
    
    if len(results) > 10:
        text += f"\n... и ещё {len(results) - 10} результатов"
    
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /stats"""
    stats = get_stats()
    text = f"""
📊 *Статистика матрицы:*

• Брендов: *{stats.get('total_brands', 0)}*
• Ароматов: *{stats.get('total_flavors', 0)}*
• Сигарных брендов: *{stats.get('cigar_brands', 0)}*
"""
    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def add_brand_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавить бренд (админ)"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ У вас нет прав администратора.")
        return
    
    if len(context.args) < 1:
        await update.message.reply_text(
            "📝 *Использование:* `/add_brand Название [крепость=2] [сигарный=0]`\n\n"
            "Примеры:\n"
            "• `/add_brand Endorphin 1 0`\n"
            "• `/add_brand MustHave 2 0`\n"
            "• `/add_brand СигарныйБренд 4 1`",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    brand_name = context.args[0]
    strength = int(context.args[1]) if len(context.args) > 1 else 2
    cigar = bool(int(context.args[2])) if len(context.args) > 2 else False
    
    if strength < 1 or strength > 5:
        await update.message.reply_text("❌ Крепость должна быть от 1 до 5.")
        return
    
    brand_id = add_brand(brand_name, strength, cigar)
    
    if brand_id:
        emoji = get_strength_emoji(strength)
        cigar_text = " 🎯" if cigar else ""
        await update.message.reply_text(
            f"✅ *Бренд добавлен!*\n\n"
            f"{emoji} *{brand_name}*\n"
            f"Крепость: {get_strength_text(strength)}{cigar_text}",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await update.message.reply_text(f"❌ *Ошибка!* Бренд '{brand_name}' уже существует.", parse_mode=ParseMode.MARKDOWN)

async def add_flavor_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавить аромат (админ)"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ У вас нет прав администратора.")
        return
    
    if len(context.args) < 2:
        await update.message.reply_text(
            "📝 *Использование:* `/add_flavor Бренд Аромат`\n\n"
            "Примеры:\n"
            "• `/add_flavor Endorphin mango`\n"
            "• `/add_flavor MustHave cucunade`",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    brand_name = context.args[0]
    flavor_name = " ".join(context.args[1:])
    
    success = add_flavor(brand_name, flavor_name)
    
    if success:
        await update.message.reply_text(
            f"✅ *Аромат добавлен!*\n\n"
            f"🌿 *{brand_name}:* {flavor_name}",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await update.message.reply_text(
            f"❌ *Ошибка!* Проверьте:\n"
            f"1. Бренд '{brand_name}' существует\n"
            f"2. Аромат '{flavor_name}' ещё не добавлен",
            parse_mode=ParseMode.MARKDOWN
        )

async def delete_brand_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Удалить бренд (админ)"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ У вас нет прав администратора.")
        return
    
    if not context.args:
        await update.message.reply_text("📝 *Использование:* `/delete_brand Название`", parse_mode=ParseMode.MARKDOWN)
        return
    
    brand_name = " ".join(context.args)
    
    if delete_brand(brand_name):
        await update.message.reply_text(f"✅ Бренд '{brand_name}' и все его ароматы удалены.", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(f"❌ Бренд '{brand_name}' не найден.", parse_mode=ParseMode.MARKDOWN)

async def delete_flavor_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Удалить аромат (админ)"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ У вас нет прав администратора.")
        return
    
    if len(context.args) < 2:
        await update.message.reply_text("📝 *Использование:* `/delete_flavor Бренд Аромат`", parse_mode=ParseMode.MARKDOWN)
        return
    
    brand_name = context.args[0]
    flavor_name = " ".join(context.args[1:])
    
    if delete_flavor(brand_name, flavor_name):
        await update.message.reply_text(
            f"✅ Аромат '{flavor_name}' удалён из '{brand_name}'.",
            parse_mode=ParseMode.MARKDOWN
        )
    else:
        await update.message.reply_text(
            f"❌ Аромат не найден или неверное название бренда.",
            parse_mode=ParseMode.MARKDOWN
        )

# ========== ГЛАВНАЯ ФУНКЦИЯ ==========
async def main():
    """Запуск бота"""
    logger.info("🚀 Запуск бота...")
    
    # Инициализируем БД
    init_db()
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("matrix", show_matrix))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CommandHandler("stats", show_stats))
    application.add_handler(CommandHandler("add_brand", add_brand_command))
    application.add_handler(CommandHandler("add_flavor", add_flavor_command))
    application.add_handler(CommandHandler("delete_brand", delete_brand_command))
    application.add_handler(CommandHandler("delete_flavor", delete_flavor_command))
    
    # Обработчик обычных сообщений (поиск)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # Запускаем бота
    await application.run_polling()

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())