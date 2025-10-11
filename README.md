# Simple Translation API

A lightweight, production-ready translation API using Argos Translate models. Supports unlimited API requests for external applications.

## Features

- **Multilingual Support**: Dynamically loads all installed Argos translation models
- **Auto Language Detection**: Automatically detects source language when set to 'auto'
- **Production Ready**: Uses Waitress WSGI server for production deployment
- **Docker Support**: Easy containerization with customizable language models
- **CORS Enabled**: Ready for external API requests from web applications
- **No Rate Limiting**: Unlimited translation requests

## Quick Start

### Windows (Local Development)

1. **Install**:
   ```bash
   install.bat
   ```

2. **Run**:
   ```bash
   run.bat                    # Development mode
   run_production.bat         # Production mode
   ```

### Docker

1. **Build with default languages (English-Hindi)**:
   ```bash
   docker build -t translate-api .
   docker run -p 5000:5000 translate-api
   ```

2. **Build with custom languages**:
   ```bash
   docker build --build-arg INSTALL_LANGUAGES=en,hi,mr,es,fr -t translate-api .
   docker run -p 5000:5000 translate-api
   ```

3. **Docker Compose**:
   ```bash
   docker-compose -f docker-compose-simple.yml up
   ```

## API Endpoints

### Translate Text
```http
POST /translate
Content-Type: application/json

{
  "q": "Hello world",
  "source": "en",
  "target": "hi"
}
```

### Auto-detect Language
```http
POST /translate
Content-Type: application/json

{
  "q": "Hola mundo",
  "source": "auto",
  "target": "en"
}
```

### List Supported Languages
```http
GET /languages
```

### Health Check
```http
GET /health
```

### Language Detection
```http
POST /detect
Content-Type: application/json

{
  "q": "Hello world"
}
```

## Supported Languages

The API automatically supports all installed Argos translation models. Common language codes:

- `en` - English
- `hi` - Hindi  
- `es` - Spanish
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `ru` - Russian
- `ja` - Japanese
- `ko` - Korean
- `zh` - Chinese

## Configuration

Environment variables:

- `HOST` - Server host (default: 0.0.0.0)
- `PORT` - Server port (default: 5000)
- `DEBUG` - Debug mode (default: false)

## Production Deployment

The API is designed for production use with:

- **Waitress WSGI Server**: Handles multiple concurrent requests
- **CORS Support**: Allows requests from any origin
- **Health Checks**: Docker health monitoring
- **No Rate Limiting**: Unlimited translation requests
- **Model Pre-loading**: All models loaded at startup

## Web Interface

Access `http://localhost:5000` for a simple web interface to test translations.

## License

MIT License - See LICENSE file for details.