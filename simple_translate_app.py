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

# HTML template for web UI - Dynamically loaded languages
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Multilingual Translation API</title>
    <meta charset="UTF-8">
    <style>
        body { font-family: Arial, sans-serif; max-width: 900px; margin: 30px auto; padding: 20px; background: #f5f5f5; }
        h1 { color: #333; }
        .container { margin: 20px 0; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        textarea { width: 100%; height: 120px; padding: 12px; font-size: 14px; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }
        button { background: #4CAF50; color: white; padding: 12px 30px; border: none; cursor: pointer; font-size: 16px; border-radius: 4px; margin: 10px 0; }
        button:hover { background: #45a049; }
        button:disabled { background: #ccc; cursor: not-allowed; }
        .result { background: #f9f9f9; padding: 15px; margin-top: 10px; border-radius: 4px; min-height: 60px; border: 1px solid #ddd; }
        select { padding: 10px; font-size: 14px; margin: 10px 5px; border: 1px solid #ddd; border-radius: 4px; min-width: 150px; }
        .status { padding: 12px; background: #4CAF50; color: white; border-radius: 4px; margin-bottom: 20px; text-align: center; }
        .info { background: #e3f2fd; padding: 12px; border-radius: 4px; margin-bottom: 15px; border-left: 4px solid #2196F3; }
        label { font-weight: bold; display: block; margin-bottom: 5px; color: #555; }
        .swap-btn { background: #2196F3; padding: 8px 16px; font-size: 14px; margin: 0 10px; }
        .swap-btn:hover { background: #1976D2; }
    </style>
</head>
<body>
    <div class="status">✓ Multilingual Translation API - READY!</div>
    
    <h1>Translation API</h1>
    <div class="info" id="info">Loading supported languages...</div>
    
    <div class="container">
        <label>Source Language:</label>
        <select id="source"></select>
        <button class="swap-btn" onclick="swapLanguages()">↔ Swap</button>
        <label>Target Language:</label>
        <select id="target"></select>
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
        let supportedLanguages = [];
        
        // Load supported languages on page load
        async function loadLanguages() {
            try {
                const response = await fetch('/languages');
                supportedLanguages = await response.json();
                
                const sourceSelect = document.getElementById('source');
                const targetSelect = document.getElementById('target');
                
                // Populate dropdowns
                supportedLanguages.forEach(lang => {
                    const option1 = new Option(lang.name + ' (' + lang.code + ')', lang.code);
                    const option2 = new Option(lang.name + ' (' + lang.code + ')', lang.code);
                    sourceSelect.add(option1);
                    targetSelect.add(option2);
                });
                
                // Set defaults (en -> hi if available)
                sourceSelect.value = 'en';
                targetSelect.value = supportedLanguages.length > 1 ? supportedLanguages[1].code : supportedLanguages[0].code;
                
                // Update info
                document.getElementById('info').textContent = 
                    `${supportedLanguages.length} languages supported | Unlimited API requests`;
            } catch (error) {
                document.getElementById('info').textContent = 'Error loading languages';
            }
        }
        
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
        
        function swapLanguages() {
            const source = document.getElementById('source');
            const target = document.getElementById('target');
            const temp = source.value;
            source.value = target.value;
            target.value = temp;
        }
        
        // Load languages when page loads
        window.addEventListener('DOMContentLoaded', loadLanguages);
        
        // Allow Enter key to translate
        document.getElementById('input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && e.ctrlKey) {
                translate();
            }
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

@app.route('/detect', methods=['POST'])
def detect_language():
    """
    Language detection endpoint
    Compatible with LibreTranslate API
    """
    try:
        data = request.get_json()
        text = data.get('q', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        if LANG_DETECT_AVAILABLE:
            try:
                from langdetect import detect_langs
                detections = detect_langs(text)
                results = []
                for det in detections[:5]:  # Top 5 matches
                    lang_code = det.lang
                    confidence = det.prob
                    # Only include if we support this language
                    if lang_code in lang_map:
                        results.append({
                            'language': lang_code,
                            'confidence': round(confidence, 4)
                        })
                
                if results:
                    return jsonify(results)
                else:
                    # Default to English if no supported language detected
                    return jsonify([{'language': 'en', 'confidence': 0.5}])
            except:
                return jsonify([{'language': 'en', 'confidence': 0.0}])
        else:
            # No detection available - default to English
            return jsonify([{'language': 'en', 'confidence': 0.0}])
    
    except Exception as e:
        print(f"[ERROR] Detection failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'languages': list(lang_map.keys()),
        'pairs': len(translation_cache)
    })

@app.route('/languages')
def languages():
    """
    List all supported languages
    Compatible with LibreTranslate API
    """
    lang_list = []
    for code, lang_obj in lang_map.items():
        # Get available translation targets for this language
        targets = [pair[1] for pair in translation_cache.keys() if pair[0] == code]
        lang_list.append({
            'code': code,
            'name': lang_obj.name,
            'targets': targets
        })
    return jsonify(lang_list)

@app.route('/frontend/settings')
def frontend_settings():
    """Frontend settings - compatible with LibreTranslate"""
    return jsonify({
        'charLimit': -1,  # Unlimited
        'frontendTimeout': 500,
        'language': {
            'source': {'code': 'en', 'name': 'English'},
            'target': {'code': 'hi', 'name': 'Hindi'}
        },
        'suggestions': False,
        'supportedFilesFormat': [],
        'filesTranslation': False,
        'apiKeys': False
    })

if __name__ == '__main__':
    print("[OK] Flask application created")
    print("=" * 60)
    print("READY TO ACCEPT REQUESTS!")
    print("=" * 60)
    try:
        print(f"Supported languages: {list(lang_map.keys())}")
        print(f"Translation pairs: {len(translation_cache)}")
    except NameError:
        print("Supported languages: en, hi")
        print("Translation pairs: 2")
    print("=" * 60)
    
    # Get configuration from environment
    host = os.environ.get('HOST', '0.0.0.0')  # 0.0.0.0 for external access
    port = int(os.environ.get('PORT', '5000'))
    debug = os.environ.get('DEBUG', 'false').lower() == 'true'
    
    print(f"\nStarting server on http://{host}:{port}")
    print("Press Ctrl+C to stop\n")
    
    if debug:
        # Development server
        app.run(host=host, port=port, debug=True, threaded=True)
    else:
        # Production server with waitress
        try:
            from waitress import serve
            print("[OK] Using waitress production server")
            serve(app, host=host, port=port, threads=4)
        except ImportError:
            print("[WARNING] waitress not installed, using Flask dev server")
            app.run(host=host, port=port, threaded=True)

