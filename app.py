from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def create_app() -> Flask:
    app = Flask(__name__)

    # Configure JSON responses
    app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True
    app.config['JSON_SORT_KEYS'] = False

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    logger = logging.getLogger(__name__)
    logger.info("Starting Flask application setup")

    base_dir = Path(__file__).resolve().parent

    @app.route('/')
    def serve_smoke_test():
        try:
            return send_from_directory(base_dir, 'test_index.html')
        except Exception as e:
            logger.error(f"Error serving smoke test HTML: {e}")
            return "Smoke test page not found.", 404

    @app.route('/api/health')
    def health_check():
        return jsonify({"status": "ok"})

    logger.info("Flask application setup complete")
    return app

def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def parse_cli_args():
    parser = argparse.ArgumentParser(description="Run the Carpool backend Flask server.")
    parser.add_argument('--host', type=str, default='0.0.0.0', help='Host to listen on (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, help='Port to listen on (default: env PREVIEW_SERVER_PORT or PORT or random free port)')
    args = parser.parse_args()
    return args.host, args.port

app = create_app()

if __name__ == "__main__":
    host, port = parse_cli_args()

    # Environment variable overrides
    env_port = os.getenv('PREVIEW_SERVER_PORT') or os.getenv('PORT')
    if port is None:
        if env_port and env_port.isdigit():
            port = int(env_port)
        else:
            port = find_free_port()

    logging.getLogger(__name__).info(f"Starting server on {host}:{port}")
    # Critical: debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)