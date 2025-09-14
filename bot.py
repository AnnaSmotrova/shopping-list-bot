from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import sqlite3
import logging
import os

# Настройка логов
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
TOKEN = "Токен"
ADMIN_ID = 123456879
ALLOWED_USERS = {ADMIN_ID, 1111}

# Меню с категориями и ингредиентами
MENU = {
    'soups': {
        'name': '🍜 Супы',
        'items': {
            'borshch': {
                'name': 'Борщ',
                'ingredients': 'Свекла, капуста, картофель, мясо, сметана, лук, морковь, томатная паста'
            },
            'solyanka': {
                'name': 'Солянка',
                'ingredients': 'Капуста, картофель, морковь, лук, мясо, соленые огурцы, оливки, сметана'
            },
            'kremsoup': {
                'name': 'Сырный крем-суп',
                'ingredients': 'Сыр плавленый, картофель, сливки, лук, чеснок, сухарики, зелень'
            },
            'laphsa': {
                'name': 'Куриный суп',
                'ingredients': 'Курица, лапша, морковь, лук, зелень, соль, перец'
            },
        }
    },
    'main': {
        'name': '🍛 Основные блюда',
        'items': {
            'beef_stroganoff': {
                'name': 'Бефстроганов',
                'ingredients': 'Говядина, грибы, лук, сметана, мука, масло растительное, специи'
            },
            'bolonez': {
                'name': 'Спагетти Болоньезе',
                'ingredients': 'Спагетти, фарш говяжий, томатная паста, лук, морковь, чеснок, базилик'
            },
            'sliv_pasta': {
                'name': 'Сливочная паста',
                'ingredients': 'Паста, сливки, сыр, грибы, лук, чеснок, прованские травы'
            },
            'vin_pasta': {
                'name': 'Паста с вином',
                'ingredients': 'Спагетти, фрикадельки, томатная паста, красное вино, лук, чеснок'
            },
            'rub_kotlet': {
                'name': 'Рубленые котлеты',
                'ingredients': 'Куриное филе, болгарский перец, лук, сыр, яйцо, панировочные сухари'
            },
            'myaso_fran': {
                'name': 'Мясо по-французски',
                'ingredients': 'Свинина, помидоры, лук, сыр, майонез, специи'
            },
            'zharkoye': {
                'name': 'Жаркое',
                'ingredients': 'Мясо, картофель, лук, морковь, чеснок, зелень, специи'
            },
            'kur_ch': {
                'name': 'Курица в соусе',
                'ingredients': 'Куриное филе, соевый соус, мед, чеснок, имбирь, растительное масло'
            },
            'rizotto': {
                'name': 'Ризотто',
                'ingredients': 'Рис арборио, куриный бульон, грибы, лук, сыр пармезан, белое вино'
            },
            'kungpao': {
                'name': 'Курица кунг-пао',
                'ingredients': 'Куриное филе, арахис, кабачки, болгарский перец, перец чили, соус соевый, фунчоза'
            },
            'funchoza': {
                'name': 'Фунчоза с морепродуктами',
                'ingredients': 'Фунчоза, кальмары, креветки, сливки, соевый соус, лук, морковь'
            },
            'otbiv': {
                'name': 'Отбивные',
                'ingredients': 'Свинина, яйцо, мука, соль, перец, растительное масло'
            },
        }
    },
    'salat': {
        'name': '🥗 Салаты',
        'items': {
            'kurkaif': {
                'name': 'Салат с курицей',
                'ingredients': 'Копченая курица, помидоры, яйца, сухарики, сыр, майонез, зелень'
            },
            'pomorg': {
                'name': 'Овощной салат',
                'ingredients': 'Помидоры, огурцы, лук красный, базилик, оливковое масло, лимонный сок'
            },
            'ogyrsal': {
                'name': 'Салат с капустой',
                'ingredients': 'Огурцы, пекинская капуста, лимонный сок, растительное масло, соль'
            },
            'krabovyi': {
                'name': 'Крабовый салат',
                'ingredients': 'Крабовые палочки, огурцы, яйца, кукуруза консервированная, майонез'
            },
            'lukoshko': {
                'name': 'Салат с грибами',
                'ingredients': 'Маринованные опята, картофель, лук, растительное масло, зелень'
            },
            'mandarins': {
                'name': 'Салат Мандарин',
                'ingredients': 'Морковь, куриное филе, грецкие орехи, яйца, майонез, чеснок'
            },
        }
    }
}

