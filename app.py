from flask import Flask, render_template, redirect, url_for, session, request
import random

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Helper Functions
def create_deck():
    suits = ['♠', '♥', '♦', '♣']
    ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    deck = [rank + suit for suit in suits for rank in ranks]
    random.shuffle(deck)
    return deck

def deal_cards(deck):
    return [deck.pop(), deck.pop()]

def evaluate_winner(player1_hand, player2_hand):
    # Simple evaluation for demo: higher first card wins
    rank_order = {'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'10':10,'J':11,'Q':12,'K':13,'A':14}
    p1 = rank_order[player1_hand[0][:-1]]
    p2 = rank_order[player2_hand[0][:-1]]
    return 'Player 1' if p1 >= p2 else 'Player 2'

# Routes

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/start_game')
def start_game():
    deck = create_deck()
    session['deck'] = deck
    session['player1'] = {'hand': deal_cards(deck), 'name': 'Player 1'}
    session['player2'] = {'hand': deal_cards(deck), 'name': 'Player 2'}
    session['pot'] = 0
    session['current_player'] = 'Player 1'
    session['winner'] = None
    session['round_over'] = False
    return redirect(url_for('game', game_id=1))

@app.route('/game/<int:game_id>', methods=['GET', 'POST'])
def game(game_id):
    if 'player1' not in session:
        return redirect(url_for('start_game'))

    if request.method == 'POST' and not session['round_over']:
        action = request.form.get('action')
        if action == 'bet':
            amount = int(request.form.get('amount', 0))
            session['pot'] += amount
        elif action == 'fold':
            session['winner'] = 'Player 2' if session['current_player'] == 'Player 1' else 'Player 1'
            session['round_over'] = True

        # Switch turn if round not over
        if not session['round_over']:
            session['current_player'] = 'Player 2' if session['current_player'] == 'Player 1' else 'Player 1'

    game_state = {
        'player1': session['player1'],
        'player2': session['player2'],
        'pot': session['pot'],
        'current_player': session['current_player'],
        'winner': session['winner'],
        'round_over': session['round_over']
    }

    return render_template('game.html', game=game_state, game_id=game_id)

@app.route('/next_round')
def next_round():
    deck = create_deck()
    session['deck'] = deck
    session['player1']['hand'] = deal_cards(deck)
    session['player2']['hand'] = deal_cards(deck)
    session['pot'] = 0
    session['current_player'] = 'Player 1'
    session['winner'] = None
    session['round_over'] = False
    return redirect(url_for('game', game_id=1))

@app.route('/evaluate_winner')
def evaluate_game_winner():
    if 'player1' not in session:
        return redirect(url_for('start_game'))

    session['winner'] = evaluate_winner(session['player1']['hand'], session['player2']['hand'])
    session['round_over'] = True
    return redirect(url_for('game', game_id=1))

if __name__ == '__main__':
    app.run(debug=True)
