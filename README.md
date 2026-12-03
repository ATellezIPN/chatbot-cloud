# Chatbot Cloud
Práctica educativa: Flask + IBM watsonx Orchestrate (API v2, IAM) + Azure Ubuntu 24.04.

## Prueba local en Windows (PowerShell)
Desde la carpeta del proyecto:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```
Completa API Key, Service URL y Live Environment ID con tus propios valores. Genera una clave Flask con `python -c "import secrets; print(secrets.token_hex(32))"` y colócala en FLASK_SECRET_KEY. No publiques .env. No sobrescribas un .env existente.
```powershell
.\.venv\Scripts\python.exe app.py
```
Abre http://127.0.0.1:5000. Prueba saludo, contraseña, Wi-Fi, correo, soporte, despedida, entradas desconocidas y reinicio.

## Ubuntu (preparación para Azure)
```bash
bash instalar.sh
nano .env
.venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 app:app
```
Usa una FLASK_SECRET_KEY estable y privada antes de iniciar Gunicorn. El script instala dependencias; no modifica sitios Nginx ni crea servicios automáticamente.
Para una prueba temporal, configura Nginx en un sitio dedicado con `location / { proxy_pass http://127.0.0.1:8000; proxy_set_header Host $host; }`, valida con `sudo nginx -t` y recarga. El servicio systemd, HTTPS y reglas de red se validarán en la fase Azure. No expongas el servidor Flask de desarrollo. No uses datos personales en una demo HTTP.

## Seguridad y alcance
No se modifican cuentas reales. Cada navegador conserva su identificador de sesión IBM en una cookie firmada. La clave IBM permanece en el servidor. El mensaje inicial de la interfaz es local. Las respuestas no textuales se sustituyen por una indicación genérica si no hay texto. El proyecto es una demo; antes de un acceso público sostenido añade HTTPS, controles de acceso y límites de solicitudes para proteger la cuota IBM.
