import logging
from telegram import InlineQueryResultArticle, InputTextMessageContent, Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, InlineQueryHandler, CallbackQueryHandler, ContextTypes, CommandHandler, MessageHandler, filters
import uuid

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = "7903564871:AAEzQVVPer0ueGH0C05LtcIGQvNq77p786Y"

class TicTacToeGame:
    def __init__(self, first_player_id: str, first_player_name: str):
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.game_id = str(uuid.uuid4())[:8]
        self.players = {
            'X': {
                'id': first_player_id,
                'name': first_player_name
            },
            'O': None  # Будет установлен при первом ходе
        }
        self.message_id = None  # ID сообщения с игрой
    
    def set_message_id(self, message_id: int):
        """Устанавливает ID сообщения с игрой"""
        self.message_id = message_id
    
    def set_second_player(self, player_id: str, player_name: str):
        """Устанавливаем второго игрока (нолики)"""
        if self.players['O'] is None:
            self.players['O'] = {
                'id': player_id,
                'name': player_name
            }
    
    def get_current_player_info(self):
        """Получаем информацию о текущем игроке"""
        return self.players[self.current_player]
    
    def can_player_move(self, player_id: str) -> bool:
        """Проверяет, может ли игрок сделать ход"""
        # Если нолики еще не установлены и это не крестики
        if self.players['O'] is None and player_id != self.players['X']['id']:
            return True
        # Проверяем, совпадает ли ID игрока с текущим ходом
        current_player = self.get_current_player_info()
        return current_player and player_id == current_player['id']
    
    def make_move(self, row: int, col: int, player_id: str, player_name: str) -> bool:
        """Делает ход, возвращает True если ход успешен"""
        if self.board[row][col] != ' ':
            return False
        
        # Если нолики еще не установлены и это не крестики
        if self.players['O'] is None and player_id != self.players['X']['id']:
            self.set_second_player(player_id, player_name)
        
        # Проверяем, может ли игрок сделать ход
        if not self.can_player_move(player_id):
            return False
        
        # Делаем ход
        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        return True
    
    def check_winner(self) -> str:
        """Проверяет победителя"""
        # Проверка строк
        for row in self.board:
            if row[0] == row[1] == row[2] != ' ':
                return row[0]
        
        # Проверка столбцов
        for col in range(3):
            if self.board[0][col] == self.board[1][col] == self.board[2][col] != ' ':
                return self.board[0][col]
        
        # Проверка диагоналей
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != ' ':
            return self.board[0][0]
        if self.board[0][2] == self.board[1][1] == self.board[2][0] != ' ':
            return self.board[0][2]
        
        # Проверка на ничью
        if all(self.board[i][j] != ' ' for i in range(3) for j in range(3)):
            return 'Draw'
        
        return None
    
    def get_board_display(self) -> str:
        """Возвращает текстовое представление доски"""
        board_str = "🎮 Крестики-нолики 🎮\n\n"
        
        for i, row in enumerate(self.board):
            line = ""
            for j, cell in enumerate(row):
                if cell == ' ':
                    line += "⬜️"
                elif cell == 'X':
                    line += "❌"
                else:
                    line += "⭕️"
            board_str += line + "\n"
        
        board_str += f"\nИгроки:\n"
        board_str += f"❌ - {self.players['X']['name']}\n"
        if self.players['O']:
            board_str += f"⭕ - {self.players['O']['name']}\n"
        else:
            board_str += f"⭕ - ожидает игрока\n"
        
        current_player = self.get_current_player_info()
        if current_player:
            board_str += f"\nСейчас ходит: {current_player['name']}"
        else:
            board_str += f"\nХод: {'❌' if self.current_player == 'X' else '⭕'}"
        
        board_str += f"\n\nID игры: {self.game_id}"
        board_str += f"\nЧтобы обновить игру, используйте /refresh_{self.game_id}"
        
        return board_str
    
    def get_keyboard(self) -> InlineKeyboardMarkup:
        """Возвращает клавиатуру для игры"""
        keyboard = []
        for i in range(3):
            row = []
            for j in range(3):
                callback_data = f"tictactoe_{self.game_id}_{i}_{j}"
                if self.board[i][j] == ' ':
                    row.append(InlineKeyboardButton("⬜", callback_data=callback_data))
                elif self.board[i][j] == 'X':
                    row.append(InlineKeyboardButton("❌", callback_data="already_placed"))
                else:
                    row.append(InlineKeyboardButton("⭕", callback_data="already_placed"))
            keyboard.append(row)
        
        # Кнопка для обновления доски
        keyboard.append([InlineKeyboardButton("🔄 Обновить", callback_data=f"refresh_t_{self.game_id}")])
        
        # Кнопка для создания новой игры
        keyboard.append([InlineKeyboardButton("🆕 Новая игра", callback_data="new_tictactoe")])
        
        return InlineKeyboardMarkup(keyboard)

