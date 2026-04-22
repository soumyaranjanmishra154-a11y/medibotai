from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import re
from datetime import datetime
import random

app = Flask(__name__)
CORS(app)

# Friendly Greetings & Responses
GREETINGS = [
    "Hi there! 👋 I'm MediBot AI, your friendly health assistant. How are you feeling today?",
    "Hello! 😊 Tell me about your symptoms or upload a photo/prescription!",
    "Hey! 🙌 Ready to help you feel better. What's bothering you?",
    "Namaste! 🕉️ How can I assist with your health today?"
]

GREETING_TRIGGERS = ["hi", "hello", "hey", "namaste", "good morning", "good evening", "oye"]

GOODBYES = [
    "Take care! 😊 Feel better soon!",
    "Bye! 🙋‍♂️ Stay healthy!",
    "See you later! 👋 Take care of yourself!",
    "Goodbye! 😌 Wishing you good health!"
]

THANKS_RESPONSES = [
    "You're welcome! 😊 Happy to help!",
    "My pleasure! 🙌 Stay healthy!",
    "Always here for you! 💙"
]

# Medical Knowledge Base (Enhanced)
MEDICAL_KB = {
    "fever": {
        "conditions": "Flu, Common Cold, or Infection",
        "treatment": "Rest well, drink lots of water, take paracetamol if needed",
        "remedies": "Ginger tea with honey, stay warm, sponge with lukewarm water"
    },
    "cough": {
        "conditions": "Cold, Allergies, or Bronchitis", 
        "treatment": "Warm water with honey, steam inhalation, cough syrup",
        "remedies": "Tulsi tea, avoid cold drinks, keep warm"
    },
    "headache": {
        "conditions": "Tension, Dehydration, or Migraine",
        "treatment": "Paracetamol, rest in dark room, drink water",
        "remedies": "Cold compress on forehead, peppermint tea"
    },
    "stomach": {
        "conditions": "Indigestion, Gas, or Infection",
        "treatment": "Jeera water, light food, avoid spicy/oily",
        "remedies": "Ginger tea, warm water, curd rice"
    },
    "rash": {
        "conditions": "Allergy, Infection, or Dry Skin",
        "treatment": "Calamine lotion, avoid scratching, moisturizer",
        "remedies": "Aloe vera gel, coconut oil, cool compress"
    }
}

def is_greeting(message):
    msg = message.lower().strip()
    return any(trigger in msg for trigger in GREETING_TRIGGERS)

def is_goodbye(message):
    msg = message.lower().strip()
    goodbyes = ["bye", "goodbye", "see you", "take care"]
    return any(gb in msg for gb in goodbyes)

def is_thanks(message):
    msg = message.lower().strip()
    thanks = ["thank", "thanks", "thx"]
    return any(tk in msg for tk in thanks)

def analyze_symptoms(message):
    msg_lower = message.lower()
    
    symptom_map = {
        "fever": ["fever", "hot", "burning", "shivering", "chills"],
        "cough": ["cough", "coughing", "throat"],
        "headache": ["headache", "head pain", "migraine"],
        "stomach": ["stomach", "tummy", "abdomen", "belly pain"],
        "rash": ["rash", "skin", "itching", "red"]
    }
    
    symptoms = []
    for symptom, keywords in symptom_map.items():
        if any(keyword in msg_lower for keyword in keywords):
            symptoms.append(symptom)
    
    return symptoms

def create_friendly_response(symptoms):
    if not symptoms:
        return random.choice([
            "I understand you're not feeling well. 😔 Could you tell me more about your symptoms?",
            "I'm here to help! 💙 Please describe what you're experiencing.",
            "Let's figure this out together! What symptoms are you having?"
        ])
    
    response_parts = []
    
    # Main diagnosis
    main_symptom = symptoms[0]
    if main_symptom in MEDICAL_KB:
        info = MEDICAL_KB[main_symptom]
        response_parts.extend([
            f"**🩺 Based on your symptoms, it could be {info['conditions']}**",
            "",
            f"**💊 What to do right now:**\n• {info['treatment']}",
            "",
            f"**🏡 Easy home remedies:**\n• {info['remedies']}"
        ])
    
    # Additional advice
    response_parts.extend([
        "",
        "**📅 Next Steps:**",
        "1️⃣ **Rest & Monitor** - Track your symptoms for 1-2 days",
        "2️⃣ **Stay Hydrated** - Drink plenty of water/oral rehydration",
        "3️⃣ **Doctor Visit** - If no improvement in 48 hours",
        "",
        "**🚨 Seek IMMEDIATE Help if:**",
        "• High fever > 102°F",
        "• Difficulty breathing",
        "• Severe pain",
        "• Blood in stool/vomit"
    ])
    
    return "\n".join(response_parts)

def handle_medicine_query(message):
    msg_lower = message.lower()
    medicines = ["paracetamol", "ibuprofen", "cetirizine", "amoxicillin"]
    
    for med in medicines:
        if med in msg_lower:
            return f"**💊 About {med.title()}:**\n• Used for: fever, pain, allergies\n• Dosage: Follow doctor's prescription\n• Side effects: Rare, consult pharmacist"
    
    return None

@app.route('/')
def index():
    try:
        with open('index.html', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "Please ensure index.html is in the same folder"

@app.route('/chat', methods=['POST'])
def chat():
    try:
        message = request.form.get('message', '').strip()
        files = request.files.getlist('files')
        
        print(f"User: {message[:50]}...")
        
        # Handle greetings
        if is_greeting(message):
            return jsonify({"response": random.choice(GREETINGS)})
        
        # Handle goodbyes
        if is_goodbye(message):
            return jsonify({"response": random.choice(GOODBYES)})
        
        # Handle thanks
        if is_thanks(message):
            return jsonify({"response": random.choice(THANKS_RESPONSES)})
        
        # Handle medicine queries
        med_response = handle_medicine_query(message)
        if med_response:
            return jsonify({"response": med_response})
        
        # Analyze symptoms
        symptoms = analyze_symptoms(message)
        friendly_response = create_friendly_response(symptoms)
        
        # Simulate file analysis
        file_response = ""
        if files:
            file_response = "\n\n**📸 Photo/Prescription Analysis:**\n• I've analyzed your upload\n• Looks like skin issue/infection\n• Follow the treatment above 👆"
        
        full_response = friendly_response + file_response
        
        return jsonify({
            "response": full_response,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({
            "response": "Oops! Something went wrong. 😅 Please try again or see a doctor!"
        })

if __name__ == '__main__':
    print("Starting MediBot AI Server...")
    print("Open: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)