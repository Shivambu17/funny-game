from flask import Flask, render_template, request, jsonify, session
import random
import time

app = Flask(__name__)
app.secret_key = 'funny-games-arena-secret-key-2023'

# ---------- GAME DATA ----------
COUPLE_QUESTIONS = {
    "truth": [
        {"question": "What's your favorite memory of us together?", "points": 5},
        {"question": "What's one thing you'd like to do together that we haven't done yet?", "points": 4},
        {"question": "What's something you admire about your partner?", "points": 3},
        {"question": "What's one thing you've learned from your partner?", "points": 4},
        {"question": "What's your idea of a perfect date night?", "points": 5},
        {"question": "What's the most thoughtful thing your partner has done for you?", "points": 4},
        {"question": "What's one relationship goal you have for this year?", "points": 5},
        {"question": "What do you love most about your partner's personality?", "points": 3}
    ],
    "dare": [
        {"question": "Give your partner a sincere compliment", "points": 3},
        {"question": "Do a silly dance together for 30 seconds", "points": 4},
        {"question": "Tell your partner three things you appreciate about them", "points": 5},
        {"question": "Share a funny childhood story", "points": 4},
        {"question": "Plan your dream vacation together in 1 minute", "points": 5},
        {"question": "Make up a short love poem on the spot", "points": 4},
        {"question": "Share your favorite song and explain why you love it", "points": 3},
        {"question": "Describe your partner using only positive adjectives", "points": 4}
    ],
    "wyr": [
        {"question": "Would you rather have a romantic dinner at home or at a fancy restaurant?", "points": 3},
        {"question": "Would you rather watch a movie or go for a walk together?", "points": 2},
        {"question": "Would you rather have a weekend getaway or a staycation?", "points": 4},
        {"question": "Would you rather cook a meal together or order takeout?", "points": 3},
        {"question": "Would you rather dance together or sing karaoke together?", "points": 4},
        {"question": "Would you rather receive a handwritten letter or a surprise gift?", "points": 3},
        {"question": "Would you rather watch the sunrise or sunset together?", "points": 2},
        {"question": "Would you rather have a photoshoot or paint each other's portraits?", "points": 5}
    ]
}

FRIENDS_QUIZ = [
    {
        "question": "What's the best way to settle an argument between friends?",
        "options": ["Talk it out calmly", "Give each other space", "Forget and move on", "Get advice from others"],
        "correct": 0,
        "points": 10
    },
    {
        "question": "What's the most important quality in a friendship?",
        "options": ["Trust", "Having fun together", "Being supportive", "Honesty"],
        "correct": 0,
        "points": 10
    },
    {
        "question": "How often should friends check in with each other?",
        "options": ["Daily", "Weekly", "Monthly", "Whenever they need each other"],
        "correct": 3,
        "points": 10
    },
    {
        "question": "What's the best group activity for friends?",
        "options": ["Game night", "Movie marathon", "Road trip", "All of the above"],
        "correct": 3,
        "points": 10
    },
    {
        "question": "What should you do when a friend is going through a tough time?",
        "options": ["Just listen", "Offer solutions", "Distract them with fun", "Give them space"],
        "correct": 0,
        "points": 10
    },
    {
        "question": "How do you make new friends as an adult?",
        "options": ["Join clubs or classes", "Through work", "Social events", "All of the above"],
        "correct": 3,
        "points": 10
    },
    {
        "question": "What's the key to maintaining long-distance friendships?",
        "options": ["Regular communication", "Planning visits", "Shared experiences online", "All of the above"],
        "correct": 3,
        "points": 10
    },
    {
        "question": "How do you handle a friend who's always late?",
        "options": ["Talk to them about it", "Plan accordingly", "Accept it as their flaw", "Get annoyed but say nothing"],
        "correct": 1,
        "points": 10
    }
]