class CheckersGame:
    def __init__(self, first_player_id: str, first_player_name: str):
        self.board = self.create_initial_board()
        self.current_player = 'W'  # W - синие, B - оранжевые
        self.game_id = str(uuid.uuid4())[:8]
        self.selected_piece = None  # (row, col) выбранной шашки
        self.players = {
            'W': {
                'id': first_player_id,
                'name': first_player_name
            },
            'B': None  # Будет установлен при первом ходе
        }
        self.must_capture = False  # Обязательное взятие
        self.last_capture_pos = None  # Позиция последнего взятия для продолжения хода
        self.message_id = None  # ID сообщения с игрой
    
    def set_message_id(self, message_id: int):
        """Устанавливает ID сообщения с игрой"""
        self.message_id = message_id
    
    def create_initial_board(self):
        """Создает начальную расстановку шашек"""
        board = [[' ' for _ in range(8)] for _ in range(8)]
        
        # Расставляем синие шашки (вверху)
        for row in range(3):
            for col in range(8):
                if (row + col) % 2 == 1:
                    board[row][col] = 'w'  # Синяя простая шашка
        
        # Расставляем оранжевые шашки (внизу)
        for row in range(5, 8):
            for col in range(8):
                if (row + col) % 2 == 1:
                    board[row][col] = 'b'  # Оранжевая простая шашка
        
        return board
    
    def set_second_player(self, player_id: str, player_name: str):
        """Устанавливаем второго игрока (оранжевые)"""
        if self.players['B'] is None:
            self.players['B'] = {
                'id': player_id,
                'name': player_name
            }
    
    def get_current_player_info(self):
        """Получаем информацию о текущем игроке"""
        return self.players[self.current_player]
    
    def can_player_move(self, player_id: str) -> bool:
        """Проверяет, может ли игрок сделать ход"""
        # Если оранжевые еще не установлены и это не синие
        if self.players['B'] is None and player_id != self.players['W']['id']:
            return True
        # Проверяем, совпадает ли ID игрока с текущим ходом
        current_player = self.get_current_player_info()
        return current_player and player_id == current_player['id']
    
    def get_valid_moves(self, row: int, col: int):
        """Получает все возможные ходы для шашки"""
        piece = self.board[row][col]
        moves = []
        captures = []
        
        # Определяем направление движения
        if piece.lower() == 'w':  # Синие двигаются вниз
            directions = [(1, -1), (1, 1)]
        elif piece.lower() == 'b':  # Оранжевые двигаются вверх
            directions = [(-1, -1), (-1, 1)]
        else:  # Дамка может двигаться в любом направлении
            directions = [(1, -1), (1, 1), (-1, -1), (-1, 1)]
        
        # Проверяем простые ходы
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 8 and 0 <= new_col < 8:
                if self.board[new_row][new_col] == ' ':
                    if not self.must_capture:
                        moves.append((new_row, new_col, False))
        
        # Проверяем взятия
        for dr, dc in directions:
            new_row, new_col = row + 2*dr, col + 2*dc
            jump_row, jump_col = row + dr, col + dc
            
            if (0 <= new_row < 8 and 0 <= new_col < 8 and 
                self.board[jump_row][jump_col] != ' ' and 
                self.board[jump_row][jump_col].lower() != piece.lower() and 
                self.board[new_row][new_col] == ' '):
                captures.append((new_row, new_col, True))
        
        return captures if captures else moves
    
    def has_any_captures(self, player: str):
        """Проверяет, есть ли у игрока обязательные взятия"""
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece != ' ' and piece.lower() == player.lower():
                    moves = self.get_valid_moves(row, col)
                    for move in moves:
                        if move[2]:  # Если это взятие
                            return True
        return False
    
    def make_move(self, from_row: int, from_col: int, to_row: int, to_col: int, 
                  player_id: str, player_name: str) -> tuple:
        """Делает ход, возвращает (успех, сообщение)"""
        # Если оранжевые еще не установлены и это не синие
        if self.players['B'] is None and player_id != self.players['W']['id']:
            self.set_second_player(player_id, player_name)
        
        # Проверяем, может ли игрок сделать ход
        if not self.can_player_move(player_id):
            return False, "Не ваш ход! Дождитесь своей очереди! ⏳"
        
        piece = self.board[from_row][from_col]
        if piece == ' ':
            return False, "Здесь нет шашки! ❌"
        
        # Проверяем цвет шашки
        if (self.current_player == 'W' and piece.lower() != 'w') or \
           (self.current_player == 'B' and piece.lower() != 'b'):
            return False, "Это не ваша шашка! ❌"
        
        # Получаем возможные ходы
        valid_moves = self.get_valid_moves(from_row, from_col)
        
        # Проверяем обязательное взятие
        if self.must_capture and self.last_capture_pos != (from_row, from_col):
            return False, "Вы должны продолжить взятие этой же шашкой! ⚠️"
        
        # Проверяем, является ли ход допустимым
        move_found = False
        is_capture = False
        for move in valid_moves:
            if move[0] == to_row and move[1] == to_col:
                move_found = True
                is_capture = move[2]
                break
        
        if not move_found:
            return False, "Недопустимый ход! ❌"
        
        # Выполняем ход
        self.board[to_row][to_col] = self.board[from_row][from_col]
        self.board[from_row][from_col] = ' '
        
        # Если это взятие, удаляем шашку противника
        if is_capture:
            captured_row = (from_row + to_row) // 2
            captured_col = (from_col + to_col) // 2
            self.board[captured_row][captured_col] = ' '
            
            # Проверяем, может ли эта шашка продолжать брать
            further_captures = self.get_valid_moves(to_row, to_col)
            has_further_captures = any(move[2] for move in further_captures)
            
            if has_further_captures:
                self.must_capture = True
                self.last_capture_pos = (to_row, to_col)
                return True, "Продолжайте взятие! ➡️"
        
        # Превращение в дамку
        if self.board[to_row][to_col] == 'w' and to_row == 7:
            self.board[to_row][to_col] = 'W'  # Синяя дамка
        elif self.board[to_row][to_col] == 'b' and to_row == 0:
            self.board[to_row][to_col] = 'B'  # Оранжевая дамка
        
        # Сбрасываем флаги взятия и переключаем игрока
        self.must_capture = False
        self.last_capture_pos = None
        self.selected_piece = None
        self.current_player = 'B' if self.current_player == 'W' else 'W'
        
        return True, "Ход выполнен! ✅"
    
    def check_winner(self) -> str:
        """Проверяет победителя"""
        blue_pieces = 0
        orange_pieces = 0
        blue_has_moves = False
        orange_has_moves = False
        
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece != ' ':
                    if piece.lower() == 'w':
                        blue_pieces += 1
                        if not blue_has_moves:
                            moves = self.get_valid_moves(row, col)
                            if moves:
                                blue_has_moves = True
                    elif piece.lower() == 'b':
                        orange_pieces += 1
                        if not orange_has_moves:
                            moves = self.get_valid_moves(row, col)
                            if moves:
                                orange_has_moves = True
        
        if blue_pieces == 0 or not blue_has_moves:
            return 'B'  # Победили оранжевые
        elif orange_pieces == 0 or not orange_has_moves:
            return 'W'  # Победили синие
        
        return None
    
    def get_board_display(self) -> str:
        """Возвращает текстовое представление доски"""
        board_str = "🎮 Шашки 🎮\n\n"
        
        # Отображаем буквы столбцов
        board_str += "  A B C D E F G H\n"
        
        for i, row in enumerate(self.board):
            line = f"{8-i} "  # Номер строки
            for j, cell in enumerate(row):
                # Все клетки черные
                background = "⬛"
                
                if cell == ' ':
                    line += background
                elif cell == 'w':
                    line += "🔵"  # Синяя шашка
                elif cell == 'b':
                    line += "🟠"  # Оранжевая шашка
                elif cell == 'W':
                    line += "🔷"  # Синяя дамка
                elif cell == 'B':
                    line += "🧡"  # Оранжевая дамка
            board_str += line + f" {8-i}\n"
        
        # Отображаем буквы столбцов снизу
        board_str += "  A B C D E F G H\n"
        
        board_str += f"\nИгроки:\n"
        board_str += f"🔵 Синие - {self.players['W']['name']}\n"
        if self.players['B']:
            board_str += f"🟠 Оранжевые - {self.players['B']['name']}\n"
        else:
            board_str += f"🟠 Оранжевые - ожидает игрока\n"
        
        current_player = self.get_current_player_info()
        if current_player:
            player_color = "🔵 Синие" if self.current_player == 'W' else "🟠 Оранжевые"
            board_str += f"\nСейчас ходит: {current_player['name']} ({player_color})"
            
            if self.must_capture:
                board_str += "\n⚠️ ОБЯЗАТЕЛЬНОЕ ВЗЯТИЕ! Продолжайте брать шашки."
        
        board_str += f"\n\nID игры: {self.game_id}"
        board_str += f"\nЧтобы обновить игру, используйте /refresh_{self.game_id}"
        
        return board_str
    
    def get_keyboard(self) -> InlineKeyboardMarkup:
        """Возвращает клавиатуру для игры в шашки"""
        keyboard = []
        
        # Создаем кнопки для доски 8x8
        for i in range(8):
            row = []
            for j in range(8):
                # Только черные клетки активны (все клетки теперь черные)
                if (i + j) % 2 == 1:
                    piece = self.board[i][j]
                    if piece == ' ':
                        text = "⬛"
                    elif piece == 'w':
                        text = "🔵"
                    elif piece == 'b':
                        text = "🟠"
                    elif piece == 'W':
                        text = "🔷"
                    elif piece == 'B':
                        text = "🧡"
                    
                    callback_data = f"checkers_{self.game_id}_{i}_{j}"
                    row.append(InlineKeyboardButton(text, callback_data=callback_data))
                else:
                    # Белые клетки неактивны (теперь тоже черные)
                    row.append(InlineKeyboardButton("⬛", callback_data="invalid_move"))
            keyboard.append(row)
        
        # Кнопка для обновления доски
        keyboard.append([InlineKeyboardButton("🔄 Обновить", callback_data=f"refresh_c_{self.game_id}")])
        
        # Кнопка отмены выбора (если есть выбранная шашка)
        if self.selected_piece:
            keyboard.append([InlineKeyboardButton("❌ Отменить выбор", callback_data=f"cancel_{self.game_id}")])
        
        # Кнопка для создания новой игры
        keyboard.append([InlineKeyboardButton("🆕 Новая игра", callback_data="new_checkers")])
        
        return InlineKeyboardMarkup(keyboard)

