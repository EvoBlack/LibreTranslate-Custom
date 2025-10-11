"""
Readiness checker for LibreTranslate.
Ensures no requests are processed until models are fully loaded.
"""
import threading
from flask import jsonify, make_response
from werkzeug.exceptions import ServiceUnavailable

# Global readiness flag
_ready = threading.Event()
_models_loaded = False

def mark_ready():
    """Mark the application as ready to accept requests."""
    global _models_loaded
    _models_loaded = True
    _ready.set()
    print("✓ Application marked as READY - accepting requests")

def is_ready():
    """Check if the application is ready."""
    return _ready.is_set()

def wait_until_ready(timeout=120):
    """Wait until the application is ready."""
    return _ready.wait(timeout=timeout)

class ReadinessMiddleware:
    """
    WSGI middleware that blocks ALL requests until application is ready.
    This prevents 503 errors by not accepting requests during startup.
    """
    def __init__(self, app):
        self.app = app
        
    def __call__(self, environ, start_response):
        # Allow health check endpoint even when not ready
        path = environ.get('PATH_INFO', '')
        
        if path in ['/health', '/ready', '/_health', '/_ready']:
            # Health check endpoints - return status
            if is_ready():
                status = '200 OK'
                response = b'{"status":"ready"}'
            else:
                status = '503 Service Unavailable'
                response = b'{"status":"starting","message":"Models are loading, please wait..."}'
            
            headers = [
                ('Content-Type', 'application/json'),
                ('Content-Length', str(len(response))),
                ('Cache-Control', 'no-cache')
            ]
            start_response(status, headers)
            return [response]
        
        # For all other endpoints, block if not ready
        if not is_ready():
            status = '503 Service Unavailable'
            response = b'{"error":"Service is starting, models are loading. Please wait and try again.","ready":false}'
            headers = [
                ('Content-Type', 'application/json'),
                ('Content-Length', str(len(response))),
                ('Retry-After', '10'),
                ('Cache-Control', 'no-cache')
            ]
            start_response(status, headers)
            return [response]
        
        # Application is ready, process request normally
        return self.app(environ, start_response)

def init_readiness_middleware(app):
    """Initialize readiness middleware for the Flask app."""
    app.wsgi_app = ReadinessMiddleware(app.wsgi_app)
    print("✓ Readiness middleware installed")
    return app

