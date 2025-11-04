from flask import Flask, jsonify
import threading
import time
import uuid
from datetime import datetime, timedelta

app = Flask(__name__)

TOKENS = {}
TOKEN_LIFETIME = 600  # 10 minutes
EXTRA_LIFETIME = 60  # 1 minute for the old token


def generate_token():
    token = str(uuid.uuid4())
    expiration = datetime.utcnow() + timedelta(seconds=TOKEN_LIFETIME)
    TOKENS[token] = expiration
    return token, expiration


def token_cron_job():
    while True:
        new_token, expiration = generate_token()
        print(f"Generated new token: {new_token}, expires at {expiration}")
        time.sleep(TOKEN_LIFETIME)


threading.Thread(target=token_cron_job, daemon=True).start()


@app.route("/token/<token>", methods=["POST"])
def validate_token(token):
    if not token:
        return jsonify({"error": "Token not provided"}), 400

    current_time = datetime.utcnow()
    expiration = TOKENS.get(token)
    expiration_extra = expiration + timedelta(seconds=EXTRA_LIFETIME)

    if expiration and expiration_extra > current_time:
        return jsonify({"valid": True, "expires_at": expiration}), 200

    return jsonify({"valid": False, "error": "Token is invalid or expired"}), 401


@app.route("/token", methods=["GET"])
def get_token():
    current_time = datetime.utcnow()
    active_tokens = {token: exp for token, exp in TOKENS.items() if exp > current_time}
    return jsonify(active_tokens)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
