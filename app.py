from flask import Flask, render_template, request, session, redirect, url_for
import random

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Required for session management

# Word list for the Hangman game
WORD_LIST = ['python', 'flask', 'hangman', 'developer', 'code']

# ROUTES FOR MENU
@app.route('/')
def home():
    return render_template('menu.html')  # Render the menu.html file


# ROUTES FOR ROCK PAPER SCISSORS (RPS)
@app.route('/rps')
def rps():
    # Initialize scores in the session if not already done
    if "player_score" not in session:
        session["player_score"] = 0
        session["computer_score"] = 0

    return render_template('rps.html', 
                           player_score=session["player_score"], 
                           computer_score=session["computer_score"])


@app.route('/play', methods=['POST'])
def play():
    # Game logic
    choices = ['rock', 'paper', 'scissors']
    player_choice = request.form.get('choice')
    computer_choice = random.choice(choices)

    # Determine the winner
    if player_choice == computer_choice:
        result = "It's a tie!"
    elif (player_choice == 'rock' and computer_choice == 'scissors') or \
         (player_choice == 'paper' and computer_choice == 'rock') or \
         (player_choice == 'scissors' and computer_choice == 'paper'):
        result = "You win!"
        session["player_score"] += 1  # Increment player's score
    else:
        result = "You lose!"
        session["computer_score"] += 1  # Increment computer's score

    # Pass data back to the template
    return render_template(
        'rps.html', 
        player_choice=player_choice, 
        computer_choice=computer_choice, 
        result=result, 
        player_score=session["player_score"], 
        computer_score=session["computer_score"]
    )


@app.route('/reset')
def reset_scores():
    # Reset scores to 0
    session["player_score"] = 0
    session["computer_score"] = 0
    return render_template('rps.html', 
                           player_score=session["player_score"], 
                           computer_score=session["computer_score"])


# ROUTES FOR TIC TAC TOE (TTT)
@app.route('/ttt')
def ttt():
    # Initialize Tic Tac Toe board in session if not already done
    if "board" not in session:
        session["board"] = [""] * 9
        session["player_turn"] = True  # Player goes first
        session["winner"] = None  # No winner yet

    return render_template('ttt.html', 
                           board=session["board"], 
                           winner=session["winner"])


@app.route('/ttt/play', methods=['POST'])
def ttt_play():
    if session["winner"]:  # If the game is over, reset it
        return redirect(url_for("ttt"))

    # Player's move
    move = int(request.form["cell"])
    if session["board"][move] == "":
        session["board"][move] = "X"  # Player uses "X"
        session["player_turn"] = False

    # Check for winner after player's move
    if check_winner(session["board"], "X"):
        session["winner"] = "Player"
        return redirect(url_for("ttt"))

    # Computer's move
    if not session["player_turn"] and session["winner"] is None:
        computer_move()
        session["player_turn"] = True

        # Check for winner after computer's move
        if check_winner(session["board"], "O"):
            session["winner"] = "Computer"

    return redirect(url_for("ttt"))


@app.route('/ttt/reset')
def ttt_reset():
    # Reset the Tic Tac Toe board
    session["board"] = [""] * 9
    session["player_turn"] = True
    session["winner"] = None
    return redirect(url_for("ttt"))


# TIC TAC TOE HELPER FUNCTIONS
def computer_move():
    available_moves = [i for i, cell in enumerate(session["board"]) if cell == ""]
    if available_moves:
        move = random.choice(available_moves)
        session["board"][move] = "O"  # Computer uses "O"


def check_winner(board, symbol):
    win_conditions = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Horizontal
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Vertical
        [0, 4, 8], [2, 4, 6]             # Diagonal
    ]
    for condition in win_conditions:
        if all(board[i] == symbol for i in condition):
            return True
    if "" not in board:  # Check for draw
        session["winner"] = "Draw"
    return False


# ROUTES FOR HANGMAN (HM)
@app.route('/hm')
def hm():
    # Initialize game data in session if not already done
    if "word" not in session or "remaining_attempts" not in session:
        session['word'] = random.choice(WORD_LIST)  # Random word for the game
        session['guesses'] = []  # List of guessed letters
        session['remaining_attempts'] = 6  # Number of allowed incorrect attempts

    return redirect(url_for("hm_play"))


@app.route('/hm/play', methods=['GET', 'POST'])
def hm_play():
    if request.method == 'POST':
        guessed_letter = request.form.get('letter').lower()

        # Ensure the guessed letter is valid and not already guessed
        if guessed_letter.isalpha() and len(guessed_letter) == 1 and guessed_letter not in session['guesses']:
            session['guesses'].append(guessed_letter)

            # If the guessed letter is not in the word, reduce remaining attempts
            if guessed_letter not in session['word']:
                session['remaining_attempts'] -= 1

    # Build the word display (e.g., "_ _ _ _ _")
    word_display = ''.join(
        [letter if letter in session['guesses'] else '_' for letter in session['word']]
    )

    # Check for game-over conditions
    game_over = False
    winner = False
    if session['remaining_attempts'] <= 0:
        game_over = True  # Player loses
    elif '_' not in word_display:  # All letters guessed
        game_over = True
        winner = True

    return render_template(
        'hm.html',
        word_display=word_display,
        guesses=session['guesses'],
        remaining_attempts=session['remaining_attempts'],
        game_over=game_over,
        winner=winner,
    )


@app.route('/hm/reset')
def hm_reset():
    # Reset the game state
    session.pop('word', None)
    session.pop('guesses', None)
    session.pop('remaining_attempts', None)
    return redirect(url_for("hm"))

if __name__ == '__main__':
    app.run(debug=True)