# ---------- AI LOGIC ----------
def rps_ai(history):
    """AI for Rock Paper Scissors that adapts to player patterns"""
    if not history:
        return random.choice(['rock', 'paper', 'scissors'])
    
    # Count most frequent move
    move_counts = {'rock': 0, 'paper': 0, 'scissors': 0}
    for move in history:
        move_counts[move] += 1
    
    most_frequent = max(move_counts, key=move_counts.get)
    
    # Counter the most frequent move
    counter = {
        'rock': 'paper',
        'paper': 'scissors',
        'scissors': 'rock'
    }
    
    # Occasionally make a random move to be unpredictable
    if random.random() < 0.2:  # 20% chance of random move
        return random.choice(['rock', 'paper', 'scissors'])
    
    return counter[most_frequent]


def guess_ai_logic(secret_number, guess):
    """Generate hint for guess the number game"""
    diff = abs(secret_number - guess)
    
    if diff == 0:
        return {'hint': '🎉 Correct! You guessed it!', 'correct': True}
    elif diff <= 5:
        return {'hint': '🔥 HOT! Very close!', 'correct': False}
    elif diff <= 15:
        return {'hint': '🙂 Warm! Getting closer!', 'correct': False}
    elif diff <= 30:
        return {'hint': '❄️ Cool', 'correct': False}
    else:
        return {'hint': '🧊 Ice cold! Far away!', 'correct': False}

# ---------- MAIN ROUTES ----------
@app.route('/')
def home():
    """Main hub page"""
    # Initialize game stats if not exists
    if 'game_stats' not in session:
        session['game_stats'] = {
            'total_plays': 0,
            'rps_plays': 0,
            'ludo_plays': 0,
            'laugh_plays': 0,
            'guess_plays': 0,
            'chicken_plays': 0,
            'couple_plays': 0,
            'friends_plays': 0,
            'last_played': None
        }
    
    return render_template('index.html', stats=session['game_stats'])

@app.route('/about')
def about():
    """About us page"""
    return render_template('about.html')

# ---------- COUPLE CHALLENGE ROUTES ----------
@app.route('/couple')
def couple_game():
    """Couple Challenge game page"""
    # Update stats
    stats = session.get('game_stats', {})
    stats['couple_plays'] = stats.get('couple_plays', 0) + 1
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = 'Couple Challenge'
    session['game_stats'] = stats
    
    return render_template('couple-game.html')

@app.route('/couple_questions', methods=['GET'])
def get_couple_questions():
    """Get random couple questions"""
    # Get 2 questions from each category
    truth_questions = random.sample(COUPLE_QUESTIONS['truth'], min(2, len(COUPLE_QUESTIONS['truth'])))
    dare_questions = random.sample(COUPLE_QUESTIONS['dare'], min(2, len(COUPLE_QUESTIONS['dare'])))
    wyr_questions = random.sample(COUPLE_QUESTIONS['wyr'], min(2, len(COUPLE_QUESTIONS['wyr'])))
    
    # Combine and shuffle
    all_questions = []
    for q in truth_questions:
        all_questions.append({'type': 'truth', 'question': q['question'], 'points': q['points']})
    for q in dare_questions:
        all_questions.append({'type': 'dare', 'question': q['question'], 'points': q['points']})
    for q in wyr_questions:
        all_questions.append({'type': 'wyr', 'question': q['question'], 'points': q['points']})
    
    random.shuffle(all_questions)
    
    return jsonify({"questions": all_questions})

@app.route('/submit_couple_score', methods=['POST'])
def submit_couple_score():
    """Submit couple challenge score"""
    data = request.json
    score = data.get('score', 0)
    
    # Store high score in session
    if 'couple_high_score' not in session:
        session['couple_high_score'] = 0
    
    if score > session['couple_high_score']:
        session['couple_high_score'] = score
    
    return jsonify({
        "status": "success",
        "score": score,
        "high_score": session['couple_high_score']
    })

