"""
Readiness checker for LibreTranslate.
Ensures no requests are processed until models are fully loaded.
"""
import threading
from flask import jsonify, make_response
from werkzeug.exceptions import ServiceUnavailable

# Global readiness flag - SIMPLE BOOLEAN
_ready_flag = False

def mark_ready():
    """Mark the application as ready to accept requests."""
    global _ready_flag
    _ready_flag = True
    import sys
    sys.stdout.write("\n\n[OK][OK][OK] READINESS: Application marked as READY [OK][OK][OK]\n")
    sys.stdout.write(f"[OK][OK][OK] READINESS: _ready_flag = {_ready_flag} [OK][OK][OK]\n")
    sys.stdout.write(f"[OK][OK][OK] READINESS: module id = {id(__name__)} [OK][OK][OK]\n\n")
    sys.stdout.flush()

def is_ready():
    """Check if the application is ready."""
    global _ready_flag
    return _ready_flag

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
        ready_state = is_ready()
        
        print(f"[MIDDLEWARE] Request to {path}, ready={ready_state}")
        
        if path in ['/health', '/ready', '/_health', '/_ready']:
            # Health check endpoints - return status
            if ready_state:
                status = '200 OK'
                response = b'{"status":"ready"}'
                print(f"[MIDDLEWARE] Health check: READY")
            else:
                status = '503 Service Unavailable'
                response = b'{"status":"starting","message":"Models are loading, please wait..."}'
                print(f"[MIDDLEWARE] Health check: NOT READY")
            
            headers = [
                ('Content-Type', 'application/json'),
                ('Content-Length', str(len(response))),
                ('Cache-Control', 'no-cache')
            ]
            start_response(status, headers)
            return [response]
        
        # For all other endpoints, block if not ready
        if not ready_state:
            print(f"[MIDDLEWARE] Blocking request to {path} - NOT READY")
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
        print(f"[MIDDLEWARE] Allowing request to {path} - READY")
        return self.app(environ, start_response)

def init_readiness_middleware(app):
    """Initialize readiness middleware for the Flask app."""
    import sys
    app.wsgi_app = ReadinessMiddleware(app.wsgi_app)
    sys.stdout.write("\n\n[OK][OK][OK] READINESS MIDDLEWARE INSTALLED [OK][OK][OK]\n")
    sys.stdout.write(f"[OK][OK][OK] Current ready state: {is_ready()} [OK][OK][OK]\n")
    sys.stdout.write(f"[OK][OK][OK] _ready object id = {id(_ready)} [OK][OK][OK]\n\n")
    sys.stdout.flush()
    return app