# Хранилище активных игр
active_games = {}
checkers_games = {}

async def inline_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик inline запросов"""
    query = update.inline_query.query.lower().strip()
    user_id = str(update.inline_query.from_user.id)
    user_name = update.inline_query.from_user.first_name or "Игрок"
    
    results = []
    
    # Крестики-нолики для запроса "Паша"
    if "паша" in query or not query:
        game = TicTacToeGame(first_player_id=user_id, first_player_name=user_name)
        active_games[game.game_id] = game
        
        results.append(
            InlineQueryResultArticle(
                id=str(uuid.uuid4()),
                title="🎮 Крестики-нолики с Пашей",
                description="Сыграть в крестики-нолики с другом",
                input_message_content=InputTextMessageContent(
                    game.get_board_display()
                ),
                reply_markup=game.get_keyboard(),
                thumbnail_url="https://cdn-icons-png.flaticon.com/512/4333/4333609.png"
            )
        )
    
    # Шашки
    if "шашки" in query or not query:
        game = CheckersGame(first_player_id=user_id, first_player_name=user_name)
        checkers_games[game.game_id] = game
        
        results.append(
            InlineQueryResultArticle(
                id=str(uuid.uuid4()),
                title="🎮 Шашки",
                description="Сыграть в шашки с другом",
                input_message_content=InputTextMessageContent(
                    game.get_board_display()
                ),
                reply_markup=game.get_keyboard(),
                thumbnail_url="https://cdn-icons-png.flaticon.com/512/2694/2694674.png"
            )
        )
    
    # Обычные сообщения для других запросов
    if "привет" in query or not query:
        results.append(
            InlineQueryResultArticle(
                id=str(uuid.uuid4()),
                title="Привет 👋",
                description="Отправить приветственное сообщение",
                input_message_content=InputTextMessageContent("Привет! Рад вас видеть! 😊"),
                thumbnail_url="https://cdn-icons-png.flaticon.com/512/929/929493.png"
            )
        )
    
    if "рыжие коти" in query or "рыжий кот" in query or "рыжие коты" in query or not query:
        results.append(
            InlineQueryResultArticle(
                id=str(uuid.uuid4()),
                title="Рыжие коти 🐱",
                description="Милейшие рыжие котики",
                input_message_content=InputTextMessageContent(
                    "Рыжие котики - самые милые создания! 🐈\n\nОни приносят радость и тепло в каждый дом! ❤️"
                ),
                thumbnail_url="https://cdn-icons-png.flaticon.com/512/616/616408.png"
            )
        )
    
    if results:
        await update.inline_query.answer(results, cache_time=1)

async def safe_edit_message(query, text: str, reply_markup: InlineKeyboardMarkup = None):
    """Безопасное обновление сообщения с обработкой ошибки 'Message is not modified'"""
    try:
        await query.edit_message_text(
            text=text,
            reply_markup=reply_markup
        )
    except Exception as e:
        if "Message is not modified" in str(e):
            # Игнорируем эту ошибку - это нормально
            pass
        else:
            # Другие ошибки логируем
            logger.error(f"Error editing message: {e}")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    user_id = str(query.from_user.id)
    user_name = query.from_user.first_name or "Игрок"
    
    await query.answer()  # Всегда отвечаем на callback
    
    data = query.data
    
    if data == "already_placed" or data == "invalid_move":
        await query.answer("Недопустимый ход! ❌", show_alert=False)
        return
    
    if data == "new_tictactoe":
        # Создание новой игры в крестики-нолики
        game = TicTacToeGame(first_player_id=user_id, first_player_name=user_name)
        active_games[game.game_id] = game
        await safe_edit_message(
            query,
            game.get_board_display(),
            game.get_keyboard()
        )
        return
    
    if data == "new_checkers":
        # Создание новой игры в шашки
        game = CheckersGame(first_player_id=user_id, first_player_name=user_name)
        checkers_games[game.game_id] = game
        await safe_edit_message(
            query,
            game.get_board_display(),
            game.get_keyboard()
        )
        return
    
    if data.startswith("tictactoe_"):
        # Обработка хода в крестики-нолики
        parts = data.split("_")
        game_id = parts[1]
        row, col = int(parts[2]), int(parts[3])
        
        if game_id in active_games:
            game = active_games[game_id]
            
            # Пытаемся сделать ход
            if game.make_move(row, col, user_id, user_name):
                winner = game.check_winner()
                
                if winner:
                    if winner == 'Draw':
                        message = "🎮 Игра окончена! Ничья! 🤝\n\n"
                        message += f"Игроки:\n❌ - {game.players['X']['name']}\n⭕ - {game.players['O']['name']}"
                    else:
                        winner_symbol = '❌' if winner == 'X' else '⭕'
                        winner_info = game.players[winner]
                        message = f"🎮 Игра окончена! Победил {winner_symbol}! 🏆\n\n"
                        message += f"Победитель: {winner_info['name']}\n"
                        message += f"❌ - {game.players['X']['name']}\n⭕ - {game.players['O']['name']}"
                    
                    # Удаляем игру из активных
                    del active_games[game_id]
                    await safe_edit_message(query, message, None)
                else:
                    # Обновляем доску
                    await safe_edit_message(
                        query, 
                        game.get_board_display(),
                        game.get_keyboard()
                    )
            else:
                # Если ход не удался, сообщаем почему
                current_player = game.get_current_player_info()
                if current_player:
                    await query.answer(f"Сейчас ходит: {current_player['name']}! ⏳", show_alert=True)
                else:
                    await query.answer("Не ваш ход! Дождитесь своей очереди! ⏳", show_alert=True)
    
    elif data.startswith("checkers_"):
        # Обработка хода в шашки
        parts = data.split("_")
        game_id = parts[1]
        row, col = int(parts[2]), int(parts[3])
        
        if game_id in checkers_games:
            game = checkers_games[game_id]
            
            if game.selected_piece is None:
                # Выбор шашки для хода
                piece = game.board[row][col]
                if piece != ' ':
                    # Проверяем цвет шашки
                    if (game.current_player == 'W' and piece.lower() == 'w') or \
                       (game.current_player == 'B' and piece.lower() == 'b'):
                        game.selected_piece = (row, col)
                        await safe_edit_message(
                            query,
                            game.get_board_display() + f"\n\nВыбрана шашка на позиции {chr(65+col)}{8-row}",
                            game.get_keyboard()
                        )
                    else:
                        await query.answer("Это не ваша шашка! ❌", show_alert=True)
                else:
                    await query.answer("Здесь нет шашки! ❌", show_alert=True)
            else:
                # Ход выбранной шашкой
                from_row, from_col = game.selected_piece
                success, message = game.make_move(from_row, from_col, row, col, user_id, user_name)
                
                if success:
                    winner = game.check_winner()
                    if winner:
                        if winner == 'W':
                            winner_info = game.players['W']
                            message = f"🎮 Игра окончена! Победили 🔵 Синие! 🏆\n\n"
                            message += f"Победитель: {winner_info['name']}\n"
                            message += f"🔵 Синие - {game.players['W']['name']}\n"
                            message += f"🟠 Оранжевые - {game.players['B']['name']}"
                        else:
                            winner_info = game.players['B']
                            message = f"🎮 Игра окончена! Победили 🟠 Оранжевые! 🏆\n\n"
                            message += f"Победитель: {winner_info['name']}\n"
                            message += f"🔵 Синие - {game.players['W']['name']}\n"
                            message += f"🟠 Оранжевые - {game.players['B']['name']}"
                        
                        del checkers_games[game_id]
                        await safe_edit_message(query, message, None)
                    else:
                        await safe_edit_message(
                            query,
                            game.get_board_display(),
                            game.get_keyboard()
                        )
                else:
                    await query.answer(message, show_alert=True)
    
    elif data.startswith("cancel_"):
        # Отмена выбора шашки
        game_id = data.split("_")[1]
        if game_id in checkers_games:
            game = checkers_games[game_id]
            game.selected_piece = None
            await safe_edit_message(
                query,
                game.get_board_display(),
                game.get_keyboard()
            )
    
    elif data.startswith("refresh_"):
        # Обновление доски
        parts = data.split("_")
        game_type = parts[1]  # 't' для крестиков-ноликов, 'c' для шашек
        game_id = parts[2]
        
        if game_type == 't' and game_id in active_games:
            game = active_games[game_id]
            await safe_edit_message(
                query,
                game.get_board_display(),
                game.get_keyboard()
            )
        elif game_type == 'c' and game_id in checkers_games:
            game = checkers_games[game_id]
            await safe_edit_message(
                query,
                game.get_board_display(),
                game.get_keyboard()
            )
        else:
            await query.answer("Игра не найдена или завершена!", show_alert=True)

async def refresh_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /refresh для восстановления игры"""
    user_id = str(update.message.from_user.id)
    command_text = update.message.text
    
    if command_text.startswith('/refresh_'):
        game_id = command_text[9:]  # Получаем ID игры после /refresh_
        
        # Ищем игру в крестиках-ноликах
        if game_id in active_games:
            game = active_games[game_id]
            await update.message.reply_text(
                game.get_board_display(),
                reply_markup=game.get_keyboard()
            )
            return
        
        # Ищем игру в шашках
        if game_id in checkers_games:
            game = checkers_games[game_id]
            await update.message.reply_text(
                game.get_board_display(),
                reply_markup=game.get_keyboard()
            )
            return
        
        # Если игра не найдена
        await update.message.reply_text("❌ Игра не найдена! Возможно, она уже завершена.")

