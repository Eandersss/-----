class Game:
    def __init__(self):
        self.wins = {'white': 0, 'black': 0}
        self.state = 'home'
        self.paused_from = 'game'
        self.winner = None
        self.new_game()
        self.state = 'home'
        self.has_game = False

    def new_game(self):
        self.history = []
        self.board = [[None for _ in range(8)] for _ in range(8)]
        for r in range(3):
            for c in range(8):
                if (r + c) % 2 == 1:
                    self.board[r][c] = ('black', False)
        for r in range(5, 8):
            for c in range(8):
                if (r + c) % 2 == 1:
                    self.board[r][c] = ('white', False)
        self.turn = 'white'
        self.selected = None
        self.targets = {}
        self.chain_piece = None
        self.winner = None
        self.has_game = True
        self.state = 'game'

    def player_name(self, side):
        return 'Светлые' if side == 'white' else 'Тёмные'

    def pieces(self, side):
        return [(r, c) for r in range(8) for c in range(8) if self.board[r][c] and self.board[r][c][0] == side]

    def captures_from(self, r, c):
        piece = self.board[r][c]
        if not piece:
            return {}
        side, king = piece
        found = {}
        if king:
            for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                rr, cc = (r + dr, c + dc)
                enemy = None
                while 0 <= rr < 8 and 0 <= cc < 8:
                    item = self.board[rr][cc]
                    if item:
                        if item[0] == side or enemy is not None:
                            break
                        enemy = (rr, cc)
                    elif enemy is not None:
                        found[rr, cc] = enemy
                    rr += dr
                    cc += dc
        else:
            for dr in (-1, 1):
                for dc in (-1, 1):
                    mr, mc, tr, tc = (r + dr, c + dc, r + 2 * dr, c + 2 * dc)
                    if 0 <= tr < 8 and 0 <= tc < 8 and self.board[mr][mc] and (self.board[mr][mc][0] != side) and (self.board[tr][tc] is None):
                        found[tr, tc] = (mr, mc)
        return found

    def all_captures(self, side):
        moves = {}
        for r, c in self.pieces(side):
            cap = self.captures_from(r, c)
            if cap:
                moves[r, c] = cap
        return moves

    def legal_moves(self, r, c):
        piece = self.board[r][c]
        if not piece or piece[0] != self.turn:
            return {}
        captures = self.captures_from(r, c)
        if captures:
            return captures
        if self.all_captures(self.turn):
            return {}
        side, king = piece
        steps = {}
        if king:
            for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                rr, cc = (r + dr, c + dc)
                while 0 <= rr < 8 and 0 <= cc < 8 and (self.board[rr][cc] is None):
                    steps[rr, cc] = None
                    rr += dr
                    cc += dc
        else:
            dr = -1 if side == 'white' else 1
            for dc in (-1, 1):
                rr, cc = (r + dr, c + dc)
                if 0 <= rr < 8 and 0 <= cc < 8 and (self.board[rr][cc] is None):
                    steps[rr, cc] = None
        return steps

    def advance_turn(self):
        self.selected = None
        self.targets = {}
        self.chain_piece = None
        self.turn = 'black' if self.turn == 'white' else 'white'
        other = self.turn
        if not self.pieces(other) or not any((self.legal_moves(r, c) for r, c in self.pieces(other))):
            self.winner = 'black' if other == 'white' else 'white'
            self.wins[self.winner] += 1
            self.state = 'finished'

    def move_piece(self, r, c):
        if self.chain_piece is None:
            self.history.append(([row[:] for row in self.board], self.turn))
        sr, sc = self.selected
        victim = self.targets[r, c]
        side, king = self.board[sr][sc]
        self.board[r][c] = (side, king or (side == 'white' and r == 0) or (side == 'black' and r == 7))
        self.board[sr][sc] = None
        if victim:
            self.board[victim[0]][victim[1]] = None
            follow = self.captures_from(r, c)
            if follow:
                self.selected, self.targets = ((r, c), follow)
                self.chain_piece = (r, c)
                return
        self.advance_turn()
