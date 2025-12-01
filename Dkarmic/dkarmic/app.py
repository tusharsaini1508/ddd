from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from compatibility_engine import DKarmicEngine
import os
from datetime import timedelta

app = Flask(__name__)
app.secret_key = 'dkarmic_secret_key_2025'
app.permanent_session_lifetime = timedelta(days=7)

engine = DKarmicEngine()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('matches'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.json
        
        user_id, message = engine.register_user(
            email=data['email'],
            password=data['password'],
            name=data['name'],
            gender=data['gender'],
            age=int(data['age']),
            dob=data['dob'],
            time_birth=data['time_of_birth'],
            place_birth=data['place_of_birth'],
            bio=data.get('bio', ''),
            looking_for=data['looking_for'],
            min_age=int(data.get('min_age', 18)),
            max_age=int(data.get('max_age', 100))
        )
        
        if user_id:
            session.permanent = True
            session['user_id'] = user_id
            return jsonify({'success': True, 'user_id': user_id})
        else:
            return jsonify({'success': False, 'message': message})
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.json
        user = engine.login(data['email'], data['password'])
        
        if user:
            session.permanent = True
            session['user_id'] = user['user_id']
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'})
    
    return render_template('index.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/matches')
def matches():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('matches.html')

@app.route('/api/get-matches')
def get_matches():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    matches = engine.get_matches(session['user_id'], min_compatibility=70)
    return jsonify(matches)

@app.route('/api/swipe', methods=['POST'])
def swipe():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.json
    success, message = engine.swipe(
        session['user_id'],
        data['target_id'],
        data['action']
    )
    
    return jsonify({'success': success, 'message': message})

@app.route('/my-matches')
def my_matches():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('chat.html')

@app.route('/api/my-matches')
def api_my_matches():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    matches = engine.get_my_matches(session['user_id'])
    return jsonify(matches)

@app.route('/api/send-message', methods=['POST'])
def send_message():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.json
    success = engine.send_message(
        data['match_id'],
        session['user_id'],
        data['message']
    )
    
    return jsonify({'success': success})

@app.route('/api/get-messages/<match_id>')
def get_messages(match_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    messages = engine.get_messages(match_id)
    return jsonify(messages)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('profile.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
