#!/usr/bin/env python
"""
Simple Translation API using Argos Translate
English-Hindi translation only
"""
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import sys

print("=" * 60)
print("Simple Translation API - Starting")
print("=" * 60)

# Pre-load Argos models BEFORE creating Flask app
print("\n[1/2] Loading Argos translation models...")
try:
    from argostranslate import translate
    
    installed_languages = translate.get_installed_languages()
    
    if len(installed_languages) == 0:
        print("[ERROR] No Argos models installed!")
        print("Run: python scripts/install_models.py --load_only_lang_codes en,hi")
        sys.exit(1)
    
    # Get English and Hindi language objects
    en = next((lang for lang in installed_languages if lang.code == 'en'), None)
    hi = next((lang for lang in installed_languages if lang.code == 'hi'), None)
    
    if not en or not hi:
        print(f"[ERROR] Missing en or hi. Found: {[l.code for l in installed_languages]}")
        sys.exit(1)
    
    # Pre-load translators
    en_to_hi = en.get_translation(hi)
    hi_to_en = hi.get_translation(en)
    
    if not en_to_hi or not hi_to_en:
        print("[ERROR] Translation models not available")
        sys.exit(1)
    
    # Test translations
    test_result = en_to_hi.translate("Hello")
    print(f"[OK] English->Hindi: 'Hello' -> '{test_result}'")
    
    test_result2 = hi_to_en.translate("नमस्ते")
    print(f"[OK] Hindi->English: 'नमस्ते' -> '{test_result2}'")
    
    print("[OK] Translation models loaded successfully!\n")
    
except Exception as e:
    print(f"[ERROR] Failed to load models: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# NOW create Flask app (models already loaded!)
print("[2/2] Creating Flask application...")
app = Flask(__name__)
CORS(app)  # Enable CORS for API access

# HTML template for web UI
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Simple Translation API</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        h1 { color: #333; }
        .container { margin: 20px 0; }
        textarea { width: 100%; height: 100px; padding: 10px; font-size: 14px; }
        button { background: #4CAF50; color: white; padding: 10px 20px; border: none; cursor: pointer; font-size: 16px; }
        button:hover { background: #45a049; }
        .result { background: #f0f0f0; padding: 15px; margin-top: 20px; border-radius: 5px; min-height: 50px; }
        select { padding: 10px; font-size: 14px; margin: 10px 5px; }
        .status { padding: 10px; background: #4CAF50; color: white; border-radius: 5px; margin-bottom: 20px; }
    </style>
</head>
<body>
    <div class="status">✓ Translation API is READY - Models Loaded!</div>
    <h1>Simple Translation API</h1>
    <p>English ↔ Hindi Translation</p>
    
    <div class="container">
        <label>Source Language:</label>
        <select id="source">
            <option value="en">English</option>
            <option value="hi">Hindi</option>
        </select>
        
        <label>Target Language:</label>
        <select id="target">
            <option value="hi">Hindi</option>
            <option value="en">English</option>
        </select>
    </div>
    
    <div class="container">
        <label>Text to translate:</label>
        <textarea id="input" placeholder="Enter text here...">Hello, how are you?</textarea>
    </div>
    
    <button onclick="translate()">Translate</button>
    
    <div class="container">
        <label>Translation:</label>
        <div class="result" id="output">Click 'Translate' to see result...</div>
    </div>
    
    <script>
        async function translate() {
            const input = document.getElementById('input').value;
            const source = document.getElementById('source').value;
            const target = document.getElementById('target').value;
            const output = document.getElementById('output');
            
            if (!input) {
                output.textContent = 'Please enter some text';
                return;
            }
            
            output.textContent = 'Translating...';
            
            try {
                const response = await fetch('/translate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({q: input, source: source, target: target})
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    output.textContent = data.translatedText;
                } else {
                    output.textContent = 'Error: ' + (data.error || 'Translation failed');
                }
            } catch (error) {
                output.textContent = 'Error: ' + error.message;
            }
        }
        
        // Swap languages when source/target change
        document.getElementById('source').addEventListener('change', function() {
            const target = document.getElementById('target');
            target.value = this.value === 'en' ? 'hi' : 'en';
        });
        
        document.getElementById('target').addEventListener('change', function() {
            const source = document.getElementById('source');
            source.value = this.value === 'en' ? 'hi' : 'en';
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Serve the web UI"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/translate', methods=['POST'])
def translate_text():
    """Translation API endpoint"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        text = data.get('q', '')
        source = data.get('source', 'en')
        target = data.get('target', 'hi')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Validate languages
        if source not in ['en', 'hi'] or target not in ['en', 'hi']:
            return jsonify({'error': 'Only en and hi languages supported'}), 400
        
        if source == target:
            return jsonify({'translatedText': text})
        
        # Translate
        if source == 'en' and target == 'hi':
            result = en_to_hi.translate(text)
        elif source == 'hi' and target == 'en':
            result = hi_to_en.translate(text)
        else:
            return jsonify({'error': 'Invalid language combination'}), 400
        
        return jsonify({'translatedText': result})
        
    except Exception as e:
        print(f"[ERROR] Translation failed: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'languages': ['en', 'hi']})

@app.route('/languages')
def languages():
    """List supported languages"""
    return jsonify([
        {'code': 'en', 'name': 'English'},
        {'code': 'hi', 'name': 'Hindi'}
    ])

if __name__ == '__main__':
    print("[OK] Flask application created")
    print("=" * 60)
    print("✓ READY TO ACCEPT REQUESTS!")
    print("=" * 60)
    print("\nStarting server on http://127.0.0.1:5000")
    print("Press Ctrl+C to stop\n")
    
    # Run Flask
    app.run(host='127.0.0.1', port=5000, debug=True, threaded=True)

