from flask import Flask, render_template, redirect, url_for, session, request
import random

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Needed for session management

# ---------- Helper Functions ----------

def create_deck():
    suits = ['♠', '♥', '♦', '♣']
    ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    deck = [rank + suit for suit in suits for rank in ranks]
    random.shuffle(deck)
    return deck

def deal_cards(deck):
    return [deck.pop(), deck.pop()]

def evaluate_winner(player1_hand, player2_hand, board):
    # Placeholder: random winner for demo
    return random.choice(['Player 1', 'Player 2'])

# ---------- Routes ----------

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/start_game')
def start_game():
    deck = create_deck()
    session['deck'] = deck
    session['player1'] = {'hand': deal_cards(deck), 'name': 'Player 1'}
    session['player2'] = {'hand': deal_cards(deck), 'name': 'Player 2'}
    session['board'] = []  # Community cards if needed
    session['pot'] = 0
    session['current_player'] = 'Player 1'
    session['winner'] = None
    return redirect(url_for('game', game_id=1))

@app.route('/game/<int:game_id>', methods=['GET', 'POST'])
def game(game_id):
    if 'player1' not in session:
        return redirect(url_for('start_game'))

    # Handle player actions
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'bet':
            amount = int(request.form.get('amount', 0))
            session['pot'] += amount
        elif action == 'fold':
            winner = 'Player 2' if session['current_player'] == 'Player 1' else 'Player 1'
            session['winner'] = winner

        # Switch turn if no winner yet
        if not session['winner']:
            session['current_player'] = 'Player 2' if session['current_player'] == 'Player 1' else 'Player 1'

    game_state = {
        'player1': session['player1'],
        'player2': session['player2'],
        'board': session['board'],
        'pot': session['pot'],
        'current_player': session['current_player'],
        'winner': session['winner']
    }

    return render_template('game.html', game=game_state, game_id=game_id)

@app.route('/evaluate_winner')
def evaluate_game_winner():
    if 'player1' not in session:
        return redirect(url_for('start_game'))

    winner = evaluate_winner(session['player1']['hand'], session['player2']['hand'], session['board'])
    session['winner'] = winner
    return redirect(url_for('game', game_id=1))

if __name__ == '__main__':
    app.run(debug=True)
