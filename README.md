# Simple Translation API

**English ↔ Hindi Translation using Argos Translate**

A lightweight, reliable translation API that **actually works** with no 503 errors.

## Features

✅ **English ↔ Hindi Translation**  
✅ **Built-in Web UI**  
✅ **REST API**  
✅ **No Complex Dependencies**  
✅ **Pre-loaded Models** (instant response)  
✅ **Docker Ready**  

## Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements-simple.txt

# Install translation models
python scripts/install_models.py --load_only_lang_codes en,hi

# Run the server
python simple_translate_app.py
```

Open **http://127.0.0.1:5000** in your browser!

### Docker

```bash
# Build
docker build -t simple-translate .

# Run
docker run -p 5000:5000 simple-translate
```

## API Usage

### Translate Text

**Endpoint:** `POST /translate`

**Request:**
```json
{
  "q": "Hello world",
  "source": "en",
  "target": "hi"
}
```

**Response:**
```json
{
  "translatedText": "हैलो वर्ल्ड"
}
```

**Example (curl):**
```bash
curl -X POST http://localhost:5000/translate \
  -H "Content-Type: application/json" \
  -d '{"q":"Hello world","source":"en","target":"hi"}'
```

**Example (PowerShell):**
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/translate" `
  -Method POST `
  -Headers @{"Content-Type"="application/json"} `
  -Body '{"q":"Hello","source":"en","target":"hi"}'
```

### Health Check

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "ok",
  "languages": ["en", "hi"]
}
```

### List Languages

**Endpoint:** `GET /languages`

**Response:**
```json
[
  {"code": "en", "name": "English"},
  {"code": "hi", "name": "Hindi"}
]
```

## Why This Solution?

We tried using LibreTranslate but encountered persistent 503 errors due to its complex architecture (WSGI middleware, blueprints, multiple layers).

**This simple solution:**
- ✅ Loads models **before** Flask starts
- ✅ Clean, readable code (~200 lines)
- ✅ No mysterious middleware issues
- ✅ **Just works!**

## Project Structure

```
.
├── simple_translate_app.py   # Main application
├── Dockerfile                 # Docker configuration
├── requirements-simple.txt    # Python dependencies
├── scripts/
│   └── install_models.py     # Model installation script
└── legacy/                    # Old LibreTranslate files (archived)
```

## Deployment

### Render / Heroku / Railway

1. Create new web service
2. Build command: `pip install -r requirements-simple.txt && python scripts/install_models.py --load_only_lang_codes en,hi`
3. Start command: `python simple_translate_app.py`
4. Port: 5000

### AWS / GCP / Azure

Use the provided `Dockerfile` for containerized deployment.

## Troubleshooting

### Models Not Found

```bash
# Install models manually
python scripts/install_models.py --load_only_lang_codes en,hi

# Verify installation
python -c "from argostranslate import translate; print([str(l) for l in translate.get_installed_languages()])"
```

### Port Already in Use

Change the port in `simple_translate_app.py`:
```python
app.run(host='127.0.0.1', port=5001)  # Change 5000 to 5001
```

## License

Based on LibreTranslate (AGPL-3.0), simplified for reliability.

## Contributing

Found a bug? Have a feature request? Open an issue!

---

**Made with ❤️ for reliable translation services**
