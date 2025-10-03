#!/bin/bash

echo "========================================"
echo "Configuración de Práctica de Seguridad Web"
echo "========================================"
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 no está instalado"
    echo "Instalar con: sudo apt update && sudo apt install python3 python3-pip python3-venv"
    exit 1
fi

echo "[1/6] Creando entorno virtual..."
python3 -m venv venv_wsl

echo "[2/6] Activando entorno virtual..."
source venv_wsl/bin/activate

echo "[3/6] Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt

echo "[4/6] Creando carpeta para certificados..."
mkdir -p cert

echo "[5/6] Generando certificado autofirmado..."
openssl req -x509 -newkey rsa:4096 -nodes \
    -out cert/ejemplo.crt \
    -keyout cert/ejemplo.key \
    -days 365 \
    -subj "/C=ES/ST=Madrid/L=Madrid/O=Universidad/CN=localhost"

if [ $? -eq 0 ]; then
    echo "✓ Certificado generado exitosamente"
else
    echo "ERROR: No se pudo generar el certificado"
    exit 1
fi

echo "[6/6] Dando permisos de ejecución a scripts..."
chmod +x run_flask.sh
chmod +x test_curl.sh

echo ""
echo "========================================"
echo "CONFIGURACIÓN COMPLETADA!"
echo "========================================"
echo ""
echo "SIGUIENTES PASOS:"
echo "========================================"
echo "1. Editar hosts en Windows:"
echo "   C:\\Windows\\System32\\drivers\\etc\\hosts"
echo "   Agregar: 127.0.0.1 ejemplo.local"
echo ""
echo "2. Ejecutar la aplicación Flask:"
echo "   ./run_flask.sh"
echo ""
echo "3. Configurar NGINX (en Windows):"
echo "   - Copiar certificados a C:\\nginx\\cert\\"
echo "   - Copiar nginx.conf"
echo "   - Reiniciar NGINX"
echo ""
echo "4. Acceder a:"
echo "   HTTP:  http://ejemplo.local"
echo "   HTTPS: https://ejemplo.local"
echo "========================================"