# ---------- FRIENDS QUIZ ROUTES ----------
@app.route('/friends')
def friends_game():
    """Friends Quiz game page"""
    # Update stats
    stats = session.get('game_stats', {})
    stats['friends_plays'] = stats.get('friends_plays', 0) + 1
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = 'Friends Quiz'
    session['game_stats'] = stats
    
    return render_template('friends-game.html')

@app.route('/friends_quiz', methods=['GET'])
def get_friends_quiz():
    """Get random friends quiz questions"""
    # Get 5 random questions
    selected = random.sample(FRIENDS_QUIZ, min(5, len(FRIENDS_QUIZ)))
    return jsonify({"quiz": selected})

@app.route('/submit_friends_score', methods=['POST'])
def submit_friends_score():
    """Submit friends quiz score"""
    data = request.json
    score = data.get('score', 0)
    correct_answers = data.get('correct', 0)
    total_questions = data.get('total', 0)
    
    # Store high score in session
    if 'friends_high_score' not in session:
        session['friends_high_score'] = 0
    
    if score > session['friends_high_score']:
        session['friends_high_score'] = score
    
    # Calculate percentage
    percentage = (correct_answers / total_questions * 100) if total_questions > 0 else 0
    
    return jsonify({
        "status": "success",
        "score": score,
        "correct": correct_answers,
        "total": total_questions,
        "percentage": round(percentage, 1),
        "high_score": session['friends_high_score']
    })

# ---------- ROCK PAPER SCISSORS ROUTES ----------
@app.route('/rps')
def rps_game():
    """Rock Paper Scissors game page"""
    # Update stats
    stats = session.get('game_stats', {})
    stats['rps_plays'] = stats.get('rps_plays', 0) + 1
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = 'Rock Paper Scissors'
    session['game_stats'] = stats
    
    # Initialize game session
    if 'rps_history' not in session:
        session['rps_history'] = []
    if 'rps_score' not in session:
        session['rps_score'] = {'player': 0, 'ai': 0, 'ties': 0}
    
    return render_template('rps-game.html', score=session['rps_score'])

@app.route('/play_rps', methods=['POST'])
def play_rps():
    """Handle Rock Paper Scissors game logic"""
    data = request.json
    player_move = data['move']
    
    # Get player history from session
    history = session.get('rps_history', [])
    history.append(player_move)
    session['rps_history'] = history[-10:]  # Keep last 10 moves
    
    # Get AI move
    ai_move = rps_ai(history)
    
    # Determine winner
    result = {'player': player_move, 'ai': ai_move}
    
    if player_move == ai_move:
        result['winner'] = 'tie'
        result['message'] = 'It\'s a tie!'
        # Update score
        score = session.get('rps_score', {'player': 0, 'ai': 0, 'ties': 0})
        score['ties'] += 1
        session['rps_score'] = score
    elif (player_move == 'rock' and ai_move == 'scissors') or \
         (player_move == 'paper' and ai_move == 'rock') or \
         (player_move == 'scissors' and ai_move == 'paper'):
        result['winner'] = 'player'
        result['message'] = 'You win!'
        # Update score
        score = session.get('rps_score', {'player': 0, 'ai': 0, 'ties': 0})
        score['player'] += 1
        session['rps_score'] = score
    else:
        result['winner'] = 'ai'
        result['message'] = 'AI wins!'
        # Update score
        score = session.get('rps_score', {'player': 0, 'ai': 0, 'ties': 0})
        score['ai'] += 1
        session['rps_score'] = score
    
    return jsonify(result)

@app.route('/reset_rps', methods=['POST'])
def reset_rps():
    """Reset Rock Paper Scissors game"""
    session['rps_history'] = []
    session['rps_score'] = {'player': 0, 'ai': 0, 'ties': 0}
    return jsonify({'status': 'reset'})

