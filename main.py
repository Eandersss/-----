import tkinter as tk
from game import Game
from renderer import Renderer

class App:
    def __init__(self, root):
        self.root = root
        root.title('Шашки — партия за одним столом')
        root.geometry('1120x800')
        root.minsize(860, 680)
        root.configure(bg=Renderer.BG)
        self.canvas = tk.Canvas(root, bg=Renderer.BG, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        self.game = Game()
        self.renderer = Renderer(self.canvas, self.game)
        self.canvas.bind('<Configure>', self.redraw)
        self.canvas.bind('<Button-1>', self.click)
        root.bind('<Escape>', self.escape)
        root.bind('<space>', self.escape)
        self.canvas.after(40, self.redraw)

    def redraw(self, event=None):
        self.renderer.redraw(event)

    def click(self, event):
        x, y = (event.x, event.y)
        action = self.renderer.hit_button(x, y)
        if action:
            self.action(action)
            return
        if self.game.state != 'game':
            return
        bx, by, size = self.renderer.board_geometry()
        if not (bx <= x < bx + size * 8 and by <= y < by + size * 8):
            return
        c, r = (int((x - bx) / size), int((y - by) / size))
        if (r, c) in self.game.targets:
            self.game.move_piece(r, c)
            self.redraw()
            return
        if self.game.chain_piece:
            return
        piece = self.game.board[r][c]
        if piece and piece[0] == self.game.turn:
            moves = self.game.legal_moves(r, c)
            if moves:
                self.game.selected, self.game.targets = ((r, c), moves)
            else:
                self.game.selected, self.game.targets = (None, {})
        else:
            self.game.selected, self.game.targets = (None, {})
        self.redraw()

    def action(self, name):
        if name == 'play':
            self.game.new_game()
        elif name == 'continue':
            self.game.state = 'game'
        elif name == 'pause':
            self.game.paused_from = 'finished' if self.game.state == 'finished' else 'game'
            self.game.state = 'pause'
        elif name == 'resume':
            self.game.state = self.game.paused_from
        elif name == 'new':
            self.game.new_game()
        elif name == 'undo' and self.game.history:
            if self.game.state == 'finished' and self.game.winner:
                self.game.wins[self.game.winner] -= 1
            self.game.board, self.game.turn = self.game.history.pop()
            self.game.selected = None
            self.game.targets = {}
            self.game.chain_piece = None
            self.game.winner = None
            self.game.state = 'game'
        elif name == 'home':
            if self.game.state == 'finished':
                self.game.has_game = False
            self.game.state = 'home'
        elif name == 'quit':
            self.root.destroy()
            return
        self.redraw()

    def escape(self, _event=None):
        if self.game.state == 'game':
            self.action('pause')
        elif self.game.state == 'pause':
            self.action('resume')

if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
