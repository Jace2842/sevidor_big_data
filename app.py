from flask import Flask, request, session, jsonify, make_response, render_template_string
from datetime import timedelta
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "CHANGE_ME_IN_PRODUCTION_2024")
app.permanent_session_lifetime = timedelta(minutes=20)

# Configuración de cookies (ajustable según el entorno)
FORCE_SECURE = os.environ.get("FORCE_SECURE_COOKIES", "false").lower() == "true"

def set_cookie_flags(resp):
    """
    Forzar flags de seguridad en las cookies de sesión
    """
    if FORCE_SECURE:
        # Configurar cookies seguras cuando está detrás de HTTPS
        resp.set_cookie(
            app.session_cookie_name,
            session.get(app.session_cookie_name, ''),
            secure=True,
            httponly=True,
            samesite='Lax'
        )
    return resp

@app.route("/")
def index():
    """Página principal con interfaz HTML"""
    html_content = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Práctica Seguridad Web</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 800px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                padding: 30px;
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
                text-align: center;
            }
            .subtitle {
                text-align: center;
                color: #666;
                margin-bottom: 30px;
            }
            .section {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 8px;
                margin-bottom: 20px;
                border-left: 4px solid #667eea;
            }
            .section h2 {
                color: #667eea;
                margin-bottom: 15px;
                font-size: 1.3em;
            }
            .form-group {
                margin-bottom: 15px;
            }
            label {
                display: block;
                margin-bottom: 5px;
                color: #333;
                font-weight: 600;
            }
            input[type="text"] {
                width: 100%;
                padding: 10px;
                border: 2px solid #ddd;
                border-radius: 5px;
                font-size: 14px;
                transition: border-color 0.3s;
            }
            input[type="text"]:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                background: #667eea;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 14px;
                font-weight: 600;
                transition: background 0.3s;
                margin-right: 10px;
            }
            button:hover {
                background: #5568d3;
            }
            button.danger {
                background: #dc3545;
            }
            button.danger:hover {
                background: #c82333;
            }
            button.warning {
                background: #ffc107;
            }
            button.warning:hover {
                background: #e0a800;
            }
            .response {
                margin-top: 15px;
                padding: 15px;
                border-radius: 5px;
                display: none;
                word-wrap: break-word;
            }
            .response.success {
                background: #d4edda;
                border: 1px solid #c3e6cb;
                color: #155724;
            }
            .response.error {
                background: #f8d7da;
                border: 1px solid #f5c6cb;
                color: #721c24;
            }
            .response.info {
                background: #d1ecf1;
                border: 1px solid #bee5eb;
                color: #0c5460;
            }
            .status {
                text-align: center;
                padding: 10px;
                border-radius: 5px;
                margin-bottom: 20px;
                font-weight: 600;
            }
            .status.logged-in {
                background: #d4edda;
                color: #155724;
            }
            .status.logged-out {
                background: #f8d7da;
                color: #721c24;
            }
            pre {
                background: #2d2d2d;
                color: #f8f8f2;
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
                font-size: 12px;
            }
            .protocol-info {
                text-align: center;
                padding: 10px;
                background: #e7f3ff;
                border-radius: 5px;
                margin-bottom: 20px;
                font-weight: 600;
                color: #004085;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔐 Práctica de Seguridad Web</h1>
            <p class="subtitle">Demostración de Endpoints Seguros e Inseguros</p>
            
            <div class="protocol-info" id="protocolInfo">
                Protocolo actual: <span id="currentProtocol"></span>
            </div>

            <div class="status logged-out" id="status">
                Estado: No autenticado
            </div>

            <!-- Sección de Login -->
            <div class="section">
                <h2>🔑 Autenticación</h2>
                <div class="form-group">
                    <label for="username">Nombre de usuario:</label>
                    <input type="text" id="username" placeholder="Ingresa tu usuario (ej: alice)">
                </div>
                <button onclick="login()">Iniciar Sesión</button>
                <button onclick="logout()" class="danger">Cerrar Sesión</button>
                <div class="response" id="loginResponse"></div>
            </div>

            <!-- Sección Endpoint Inseguro -->
            <div class="section">
                <h2>⚠️ Endpoint Inseguro</h2>
                <p style="margin-bottom: 15px; color: #666;">
                    Este endpoint NO requiere autenticación y puede transmitirse por HTTP sin cifrar.
                </p>
                <button onclick="testInseguro()" class="warning">Probar /inseguro</button>
                <div class="response" id="inseguroResponse"></div>
            </div>

            <!-- Sección Endpoint Seguro -->
            <div class="section">
                <h2>✅ Endpoint Seguro</h2>
                <p style="margin-bottom: 15px; color: #666;">
                    Este endpoint requiere autenticación y debería usarse solo con HTTPS.
                </p>
                <button onclick="testSeguro()">Probar /seguro</button>
                <div class="response" id="seguroResponse"></div>
            </div>

            <!-- Sección de Información -->
            <div class="section">
                <h2>📊 Información de Cookies</h2>
                <button onclick="showCookies()">Ver Cookies Actuales</button>
                <div class="response" id="cookiesInfo"></div>
                <p style="margin-top: 15px; color: #666; font-size: 14px;">
                    <strong>Nota:</strong> Abre las DevTools de tu navegador (F12) → Application → Cookies 
                    para ver los atributos Secure, HttpOnly y SameSite.
                </p>
            </div>
        </div>

        <script>
            // Detectar protocolo actual
            document.getElementById('currentProtocol').textContent = window.location.protocol === 'https:' ? 
                '🔒 HTTPS (Seguro)' : '⚠️ HTTP (Inseguro)';

            function updateStatus(user = null) {
                const statusDiv = document.getElementById('status');
                if (user) {
                    statusDiv.textContent = `Estado: Autenticado como ${user}`;
                    statusDiv.className = 'status logged-in';
                } else {
                    statusDiv.textContent = 'Estado: No autenticado';
                    statusDiv.className = 'status logged-out';
                }
            }

            function showResponse(elementId, message, type = 'info') {
                const responseDiv = document.getElementById(elementId);
                responseDiv.textContent = typeof message === 'object' ? 
                    JSON.stringify(message, null, 2) : message;
                responseDiv.className = `response ${type}`;
                responseDiv.style.display = 'block';
            }

            async function login() {
                const username = document.getElementById('username').value;
                if (!username) {
                    showResponse('loginResponse', 'Por favor ingresa un nombre de usuario', 'error');
                    return;
                }

                try {
                    const response = await fetch('/login', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                        body: `user=${encodeURIComponent(username)}`
                    });

                    const data = await response.json();
                    
                    if (response.ok) {
                        showResponse('loginResponse', `✓ Login exitoso para: ${data.user}`, 'success');
                        updateStatus(data.user);
                    } else {
                        showResponse('loginResponse', `Error: ${data.error}`, 'error');
                    }
                } catch (error) {
                    showResponse('loginResponse', `Error de conexión: ${error.message}`, 'error');
                }
            }

            async function logout() {
                try {
                    const response = await fetch('/logout', { method: 'POST' });
                    const data = await response.json();
                    
                    if (response.ok) {
                        showResponse('loginResponse', '✓ Sesión cerrada correctamente', 'success');
                        updateStatus();
                    }
                } catch (error) {
                    showResponse('loginResponse', `Error: ${error.message}`, 'error');
                }
            }

            async function testInseguro() {
                try {
                    const response = await fetch('/inseguro');
                    const data = await response.json();
                    
                    const message = `Estado: ${response.status}\n` +
                                  `Protocolo usado: ${window.location.protocol}\n` +
                                  `Respuesta: ${JSON.stringify(data, null, 2)}`;
                    
                    showResponse('inseguroResponse', message, 'info');
                } catch (error) {
                    showResponse('inseguroResponse', `Error: ${error.message}`, 'error');
                }
            }

            async function testSeguro() {
                try {
                    const response = await fetch('/seguro');
                    const data = await response.json();
                    
                    const message = `Estado: ${response.status}\n` +
                                  `Protocolo usado: ${window.location.protocol}\n` +
                                  `Respuesta: ${JSON.stringify(data, null, 2)}`;
                    
                    if (response.ok) {
                        showResponse('seguroResponse', message, 'success');
                    } else {
                        showResponse('seguroResponse', message, 'error');
                    }
                } catch (error) {
                    showResponse('seguroResponse', `Error: ${error.message}`, 'error');
                }
            }

            function showCookies() {
                const cookies = document.cookie;
                const message = cookies ? 
                    `Cookies presentes:\n${cookies}` : 
                    'No hay cookies disponibles para JavaScript (probablemente HttpOnly está activo)';
                showResponse('cookiesInfo', message, 'info');
            }
        </script>
    </body>
    </html>
    """
    return render_template_string(html_content)

@app.route("/login", methods=["POST"])
def login():
    """Endpoint de login - establece sesión"""
    user = request.form.get("user")
    if not user:
        return jsonify({"error": "Usuario requerido"}), 400
    
    session.permanent = True
    session["user"] = user
    
    resp = make_response(jsonify({"ok": True, "user": user}))
    
    # Si FORCE_SECURE está activo, aplicar flags de seguridad
    if FORCE_SECURE:
        resp.set_cookie(
            app.session_cookie_name,
            secure=True,
            httponly=True,
            samesite='Lax'
        )
    
    return resp

@app.route("/logout", methods=["POST"])
def logout():
    """Endpoint de logout - limpia sesión"""
    session.clear()
    return jsonify({"ok": True})

@app.route("/inseguro")
def inseguro():
    """
    Endpoint INSEGURO:
    - No requiere autenticación
    - Expone información sensible
    - Puede transmitirse por HTTP (texto plano)
    """
    return jsonify({
        "debug": True,
        "message": "Este endpoint no requiere sesión y puede ir por HTTP",
        "warning": "La información viaja SIN CIFRAR si se usa HTTP",
        "sensitive_data": {
            "server_version": "Flask/3.0",
            "internal_ip": "192.168.1.100",
            "database": "mysql://localhost:3306"
        }
    })

@app.route("/seguro")
def seguro():
    """
    Endpoint SEGURO:
    - Requiere autenticación (sesión válida)
    - Valida que se use HTTPS
    - Solo accesible con credenciales
    """
    # Verificar autenticación
    if "user" not in session:
        return jsonify({
            "error": "No autorizado - se requiere login",
            "hint": "Usa /login primero"
        }), 401
    
    # Verificar que se esté usando HTTPS
    # En producción con NGINX, revisar X-Forwarded-Proto
    scheme = request.headers.get("X-Forwarded-Proto", request.scheme)
    
    if scheme != "https":
        return jsonify({
            "error": "Este endpoint solo está disponible por HTTPS",
            "current_scheme": scheme,
            "hint": "Accede mediante https:// como https://ejemplo.local"
        }), 400
    
    # Todo OK - devolver contenido protegido
    return jsonify({
        "secret": "Contenido confidencial solo para usuarios autenticados",
        "user": session.get("user"),
        "data": {
            "account_balance": 10000,
            "private_key": "-----BEGIN PRIVATE KEY-----",
            "api_token": "sk-1234567890abcdef"
        }
    })

@app.route("/status")
def status():
    """Endpoint para verificar estado de la sesión"""
    if "user" in session:
        return jsonify({
            "authenticated": True,
            "user": session.get("user"),
            "scheme": request.headers.get("X-Forwarded-Proto", request.scheme)
        })
    return jsonify({"authenticated": False})

if __name__ == "__main__":
    # Para desarrollo local (NO usar en producción)
    app.run(host="127.0.0.1", port=8000, debug=True)