async def mygames_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показывает активные игры пользователя"""
    user_id = str(update.message.from_user.id)
    
    user_tictactoe_games = []
    user_checkers_games = []
    
    # Ищем игры в крестиках-ноликах
    for game_id, game in active_games.items():
        if (game.players['X']['id'] == user_id or 
            (game.players['O'] and game.players['O']['id'] == user_id)):
            user_tictactoe_games.append(game)
    
    # Ищем игры в шашках
    for game_id, game in checkers_games.items():
        if (game.players['W']['id'] == user_id or 
            (game.players['B'] and game.players['B']['id'] == user_id)):
            user_checkers_games.append(game)
    
    if not user_tictactoe_games and not user_checkers_games:
        await update.message.reply_text("🎮 У вас нет активных игр.")
        return
    
    message = "🎮 Ваши активные игры:\n\n"
    
    if user_tictactoe_games:
        message += "❌ Крестики-нолики:\n"
        for game in user_tictactoe_games:
            current_player = game.get_current_player_info()
            if current_player and current_player['id'] == user_id:
                status = "📍 Ваш ход"
            else:
                status = "⏳ Ожидание"
            message += f"- ID: {game.game_id} {status}\n"
        message += "\n"
    
    if user_checkers_games:
        message += "🔵 Шашки:\n"
        for game in user_checkers_games:
            current_player = game.get_current_player_info()
            if current_player and current_player['id'] == user_id:
                status = "📍 Ваш ход"
            else:
                status = "⏳ Ожидание"
            message += f"- ID: {game.game_id} {status}\n"
    
    message += "\nЧтобы восстановить игру, используйте /refresh_ID_игры"
    await update.message.reply_text(message)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    await update.message.reply_text(
        "🎮 Добро пожаловать в игрового бота!\n\n"
        "Доступные команды:\n"
        "• Напишите @ваш_бот паша - для крестиков-ноликов\n"
        "• Напишите @ваш_бот шашки - для игры в шашки\n"
        "• /mygames - показать ваши активные игры\n"
        "• /refresh_ID - восстановить игру по ID\n"
        "• /start - показать это сообщение"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    await update.message.reply_text(
        "🎮 Помощь по игровому боту:\n\n"
        "Как начать игру:\n"
        "1. В любом чате напишите @ваш_бот паша - для крестиков-ноликов\n"
        "2. Или напишите @ваш_бот шашки - для игры в шашки\n\n"
        "Если кнопки перестали работать:\n"
        "• Используйте /mygames чтобы увидеть ваши активные игры\n"
        "• Используйте /refresh_ID_игры чтобы восстановить игру\n\n"
        "Правила шашек:\n"
        "• 🔵 Синие ходят первыми (вниз)\n"
        "• 🟠 Оранжевые ходят вторыми (вверх)\n"
        "• Обязательное взятие реализовано\n"
        "• Шашки превращаются в дамки на последней линии"
    )

def main() -> None:
    """Запуск бота"""
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(InlineQueryHandler(inline_query))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("mygames", mygames_command))
    application.add_handler(MessageHandler(filters.TEXT & filters.COMMAND, refresh_command))
    
    print("Бот с играми запущен!")
    print("Доступные игры:")
    print("- Крестики-нолики: напишите @your_bot_username паша")
    print("- Шашки: напишите @your_bot_username шашки")
    print("\nЕсли кнопки перестали работать, используйте:")
    print("- /mygames - посмотреть ваши игры")
    print("- /refresh_ID - восстановить игру")
    print("\nОсобенности шашек:")
    print("- Первый игрок (создатель игры) играет за 🔵 синие")
    print("- Второй игрок автоматически становится 🟠 оранжевыми")
    print("- Игроки ходят строго по очереди")
    print("- Обязательное взятие реализовано")
    print("- Автоматическое превращение в дамку")
    print("- Доска полностью черная для лучшей видимости")
    print("- Цвета: 🔵 Синие vs 🟠 Оранжевые")
    
    application.run_polling()

if __name__ == "__main__":
    main()