# ---------- LUDO ROUTES ----------
@app.route('/ludo')
def ludo_game():
    """Ludo game page"""
    # Update stats
    stats = session.get('game_stats', {})
    stats['ludo_plays'] = stats.get('ludo_plays', 0) + 1
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = 'Ludo King'
    session['game_stats'] = stats
    
    return render_template('ludo-game.html')

# ---------- LAUGH OR LOSE ROUTES ----------
@app.route('/laugh')
def laugh_game():
    """Laugh or Lose game page"""
    # Update stats
    stats = session.get('game_stats', {})
    stats['laugh_plays'] = stats.get('laugh_plays', 0) + 1
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = 'Laugh or Lose'
    session['game_stats'] = stats
    
    return render_template('laugh-game.html')

# ---------- GUESS THE NUMBER ROUTES ----------
@app.route('/guess')
def guess_game():
    """Guess the Number game page"""
    # Update stats
    stats = session.get('game_stats', {})
    stats['guess_plays'] = stats.get('guess_plays', 0) + 1
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = 'AI Guesser'
    session['game_stats'] = stats
    
    # Initialize game if not exists
    if 'guess_game' not in session:
        session['guess_game'] = {
            'secret_number': random.randint(1, 100),
            'attempts': 0,
            'difficulty': 'medium',
            'hints_given': 0
        }
    
    return render_template('guess-game.html', game=session['guess_game'])

@app.route('/guess_ai', methods=['POST'])
def guess_ai():
    """Handle Guess the Number game logic"""
    data = request.json
    guess = int(data['guess'])
    
    # Get game state from session
    game_state = session.get('guess_game', {
        'secret_number': random.randint(1, 100),
        'attempts': 0,
        'difficulty': 'medium',
        'hints_given': 0
    })
    
    # Update attempts
    game_state['attempts'] += 1
    
    # Get hint
    result = guess_ai_logic(game_state['secret_number'], guess)
    result['attempts'] = game_state['attempts']
    
    # If correct, generate new number for next game
    if result.get('correct'):
        game_state['secret_number'] = random.randint(1, 100)
        game_state['attempts'] = 0
        result['new_game'] = True
    
    # Save updated game state
    session['guess_game'] = game_state
    
    return jsonify(result)

@app.route('/set_difficulty', methods=['POST'])
def set_difficulty():
    """Set difficulty for Guess the Number game"""
    data = request.json
    difficulty = data['difficulty']
    
    # Set range based on difficulty
    ranges = {
        'easy': (1, 50),
        'medium': (1, 100),
        'hard': (1, 200),
        'expert': (1, 500)
    }
    
    min_val, max_val = ranges.get(difficulty, (1, 100))
    
    # Update game state
    game_state = session.get('guess_game', {
        'secret_number': random.randint(1, 100),
        'attempts': 0,
        'difficulty': 'medium',
        'hints_given': 0
    })
    
    game_state['secret_number'] = random.randint(min_val, max_val)
    game_state['attempts'] = 0
    game_state['difficulty'] = difficulty
    
    session['guess_game'] = game_state
    
    return jsonify({
        'status': 'updated',
        'difficulty': difficulty,
        'range': f'{min_val}-{max_val}'
    })

@app.route('/reset_guess', methods=['POST'])
def reset_guess():
    """Reset Guess the Number game"""
    # Get current difficulty
    game_state = session.get('guess_game', {
        'secret_number': random.randint(1, 100),
        'attempts': 0,
        'difficulty': 'medium',
        'hints_given': 0
    })
    
    difficulty = game_state.get('difficulty', 'medium')
    ranges = {
        'easy': (1, 50),
        'medium': (1, 100),
        'hard': (1, 200),
        'expert': (1, 500)
    }
    
    min_val, max_val = ranges.get(difficulty, (1, 100))
    
    # Generate new number
    game_state['secret_number'] = random.randint(min_val, max_val)
    game_state['attempts'] = 0
    game_state['hints_given'] = 0
    
    session['guess_game'] = game_state
    
    return jsonify({
        'status': 'reset',
        'difficulty': difficulty,
        'range': f'{min_val}-{max_val}'
    })

