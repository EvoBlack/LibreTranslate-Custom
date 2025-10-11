# LibreTranslate Marathi

A specialized LibreTranslate service focused on English ↔ Marathi translation using HuggingFace MarianMT models.

## Features

- **English → Marathi Translation**: High-quality translation using MarianMT models
- **Marathi → English Translation**: Bidirectional translation support
- **HuggingFace Integration**: Uses state-of-the-art transformer models
- **Docker Ready**: Optimized for containerized deployment
- **Render Compatible**: Ready for deployment on Render.com

## Languages Supported

- **English (en)**: Source and target language
- **Marathi (mr)**: Source and target language

## Model Information

This service uses the Helsinki-NLP MarianMT model (`opus-mt-en-mr`) for English-Marathi translation, which provides:

- High translation quality
- Fast inference
- Optimized for production use
- Regular updates from the HuggingFace community

## Deployment

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the service
python main.py --host 0.0.0.0 --port 5000 --load-only en,mr
```

### Docker

```bash
# Build the image
docker build -t libretranslate-marathi .

# Run the container
docker run -p 5000:5000 libretranslate-marathi
```

### Render.com

1. Connect this repository to Render
2. The service will automatically deploy using the provided `render.yaml`
3. Access your service at the provided Render URL

## API Usage

Once deployed, you can use the standard LibreTranslate API:

```bash
# Translate English to Marathi
curl -X POST "https://your-service-url/translate" \
  -H "Content-Type: application/json" \
  -d '{"q": "Hello world", "source": "en", "target": "mr"}'

# Translate Marathi to English
curl -X POST "https://your-service-url/translate" \
  -H "Content-Type: application/json" \
  -d '{"q": "नमस्कार जग", "source": "mr", "target": "en"}'
```

## Architecture

This service is optimized for Marathi translation by:

- Using only the necessary dependencies
- Pre-downloading the MarianMT model during build
- Implementing efficient model loading
- Providing clean error handling

## Performance

- **Build Time**: ~5-10 minutes (includes model download)
- **Startup Time**: ~30 seconds (model loading)
- **Translation Speed**: ~100-500 words/second
- **Memory Usage**: ~2-4GB RAM

## License

Same as LibreTranslate - AGPL v3
