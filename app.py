import os
import secrets
import time
import threading
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, session

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY') or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', MAX_CONTENT_LENGTH=16384)
_lock = threading.Lock()
_token = None
_expires = 0


def headers():
    global _token, _expires
    with _lock:
        if not _token or time.monotonic() >= _expires:
            r = requests.post('https://iam.cloud.ibm.com/identity/token', data={
                'grant_type': 'urn:ibm:params:oauth:grant-type:apikey',
                'apikey': os.environ['WATSON_API_KEY']}, timeout=15)
            r.raise_for_status()
            data = r.json()
            _token = data['access_token']
            _expires = time.monotonic() + max(0, int(data.get('expires_in', 3600))-60)
        return {'Authorization': f'Bearer {_token}'}


def ibm(method, suffix='', **kwargs):
    base = os.environ['WATSON_URL'].rstrip('/')
    env = os.environ['WATSON_LIVE_ENVIRONMENT_ID']
    return requests.request(method, f'{base}/v2/assistants/{env}/sessions{suffix}',
        headers=headers(), params={'version': os.getenv('WATSON_API_VERSION', '2021-11-27')},
        timeout=25, **kwargs)


def create_session():
    r = ibm('POST', json={})
    r.raise_for_status()
    session['ibm_session'] = r.json()['session_id']
    return session['ibm_session']


@app.get('/')
def index():
    return render_template('index.html')


@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True)
    message = data.get('message') if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip() or len(message) > 2000:
        return jsonify(error='Escribe un mensaje de 1 a 2000 caracteres.'), 400
    try:
        sid = session.get('ibm_session') or create_session()
        body = {'input': {'message_type': 'text', 'text': message.strip()}}
        r = ibm('POST', f'/{sid}/message', json=body)
        if r.status_code in (404, 410):
            sid = create_session()
            r = ibm('POST', f'/{sid}/message', json=body)
        r.raise_for_status()
        texts = [x['text'] for x in r.json().get('output', {}).get('generic', [])
                 if x.get('response_type') == 'text' and isinstance(x.get('text'), str) and x['text'].strip()]
        return jsonify(reply='\n\n'.join(texts) or 'No pude interpretar tu mensaje. Intenta reformular tu consulta de soporte técnico.')
    except (requests.RequestException, KeyError, ValueError) as exc:
        app.logger.warning('Error IBM: %s', type(exc).__name__)
        if getattr(exc, 'response', None) is not None:
            app.logger.warning('Codigo HTTP IBM: %s', exc.response.status_code)
            app.logger.warning('URL solicitada: %s', exc.response.url)
            app.logger.warning('Metodo HTTP: %s', exc.response.request.method)
            app.logger.warning('Respuesta IBM: %s', exc.response.text)
        return jsonify(error='No se pudo comunicar con IBM. Intenta nuevamente.'), 502


@app.post('/api/reset')
def reset():
    sid = session.pop('ibm_session', None)
    if sid:
        try:
            ibm('DELETE', f'/{sid}')
        except (requests.RequestException, KeyError, ValueError):
            pass
    return jsonify(ok=True)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