# ---------- CHICKEN BUTTON ROUTES ----------
@app.route('/chicken')
def chicken_game():
    """Chicken Button game page"""
    # Update stats
    stats = session.get('game_stats', {})
    stats['chicken_plays'] = stats.get('chicken_plays', 0) + 1
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = 'Chicken Button'
    session['game_stats'] = stats
    
    # Initialize chicken game state if not exists
    if 'chicken_game' not in session:
        session['chicken_game'] = {
            'high_score': 0,
            'total_clicks': 0,
            'last_score': 0
        }
    
    return render_template('chicken-game.html', stats=session['chicken_game'])

@app.route('/chicken_click', methods=['POST'])
def chicken_click():
    """Handle Chicken Button click"""
    data = request.json
    score = data.get('score', 0)
    
    # Get chicken game state
    game_state = session.get('chicken_game', {
        'high_score': 0,
        'total_clicks': 0,
        'last_score': 0
    })
    
    # Update stats
    game_state['total_clicks'] += 1
    game_state['last_score'] = score
    
    if score > game_state['high_score']:
        game_state['high_score'] = score
    
    session['chicken_game'] = game_state
    
    # Check if player panicked (score too low)
    if score < 5:
        message = 'Too quick! You panicked! 🤣'
        result = 'lose'
    else:
        message = f'You lasted {score} seconds! Good job! 🎉'
        result = 'win'
    
    return jsonify({
        'result': result,
        'message': message,
        'high_score': game_state['high_score'],
        'total_clicks': game_state['total_clicks']
    })

@app.route('/reset_chicken', methods=['POST'])
def reset_chicken():
    """Reset Chicken Button game"""
    session['chicken_game'] = {
        'high_score': session.get('chicken_game', {}).get('high_score', 0),
        'total_clicks': session.get('chicken_game', {}).get('total_clicks', 0),
        'last_score': 0
    }
    return jsonify({'status': 'reset'})

# ---------- CHATBOT ROUTES ----------
@app.route('/chatbot', methods=['POST'])
def chatbot():
    """Chatbot endpoint for game assistance"""
    data = request.json
    message = data.get('message', '').lower()
    
    # Simple chatbot responses
    responses = {
        'hello': "Hello! I'm GameBot! How can I help you with our funny games today? 😊",
        'hi': "Hi there! Ready to play some hilarious games?",
        'help': "I can help you with: Game instructions, Developer info, Game recommendations, or any specific game questions!",
        'games': "We have 7 awesome games: Rock Paper Scissors, Ludo King, Laugh or Lose, AI Guesser, Chicken Button, Couple Challenge, and Friends Quiz!",
        'rps': "Rock Paper Scissors: Choose rock, paper, or scissors to beat the AI. Rock beats scissors, scissors beats paper, paper beats rock!",
        'ludo': "Ludo King: Roll the dice and move your tokens around the board. Get all tokens to the center first to win!",
        'laugh': "Laugh or Lose: Say 'BANANA' 5 times before time runs out! Enable microphone when prompted.",
        'guess': "AI Guesser: Try to guess the secret number. The AI gives hints if you're too high or too low!",
        'chicken': "Chicken Button: Don't click the button! The longer you resist, the higher your score. Test your willpower!",
        'couple': "Couple Challenge: Answer fun questions and complete dares with your partner. Perfect for date night! 💑",
        'friends': "Friends Quiz: Test your friendship knowledge with fun questions about friendship and relationships! 👫",
        'developer': "Funny Games Arena was created by Shivambu S, a passionate full-stack developer and game designer!",
        'thanks': "You're welcome! Have fun playing! 🎮",
        'bye': "Goodbye! Come back soon for more fun! 👋"
    }
    
    # Find matching response
    response = "I'm GameBot! I can help you with game instructions, developer info, or game recommendations. What would you like to know?"
    
    for key in responses:
        if key in message:
            response = responses[key]
            break
    
    # Check for game recommendations
    if 'recommend' in message or 'suggest' in message:
        if 'couple' in message or 'partner' in message:
            response = "For couples, try Couple Challenge! It's perfect for date night! 💑"
        elif 'friends' in message or 'group' in message:
            response = "For friends, try Friends Quiz or Ludo King! 👫🎲"
        elif 'quick' in message:
            response = "For quick fun, try Chicken Button or Laugh or Lose! 🐔😂"
        elif 'strategy' in message:
            response = "For strategy games, try Ludo King or AI Guesser! 🎲🤖"
        elif 'classic' in message:
            response = "For classic fun, try Rock Paper Scissors! ✊📄✂️"
        else:
            response = "I recommend: For laughs → Laugh or Lose, For challenge → AI Guesser, For couples → Couple Challenge!"
    
    return jsonify({'response': response})

