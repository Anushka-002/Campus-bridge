from flask import Flask, render_template, request, jsonify
import firebase_admin
from firebase_admin import credentials, firestore
import datetime
import os

app = Flask(__name__)

# --- 1. FIREBASE INITIALIZATION ---
try:
    base_path = os.path.dirname(os.path.abspath(__file__))
    key_path = os.path.join(base_path, "serviceAccountKey.json")
    cred = credentials.Certificate(key_path)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("✅ Firebase Connected")
except Exception as e:
    print(f"❌ Firebase Error: {e}")

# --- 2. ROUTES ---

@app.route('/')
def index():
    # Pull the last 10 posts from Firebase to show in the history
    try:
        posts_ref = db.collection('campus_posts').order_by('timestamp', direction=firestore.Query.DESCENDING).limit(10)
        posts = [doc.to_dict() for doc in posts_ref.stream()]
    except:
        posts = [] # Fallback if Firebase is empty
    return render_template('index.html', posts=posts)

@app.route('/dashboard')
def dashboard():
    # This route MUST be simple to avoid Jinja errors
    return render_template('dashboard.html')

@app.route('/post_message', methods=['POST'])
def post_message():
    data = request.json
    content = data.get('text', '')
    
    # AI Moderation logic
    if "hate" in content.lower() or "bad" in content.lower():
        return jsonify({"status": "error", "message": "AI Moderation: Please keep it constructive."}), 400

    try:
        db.collection('campus_posts').add({
            'text': content,
            'role': data.get('role'),
            'user': data.get('user'),
            'timestamp': datetime.datetime.now()
        })
        return jsonify({"status": "success", "message": "Activity logged successfully!"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5002, use_reloader=False)