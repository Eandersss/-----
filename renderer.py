class Renderer:
    BG = '#171b1b'

    PANEL = '#242b29'

    INK = '#f3eadb'

    MUTED = '#b8b8aa'

    GOLD = '#dfb46f'

    LIGHT = '#e5d6b7'

    DARK = '#80634c'

    WOOD = '#b58b62'

    DISPLAY = 'Palatino Linotype'

    UI = 'Segoe UI'

    def __init__(self, canvas, game):
        self.canvas = canvas
        self.game = game

    def board_geometry(self):
        w, h = (max(1, self.canvas.winfo_width()), max(1, self.canvas.winfo_height()))
        size = min((w - 370) / 8, (h - 160) / 8, 80)
        size = max(40, size)
        total = size * 8
        bx = max(30, (w - total - 280) / 2)
        by = (h - total + 60) / 2
        return (bx, by, size)

    def button(self, x, y, w, h, label, action, primary=False):
        radius = min(14, h / 3)
        points = (x + radius, y, x + w - radius, y, x + w, y, x + w, y + radius, x + w, y + h - radius, x + w, y + h, x + w - radius, y + h, x + radius, y + h, x, y + h, x, y + h - radius, x, y + radius, x, y)
        self.canvas.create_polygon(points, smooth=True, splinesteps=24, fill=self.GOLD if primary else '#303735', outline='#c89a55' if primary else '#454c47', tags=('button', 'btn_' + action))
        color = '#292117' if primary else self.INK
        self.canvas.create_text(x + w / 2, y + h / 2, text=label, fill=color, font=(self.UI, 13, 'bold'), tags=('button', 'btn_' + action))

    def hit_button(self, x, y):
        current = self.canvas.find_overlapping(x, y, x, y)
        for item in reversed(current):
            tags = self.canvas.gettags(item)
            for tag in tags:
                if tag.startswith('btn_'):
                    return tag[4:]
        return None

    def draw_piece(self, x, y, size, side, king, selected=False, forced=False, muted=False):
        inset = size * 0.12
        x0, y0, x1, y1 = (x + inset, y + inset, x + size - inset, y + size - inset)
        fill = '#eee0c4' if side == 'white' else '#282b29'
        edge = '#c2a876' if side == 'white' else '#111413'
        if muted:
            fill = '#ad9878' if side == 'white' else '#51463b'
            edge = '#887457' if side == 'white' else '#44392f'
        if forced:
            self.canvas.create_oval(x0 - 4, y0 - 4, x1 + 4, y1 + 4, fill='#b88b48', outline='#f1cc82', width=2)
        self.canvas.create_oval(x0 + 2, y0 + 4, x1 + 2, y1 + 4, fill='#171818', outline='')
        self.canvas.create_oval(x0, y0, x1, y1, fill=fill, outline=edge, width=2)
        self.canvas.create_oval(x0 + 5, y0 + 5, x1 - 5, y1 - 5, outline='#b6a17d' if side == 'white' else '#585b55', width=1)
        if king:
            cx, cy = ((x0 + x1) / 2, (y0 + y1) / 2)
            radius = size * 0.2
            pts = []
            for i in range(10):
                import math
                a = -math.pi / 2 + i * math.pi / 5
                rad = radius if i % 2 == 0 else radius * 0.55
                pts.extend((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
            self.canvas.create_polygon(pts, fill=self.GOLD, outline='#9f723e', width=1)
        if selected:
            self.canvas.create_oval(x0 - 4, y0 - 4, x1 + 4, y1 + 4, outline=self.GOLD, width=3)

    def draw_board(self):
        bx, by, s = self.board_geometry()
        total = s * 8
        forced = set()
        if self.game.state == 'game':
            forced = {self.game.chain_piece} if self.game.chain_piece else set(self.game.all_captures(self.game.turn))
        self.canvas.create_rectangle(bx - 12, by - 12, bx + total + 12, by + total + 12, fill='#35291f', outline='#87603e', width=2)
        self.canvas.create_rectangle(bx - 7, by - 7, bx + total + 7, by + total + 7, fill=self.WOOD, outline='')
        for r in range(8):
            for c in range(8):
                x, y = (bx + c * s, by + r * s)
                dark = (r + c) % 2 == 1
                fill = self.DARK if dark else self.LIGHT
                self.canvas.create_rectangle(x, y, x + s, y + s, fill=fill, outline='')
                if dark and self.game.state in ('game', 'finished', 'pause'):
                    if (r, c) in self.game.targets:
                        self.canvas.create_oval(x + s * 0.32, y + s * 0.32, x + s * 0.68, y + s * 0.68, fill=self.GOLD, outline='#fff0c8', width=2)
                    if self.game.board[r][c]:
                        side, king = self.game.board[r][c]
                        self.draw_piece(x, y, s, side, king, (r, c) == self.game.selected, forced=(r, c) in forced, muted=bool(forced) and side == self.game.turn and ((r, c) not in forced))
        if self.game.chain_piece:
            self.canvas.create_text(bx + total / 2, by + total + 25, text='Продолжите взятие этой же шашкой', fill=self.GOLD, font=('Segoe UI', 10))

    def draw_panel(self):
        bx, by, s = self.board_geometry()
        x, w = (bx + s * 8 + 34, 246)
        self.canvas.create_text(x, by + 7, anchor='nw', text='Партия', fill=self.MUTED, font=(self.UI, 11))
        self.canvas.create_text(x, by + 29, anchor='nw', text='Ход за светлыми' if self.game.turn == 'white' else 'Ход за тёмными', fill=self.INK, font=(self.DISPLAY, 19, 'bold'))
        self.canvas.create_rectangle(x, by + 75, x + w, by + 76, fill='#454b45', outline='')
        self.canvas.create_text(x, by + 100, anchor='nw', text='На доске', fill=self.MUTED, font=(self.UI, 11))
        for idx, side in enumerate(('white', 'black')):
            yy = by + 130 + idx * 66
            if side == self.game.turn and self.game.state in ('game', 'finished'):
                self.canvas.create_oval(x, yy + 2, x + 24, yy + 26, fill=self.GOLD, outline='')
            else:
                self.canvas.create_oval(x, yy + 2, x + 24, yy + 26, fill='#eee0c4' if side == 'white' else '#282b29', outline='#a99c7e', width=1)
            count = len(self.game.pieces(side))
            self.canvas.create_text(x + 38, yy + 1, anchor='nw', text=self.game.player_name(side), fill=self.INK, font=('Segoe UI Semibold', 12))
            self.canvas.create_text(x + w, yy + 1, anchor='ne', text=f'{count} шашек', fill=self.MUTED, font=('Segoe UI', 11))
        if self.game.state == 'game' and self.game.all_captures(self.game.turn):
            self.canvas.create_text(x, by + 280, anchor='nw', text='Обязательное взятие', fill=self.GOLD, font=(self.UI, 12, 'bold'))
            self.canvas.create_text(x, by + 307, anchor='nw', width=w, text='Продолжите взятие этой шашкой.' if self.game.chain_piece else 'Выберите подсвеченную шашку.', fill=self.MUTED, font=('Segoe UI', 10))
        self.canvas.create_text(x, by + 355, anchor='nw', text='Победы за сеанс', fill=self.MUTED, font=(self.UI, 11))
        for idx, side in enumerate(('white', 'black')):
            yy = by + 385 + idx * 26
            self.canvas.create_text(x, yy, anchor='nw', text=self.game.player_name(side), fill=self.INK, font=(self.UI, 12))
            self.canvas.create_text(x + w, yy, anchor='ne', text=str(self.game.wins[side]), fill=self.GOLD, font=(self.UI, 12, 'bold'))

    def draw_toolbar(self):
        w = self.canvas.winfo_width()
        self.canvas.create_text(32, 38, anchor='w', text='Шашки', fill=self.INK, font=(self.DISPLAY, 23, 'bold'))
        self.button(w - 300, 16, 120, 44, 'Меню', 'pause')
        self.button(w - 166, 16, 142, 44, 'Ход назад', 'undo' if self.game.history else 'disabled')

    def draw_home(self):
        w, h = (self.canvas.winfo_width(), self.canvas.winfo_height())
        self.canvas.create_text(w / 2, h / 2 - 95, text='Шашки', fill=self.INK, font=(self.DISPLAY, 62, 'bold'))
        self.button(w / 2 - 130, h / 2 - 28, 260, 56, 'Начать партию', 'play', True)
        if self.game.has_game:
            self.button(w / 2 - 130, h / 2 + 44, 260, 48, 'Продолжить', 'continue')

    def draw_overlay(self):
        w, h = (self.canvas.winfo_width(), self.canvas.winfo_height())
        self.canvas.create_rectangle(0, 0, w, h, fill='#101313', stipple='gray50', outline='')
        cx, cy = (w / 2, h / 2)
        self.canvas.create_rectangle(cx - 220, cy - 207, cx + 220, cy + 207, fill=self.PANEL, outline='#cbbba5', width=2)
        if self.game.state == 'finished':
            title = f'Победа: {self.game.player_name(self.game.winner)}'
            sub = 'Партия завершена'
            self.button(cx - 130, cy + 75, 260, 48, 'Новая партия', 'new', True)
            self.button(cx - 130, cy + 135, 260, 42, 'В главное меню', 'home')
        else:
            title, sub = ('Пауза', 'Партия ждёт продолжения')
            self.button(cx - 130, cy + 28, 260, 48, 'Продолжить игру', 'resume', True)
            self.button(cx - 130, cy + 88, 260, 42, 'Заново', 'new')
            self.button(cx - 130, cy + 140, 260, 42, 'В главное меню', 'home')
        self.canvas.create_text(cx, cy - 135, text=title, fill=self.INK, font=(self.DISPLAY, 29, 'bold'))
        self.canvas.create_text(cx, cy - 91, text=sub, fill=self.MUTED, font=('Segoe UI', 11))
        self.canvas.create_text(cx, cy + 190, text='Esc — вернуться к партии', fill=self.MUTED, font=(self.UI, 9))

    def redraw(self, _event=None):
        if not hasattr(self, 'canvas'):
            return
        self.canvas.delete('all')
        if self.game.state == 'home':
            self.draw_home()
        else:
            self.draw_board()
            if self.game.state in ('game', 'finished'):
                self.draw_panel()
                if self.game.state == 'game':
                    self.draw_toolbar()
            if self.game.state in ('pause', 'finished'):
                self.draw_overlay()
