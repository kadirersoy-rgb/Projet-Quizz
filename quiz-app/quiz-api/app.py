import os
import hashlib
import hmac

from flask import Flask, request
from flask_cors import CORS
from dotenv import load_dotenv
from jwt_utils import build_token, decode_token, JwtError
from questions import (
    add_question,
    get_question_by_id,
    get_question_by_position,
    delete_question,
    delete_all_questions,
    update_question
)
from question_model import Question
from question_serializer import json_to_question, question_to_json
from participations import (
    add_participation,
    clear_participations,
    get_quiz_info
)
from database import initialize_database

# Charger les variables du fichier .env
load_dotenv()

app = Flask(__name__)
CORS(app)

initialize_database()

def is_authenticated():
    authorization = request.headers.get("Authorization")

    if not authorization or not authorization.startswith("Bearer "):
        return False

    token = authorization.split(" ", 1)[1]

    try:
        return decode_token(token) == "quiz-app-admin"

    except JwtError:
        return False

@app.route('/questions', methods=['POST'])
def PostQuestion():

    if not is_authenticated():
        return "Unauthorized", 401

    # Récupérer les informations de la question
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return {"error": "Invalid JSON"}, 400

    title = payload.get('title')
    text = payload.get('text')
    image = payload.get('image')
    position = payload.get('position')

    if not isinstance(title, str) or not isinstance(text, str):
        return {"error": "Invalid question"}, 400

    try:
        question = json_to_question(payload)
        question_id = add_question(question)
    except ValueError as e:
        return {"error": str(e)}, 400

    return {"id": question_id}, 200


@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
    return get_quiz_info(), 200


@app.route('/login', methods=['POST'])
def Login():
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return "Unauthorized", 401

    password = payload.get("password")

    if not isinstance(password, str):
        return "Unauthorized", 401

    # Calculer le hash MD5 du mot de passe reçu
    hashed = hashlib.md5(password.encode("UTF-8")).digest()

    # Récupérer le hash attendu depuis .env
    expected_hash = os.getenv("ADMIN_PASSWORD_MD5")

    if not expected_hash:
        return {"error": "Admin password not configured"}, 500

    try:
        expected_hash_bytes = bytes.fromhex(expected_hash)
    except ValueError:
        return {"error": "Invalid admin password configuration"}, 500

    # Comparer les deux hash
    if hmac.compare_digest(hashed, expected_hash_bytes):
        token = build_token()
        return {"token": token}, 200

    return "Unauthorized", 401


@app.route('/')
def hello_world():
    x = 'world'
    return f"Hello, {x}"



@app.route('/questions/<int:question_id>', methods=['GET'])
def GetQuestionById(question_id):
    question = get_question_by_id(question_id)

    if question is None:
        return "Not Found", 404

    return question_to_json(question), 200


@app.route('/questions', methods=['GET'])
def GetQuestionByPosition():
    position = request.args.get('position', type=int)

    if position is None:
        return {"error": "Invalid position"}, 400

    question = get_question_by_position(position)

    if question is None:
        return "Not Found", 404

    return question_to_json(question), 200


@app.route('/questions/<int:question_id>', methods=['DELETE'])
def DeleteQuestion(question_id):

    if not is_authenticated():
        return "Unauthorized", 401

    deleted = delete_question(question_id)

    if not deleted:
        return "Not Found", 404

    return "", 204


@app.route('/questions/all', methods=['DELETE'])
def DeleteAllQuestions():

    if not is_authenticated():
        return "Unauthorized", 401

    delete_all_questions()

    return "", 204


@app.route('/questions/<int:question_id>', methods=['PUT'])
def UpdateQuestion(question_id):

    if not is_authenticated():
        return "Unauthorized", 401

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return {"error": "Invalid JSON"}, 400

    title = payload.get("title")
    text = payload.get("text")

    if not isinstance(title, str) or not isinstance(text, str):
        return {"error": "Invalid question"}, 400

    question = json_to_question(payload)

    try:
        updated = update_question(question_id, question)

    except ValueError as e:
        return {"error": str(e)}, 400

    if not updated:
        return "Not Found", 404

    return "", 204


@app.route('/participations', methods=['POST'])
def PostParticipation():

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return {"error": "Invalid JSON"}, 400

    player_name = payload.get("playerName")
    answers = payload.get("answers")

    try:
        result = add_participation(player_name, answers)

    except ValueError as e:
        return {"error": str(e)}, 400

    return result, 200


@app.route('/participations/all', methods=['DELETE'])
def DeleteAllParticipations():

    if not is_authenticated():
        return "Unauthorized", 401

    clear_participations()

    return "", 204


@app.route('/rebuild-db', methods=['POST'])
def RebuildDb():

    if not is_authenticated():
        return "Unauthorized", 401

    initialize_database(reset=True)

    return "Ok", 200


if __name__ == "__main__":
    app.run()