# ---------- STATISTICS ROUTES ----------
@app.route('/stats')
def get_stats():
    """Get game statistics"""
    stats = session.get('game_stats', {
        'total_plays': 0,
        'rps_plays': 0,
        'ludo_plays': 0,
        'laugh_plays': 0,
        'guess_plays': 0,
        'chicken_plays': 0,
        'couple_plays': 0,
        'friends_plays': 0,
        'last_played': None
    })
    
    # Add high scores
    stats['couple_high_score'] = session.get('couple_high_score', 0)
    stats['friends_high_score'] = session.get('friends_high_score', 0)
    stats['chicken_high_score'] = session.get('chicken_game', {}).get('high_score', 0)
    
    return jsonify(stats)

@app.route('/track_play', methods=['POST'])
def track_play():
    """Track when a game is played"""
    data = request.json
    game_name = data.get('game', 'Unknown Game')
    
    # Update stats
    stats = session.get('game_stats', {
        'total_plays': 0,
        'rps_plays': 0,
        'ludo_plays': 0,
        'laugh_plays': 0,
        'guess_plays': 0,
        'chicken_plays': 0,
        'couple_plays': 0,
        'friends_plays': 0,
        'last_played': None
    })
    
    stats['total_plays'] = stats.get('total_plays', 0) + 1
    stats['last_played'] = game_name
    
    # Update specific game plays
    game_key = None
    if 'rock paper scissors' in game_name.lower():
        game_key = 'rps_plays'
    elif 'ludo' in game_name.lower():
        game_key = 'ludo_plays'
    elif 'laugh' in game_name.lower():
        game_key = 'laugh_plays'
    elif 'guess' in game_name.lower() or 'ai guesser' in game_name.lower():
        game_key = 'guess_plays'
    elif 'chicken' in game_name.lower():
        game_key = 'chicken_plays'
    elif 'couple' in game_name.lower():
        game_key = 'couple_plays'
    elif 'friends' in game_name.lower():
        game_key = 'friends_plays'
    
    if game_key:
        stats[game_key] = stats.get(game_key, 0) + 1
    
    session['game_stats'] = stats
    
    return jsonify({'status': 'tracked', 'game': game_name})

@app.route('/reset_stats', methods=['POST'])
def reset_stats():
    """Reset all game statistics"""
    session['game_stats'] = {
        'total_plays': 0,
        'rps_plays': 0,
        'ludo_plays': 0,
        'laugh_plays': 0,
        'guess_plays': 0,
        'chicken_plays': 0,
        'couple_plays': 0,
        'friends_plays': 0,
        'last_played': None
    }
    return jsonify({'status': 'stats_reset'})

# ---------- ERROR HANDLERS ----------
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

# ---------- MAIN ----------
if __name__ == '__main__':
    app.run(debug=True, port=5000)