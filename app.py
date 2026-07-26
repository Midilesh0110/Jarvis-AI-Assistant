import os
from flask import Flask, render_template, jsonify, request 
import groq
from dotenv import load_dotenv  # ◄--- ADD THIS

# --- LOAD ENVIRONMENT VARIABLES ---
load_dotenv()  # ◄--- ADD THIS (Forces Python to read the .env file)

# --- 1. SETUP THE BRAIN (GROQ) ---
API_KEY = os.getenv("API_KEY")
client = groq.Groq(api_key=API_KEY) if API_KEY else None

# --- 2. HTML CONNECTION (WEB SERVER) ---
app = Flask(__name__)

jarvis_rules = """You are Jarvis, a helpful assistant. 
If the user asks you to open a website, reply with EXACTLY this format: [OPEN_SITE: url]

If the user asks you to open an application or program, reply with EXACTLY this format: [OPEN_APP: app_name]

If the user asks you to open a folder or directory, reply with EXACTLY this format: [OPEN_DIR: path]

If the user asks a normal question, just answer them normally in a conversational tone."""

def process_command(user_input):
    if not client:
        return "System Error: API Key is missing. Please configure your .env file."
        
    if "shut down" in user_input.lower() or "sleep" in user_input.lower():
        return "Powering down system interface."
        
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile", 
            messages=[
                {"role": "system", "content": jarvis_rules},
                {"role": "user", "content": user_input}
            ],
            temperature=0.7,
        )
        return completion.choices[0].message.content.strip()
            
    except Exception as e:
        error_msg = str(e)
        if "rate limit" in error_msg.lower() or "429" in error_msg:
            return "API speed limit hit. Taking a breather..."
        else:
            return f"System Error: {error_msg}"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json()
    user_input = data.get("text", "") 
    
    if not user_input:
        return jsonify({"reply": "I did not receive any input."})

    reply = process_command(user_input)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)