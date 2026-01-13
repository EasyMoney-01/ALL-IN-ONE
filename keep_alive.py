from flask import Flask, jsonify
import threading
import time
import requests

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "bot": "running"}), 200

@app.route('/', methods=['GET'])
def home():
    return jsonify({"message": "CyberSecurity Bot is running"}), 200

def run_flask():
    app.run(host='0.0.0.0', port=8000, debug=False, use_reloader=False)

def keep_alive():
    threading.Thread(target=run_flask, daemon=True).start()

def self_ping(url):
    while True:
        try:
            time.sleep(840)
            requests.get(url, timeout=10)
            print(f"Keep-alive ping sent to {url}")
        except Exception as e:
            print(f"Keep-alive error: {e}")