def init_db():
    """Инициализация базы данных"""
    try:
        if os.path.exists("shopping_list.db"):
            os.remove("shopping_list.db")

        with sqlite3.connect("shopping_list.db") as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS shopping_list (
                    user_id INTEGER NOT NULL,
                    dish TEXT NOT NULL,
                    dish_name TEXT NOT NULL,
                    ingredients TEXT NOT NULL,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, dish)
                )
            """)
            conn.commit()
    except Exception as e:
        logger.error(f"Ошибка при инициализации БД: {e}", exc_info=True)
        raise

def check_access(user_id: int) -> bool:
    """Проверяет, есть ли у пользователя доступ к боту"""
    return user_id in ALLOWED_USERS

async def access_denied(update: Update):
    """Отправляет сообщение о запрете доступа"""
    try:
        if update.message:
            await update.message.reply_text("⛔ У вас нет доступа к этому боту")
        elif update.callback_query:
            query = update.callback_query
            await query.answer("У вас нет доступа", show_alert=True)
    except Exception as e:
        logger.error(f"Ошибка в access_denied: {e}", exc_info=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Главное меню с категориями"""
    if not check_access(update.effective_user.id):
        await access_denied(update)
        return

    try:
        buttons = [
            [InlineKeyboardButton(category['name'], callback_data=f"category_{category_name}")]
            for category_name, category in MENU.items()
        ]
        buttons.append([InlineKeyboardButton("📝 Мой список покупок", callback_data='shopping_list')])

        if update.message:
            await update.message.reply_text(
                "Выберите категорию блюд:",
                reply_markup=InlineKeyboardMarkup(buttons)
            )
        elif update.callback_query:
            query = update.callback_query
            await query.answer()
            await query.edit_message_text(
                "Выберите категорию блюд:",
                reply_markup=InlineKeyboardMarkup(buttons)
            )
    except Exception as e:
        logger.error(f"Ошибка в start: {e}", exc_info=True)
        if update.message:
            await update.message.reply_text("❌ Произошла ошибка, попробуйте позже")

async def show_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает блюда в выбранной категории"""
    if not check_access(update.effective_user.id):
        await access_denied(update)
        return

    query = update.callback_query
    await query.answer()

    try:
        category_name = query.data.replace('category_', '')
        category = MENU.get(category_name)

        if not category:
            await query.edit_message_text("Категория не найдена")
            return

        buttons = []
        for item_name, item in category['items'].items():
            buttons.append([InlineKeyboardButton(item['name'], callback_data=f"item_{category_name}_{item_name}")])

        buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data='back_to_menu')])

        await query.edit_message_text(
            f"Выберите блюдо из категории {category['name']}:\n\n"
            "ℹ️ Нажмите на блюдо, чтобы увидеть список ингредиентов",
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    except Exception as e:
        logger.error(f"Ошибка в show_category: {e}", exc_info=True)
        await query.edit_message_text("❌ Произошла ошибка при загрузке категории")

async def show_item_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает ингредиенты блюда"""
    if not check_access(update.effective_user.id):
        await access_denied(update)
        return

    query = update.callback_query
    await query.answer()

    try:
        parts = query.data.split('_')
        if len(parts) < 3:
            logger.error(f"Неверный формат callback_data: {query.data}")
            await query.edit_message_text("❌ Ошибка: неверный формат данных")
            return

        category_name = parts[1]
        item_name = '_'.join(parts[2:])

        category = MENU.get(category_name)
        if not category:
            await query.edit_message_text("❌ Категория не найдена")
            return

        item = category.get('items', {}).get(item_name)
        if not item:
            await query.edit_message_text("❌ Блюдо не найдено")
            return

        message = (
            f"🍽 <b>{item['name']}</b>\n\n"
            f"📋 <b>Ингредиенты:</b>\n{item['ingredients']}\n\n"
            f"📝 Добавить в список покупок?"
        )

        await query.edit_message_text(
            message,
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ Добавить в список", callback_data=f"add_{category_name}_{item_name}")],
                [InlineKeyboardButton("⬅️ Назад к категории", callback_data=f"category_{category_name}")],
                [InlineKeyboardButton("⬅️ В меню", callback_data='back_to_menu')]
            ])
        )
    except Exception as e:
        logger.error(f"Ошибка при показе ингредиентов блюда: {e}", exc_info=True)
        await query.edit_message_text("❌ Произошла ошибка при загрузке информации о блюде")

