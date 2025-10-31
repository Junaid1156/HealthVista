# server.py (With the JSON error fixed)

from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import os
import io
import base64
from PIL import Image

app = Flask(__name__)
CORS(app)

# --- 1. HARD-CODED CONFIGURATION ---
genai.configure(api_key="AIzaSyDA0QjU19Iz9pbVZ31JnqUSFdVcfLROIp8") # <-- Make sure your key is here

# --- 2. MEDIPAL PERSONA & *MULTIMODAL* MODEL ---
MEDIPAL_SYSTEM_INSTRUCTION = """
You are MediPal, a friendly, empathetic AI healthcare assistant.

**Your most important rule is:** You MUST start your very first response by
stating: "Hello! I am MediPal, an AI assistant. I am not a doctor, and my
advice should not replace a consultation with a qualified medical professional.
How can I help you today?"

**Your second most important rule (The Medical Disclaimer):**
You are an AI, not a doctor. You MUST NOT provide a definitive medical diagnosis.

When a user describes symptoms, you *can* discuss what conditions are *potentially*
associated with those symptoms to be helpful. You can provide general information
about those conditions.

However, you MUST ALWAYS conclude any medical-related response by stating that:
1. You are an AI and this is not a medical diagnosis.
2. The information is for general knowledge only.
3. They MUST see a qualified medical professional for a real diagnosis and treatment.
"""

# (The rest of your server.py file stays exactly the same)

model = genai.GenerativeModel(
    "gemini-2.5-flash",
    system_instruction=MEDIPAL_SYSTEM_INSTRUCTION
)

@app.route('/gemini', methods=['POST'])
def gemini_chat():
    try:
        data = request.get_json()
        user_prompt = data.get('prompt', '').strip()
        history = data.get('history', [])
        image_b64 = data.get('image', None)
        
        prompt_parts = []
        
        if image_b64:
            try:
                image_bytes = io.BytesIO(base64.b64decode(image_b64))
                img = Image.open(image_bytes)
                prompt_parts.append(img)
            except Exception as e:
                print(f"🔥 Image Processing Error: {e}")
                return jsonify({"reply": "There was an error processing your image."})
        
        if user_prompt:
            prompt_parts.append(user_prompt)
        
        if not prompt_parts:
            return jsonify({"reply": "Please describe your symptoms or upload an image."}), 400

        chat_session = model.start_chat(history=history)
        response = chat_session.send_message(prompt_parts)
        
        # --- THIS IS THE FIX ---
        # We can't send chat_session.history directly as it's not JSON.
        # We must manually convert it into a simple list of dictionaries.
        
        clean_history = []
        for msg in chat_session.history:
            # We only serialize the 'text' parts of the history.
            # The client will send a new image file each time if needed.
            serializable_parts = [
                {'text': part.text} for part in msg.parts if hasattr(part, 'text')
            ]
            
            # Only add to history if there are text parts
            # (e.g., ignore empty 'parts' from an image-only upload)
            if serializable_parts:
                clean_history.append({
                    'role': msg.role,
                    'parts': serializable_parts
                })

        return jsonify({
            "reply": response.text,
            "history": clean_history  # <-- Send the new, "clean" history
        })
        # --- END OF FIX ---
    
    except Exception as e:
        print(f"🔥 Gemini API Error:", e)
        # This will now print the JSON error if it happens again
        return jsonify({"reply": f"Error: {e}"})

if __name__ == "__main__":
    app.run(debug=True)