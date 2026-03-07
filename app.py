import os
from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from google import genai  # Modern Gemini SDK

# 1. Setup & Environment
load_dotenv()  # This loads variables from your .env file

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///skills.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET', 'dev-key-123')

db = SQLAlchemy(app)

# 2. Modern Gemini Client Initialization
# Ensure GEMINI_API_KEY is in your .env file
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

# 3. Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    year = db.Column(db.String(20))
    teach = db.Column(db.String(200)) # Skills they offer
    learn = db.Column(db.String(200)) # Skills they want
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "year": self.year,
            "teach": self.teach,
            "learn": self.learn
        }

# 4. Helper Function: Seed Database
def seed_db():
    if User.query.first() is None:
        print("🌱 Seeding database with initial students...")
        users = [
            User(name="Aryan", year="2nd Year", teach="Python, SQL", learn="Figma, UI Design"),
            User(name="Ishani", year="3rd Year", teach="React, Tailwind", learn="Node.js, Backend"),
            User(name="Rahul", year="2nd Year", teach="C++, DS/Algo", learn="Game Dev, Unity"),
            User(name="Sara", year="4th Year", teach="Machine Learning", learn="Public Speaking"),
            User(name="Vikram", year="1st Year", teach="Video Editing", learn="Python Basics")
        ]
        db.session.bulk_save_objects(users)
        db.session.commit()
        print("✅ Database seeded!")

# 5. API Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])

@app.route('/api/swap-request', methods=['POST'])
def swap_request():
    data = request.json
    target_id = data.get('user_id')
    # Logic: In a full app, you'd save this to a 'PendingMatches' table
    print(f"📡 Connection request received for User ID: {target_id}")
    return jsonify({
        "status": "success", 
        "message": f"Request sent successfully to User {target_id}!"
    })

@app.route('/api/ai-advice', methods=['POST'])
def ai_advice():
    user_goal = request.json.get('goal', 'career growth')
    
    try:
        # We use the exact string from your list: "gemini-2.0-flash"
        # Note: You can usually omit the "models/" prefix in the SDK
        response = client.models.generate_content(
            model="gemini-2.0-flash-lite", 
            contents=f"Context: You are the 'Skill Linker' Career Coach. A student's goal is: '{user_goal}'. Suggest 2 specific skills from a tech stack they should learn to reach this. Be very brief (max 30 words)."
        )
        
        if response.text:
            return jsonify({"advice": response.text})
        else:
            return jsonify({"advice": "Coach is thinking... try asking in a different way!"})

    except Exception as e:
        print(f"❌ AI Error: {e}")
        return jsonify({"advice": "Coach is offline. Check with your peers for now!"}), 500

# 6. App Execution
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_db()
    
    # Run server
    app.run(debug=True, port=5000)