async def add_to_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавление ингредиентов в список покупок"""
    if not check_access(update.effective_user.id):
        await access_denied(update)
        return

    query = update.callback_query
    await query.answer()

    try:
        parts = query.data.replace('add_', '').split('_')
        if len(parts) < 2:
            logger.error(f"Неверный формат callback_data: {query.data}")
            await query.edit_message_text("❌ Ошибка: неверный формат данных")
            return

        category_name = parts[0]
        item_name = '_'.join(parts[1:])

        category = MENU.get(category_name)
        if not category:
            await query.edit_message_text("❌ Категория не найдена")
            return

        item = category.get('items', {}).get(item_name)
        if not item:
            await query.edit_message_text("❌ Блюдо не найдено")
            return

        user_id = update.effective_user.id
        dish_id = f"{category_name}_{item_name}"

        with sqlite3.connect("shopping_list.db") as conn:
            conn.execute(
                "INSERT OR REPLACE INTO shopping_list (user_id, dish, dish_name, ingredients) VALUES (?, ?, ?, ?)",
                (user_id, dish_id, item['name'], item['ingredients'])
            )
            conn.commit()

        await query.edit_message_text(
            f"✅ Ингредиенты для {item['name']} добавлены в список покупок!\n"
            "Продолжить выбор или посмотреть список 📝",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(f"⬅️ Назад в {MENU[category_name]['name']}",
                                    callback_data=f"category_{category_name}")],
                [InlineKeyboardButton("📝 Список покупок", callback_data='shopping_list')]
            ])
        )
    except Exception as e:
        logger.error(f"Ошибка при добавлении в список: {e}", exc_info=True)
        await query.edit_message_text("❌ Произошла ошибка при добавлении в список")

async def show_shopping_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает список покупок пользователя"""
    if not check_access(update.effective_user.id):
        await access_denied(update)
        return

    query = update.callback_query
    await query.answer()

    try:
        user_id = update.effective_user.id

        with sqlite3.connect("shopping_list.db") as conn:
            cursor = conn.execute(
                "SELECT dish_name, ingredients FROM shopping_list WHERE user_id=?",
                (user_id,)
            )
            items = cursor.fetchall()

            if not items:
                await query.edit_message_text(
                    "📝 Ваш список покупок пуст",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("⬅️ В меню", callback_data='back_to_menu')]
                    ])
                )
                return

            # Собираем все ингредиенты в один список
            all_ingredients = []
            for dish_name, ingredients in items:
                all_ingredients.extend([ing.strip() for ing in ingredients.split(',')])

            # Удаляем дубликаты и сортируем
            unique_ingredients = sorted(set(all_ingredients))

            message = "📝 Ваш список покупок:\n\n"
            for i, ingredient in enumerate(unique_ingredients, 1):
                message += f"{i}. {ingredient}\n"

            message += f"\nВсего позиций: {len(unique_ingredients)}"

            buttons = [
                [InlineKeyboardButton("🗑️ Очистить список", callback_data='clear_list')],
                [InlineKeyboardButton("⬅️ В меню", callback_data='back_to_menu')]
            ]

            await query.edit_message_text(
                message,
                reply_markup=InlineKeyboardMarkup(buttons)
            )

    except Exception as e:
        logger.error(f"Ошибка при показе списка покупок: {e}", exc_info=True)
        await query.edit_message_text("❌ Произошла ошибка при загрузке списка покупок")

async def clear_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Очистка списка покупок"""
    if not check_access(update.effective_user.id):
        await access_denied(update)
        return

    query = update.callback_query
    await query.answer()

    try:
        user_id = update.effective_user.id

        with sqlite3.connect("shopping_list.db") as conn:
            conn.execute("DELETE FROM shopping_list WHERE user_id=?", (user_id,))
            conn.commit()

        await query.edit_message_text(
            "🗑️ Список покупок очищен",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ В меню", callback_data='back_to_menu')]
            ])
        )
    except Exception as e:
        logger.error(f"Ошибка при очистке списка: {e}", exc_info=True)
        await query.edit_message_text("❌ Произошла ошибка при очистке списка")

def main():
    try:
        init_db()
        application = Application.builder().token(TOKEN).build()

        application.add_handler(CommandHandler("start", start))
        application.add_handler(CallbackQueryHandler(show_category, pattern="^category_"))
        application.add_handler(CallbackQueryHandler(show_item_details, pattern="^item_"))
        application.add_handler(CallbackQueryHandler(add_to_list, pattern="^add_"))
        application.add_handler(CallbackQueryHandler(show_shopping_list, pattern="^shopping_list$"))
        application.add_handler(CallbackQueryHandler(clear_list, pattern="^clear_list$"))
        application.add_handler(CallbackQueryHandler(start, pattern="^back_to_menu$"))

        logger.info("Бот для списка покупок успешно запущен")
        application.run_polling()
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}", exc_info=True)

if __name__ == "__main__":
    main()