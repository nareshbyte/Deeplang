from flask import Flask, render_template, request
from transformers import MarianMTModel, MarianTokenizer
from huggingface_hub import login
from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# Supported languages and models
LANGUAGE_MODELS = {
    "kn": "Helsinki-NLP/opus-mt-kn-en",
    "ta": "Helsinki-NLP/opus-mt-ta-en",
    "te": "Helsinki-NLP/opus-mt-te-en",
    "hi": "Helsinki-NLP/opus-mt-hi-en",
    "bn": "Helsinki-NLP/opus-mt-bn-en",
    "mr": "Helsinki-NLP/opus-mt-mr-en",
    "ml": "Helsinki-NLP/opus-mt-ml-en"
}


# Load summarizer (removed summarizer in this version)
# summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")

# Database initialization
def init_db():
    conn = sqlite3.connect("deeplaang.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS translations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_lang TEXT,
            original_text TEXT,
            translated_text TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Translation function
def translate_text(text, lang_code):
    model_name = LANGUAGE_MODELS.get(lang_code)
    if not model_name:
        return "Unsupported language"
    
    print(f"Loading model for {lang_code}...")  # Debugging line
    tokenizer = MarianTokenizer.from_pretrained("Helsinki-NLP/opus-mt-mul-en")
    model = MarianMTModel.from_pretrained("Helsinki-NLP/opus-mt-mul-en")

    print(f"Model loaded successfully for {lang_code}. Translating text...")  # Debugging line
    translated = model.generate(**tokenizer(text, return_tensors="pt", padding=True))
    translated_text = tokenizer.decode(translated[0], skip_special_tokens=True)

    print(f"Translation successful: {translated_text}")  # Debugging line
    return translated_text

@app.route('/translate', methods=['POST'])
def translate():
    try:
        source_lang = request.form['language']
        text = request.form['text']
        translated = translate_text(text, source_lang)
        return jsonify({'translated': translated})
    except Exception as e:
        return jsonify({'translated': 'Translation failed.'})


@app.route('/', methods=['GET', 'POST'])
def index():
    result = {}
    if request.method == 'POST':
        source_lang = request.form['language']
        text = request.form['text']

        translated = translate_text(text, source_lang)

        # Store translation to DB
        conn = sqlite3.connect("deeplaang.db")
        c = conn.cursor()
        c.execute("INSERT INTO translations (source_lang, original_text, translated_text) VALUES (?, ?, ?)",
                  (source_lang, text, translated))
        conn.commit()
        conn.close()

        result = {
            "original": text,
            "translated": translated
        }

    return render_template('index.html', result=result)

if __name__ == '__main__':
    app.run(debug=True)
