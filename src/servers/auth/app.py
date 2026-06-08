from flask import Flask, request, jsonify, render_template, make_response, redirect
import jwt
from datetime import datetime, timezone, timedelta

from utils import check_login

app = Flask(__name__)
SECRET = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9eyJzdWIiOiJhZG1pbiIsImlhdCI6MTc3NjE2MDczNiwiZXhwIjoxNzc2MTY0MzM2fQejUq0lhjxsnOhP7kBkdUVo1y60UMEe8LqwbcuOfPDuk"

# Login page
@app.route("/login")
def login():
	return render_template("index.html")

# Authentication
@app.route("/auth", methods=["POST"])
def auth():
	data = request.json

	username = data.get("username")
	password = data.get("password")
	next_url = data.get("next")

	if check_login(username, password) is False:
		return jsonify({ "error": "Invalid credentials" }), 401

	payload = {
		"sub": username,
		"iat": datetime.now(timezone.utc),
		"exp": datetime.now(timezone.utc) + timedelta(seconds=120)
	}

	token = jwt.encode(payload, SECRET, algorithm="HS256")

	response = jsonify({
		"ok": True,
		"redirect": next_url
	})

	response.set_cookie(
		"token",
		token,
		httponly=True,
		secure=True,
		samesite="Lax"
	)

	return response

# Authentication check
@app.route("/auth_check")
def auth_check():
	def verify_token(token):
		try:
			payload = jwt.decode(token, SECRET, algorithms=["HS256"])
			return payload
		except jwt.ExpiredSignatureError:
			return None
		except jwt.InvalidTokenError:
			return None

	token = request.cookies.get("token")

	if not token:
		return "", 401

	if not verify_token(token):
		return "", 401

	return "", 200

if __name__ == "__main__":
	flask_port = int(sys.argv[1]) if len(sys.argv) > 1 else 5001
	app.run(host="0.0.0.0", port=flask_port, debug=False, threaded=True)
