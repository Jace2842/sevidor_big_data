#!/bin/bash

echo "========================================"
echo "Iniciando aplicación Flask con Gunicorn"
echo "========================================"
echo ""

# Activar entorno virtual
source venv_wsl/bin/activate

# Configurar variable de entorno para cookies seguras (opcional)
# export FORCE_SECURE_COOKIES=true

echo "Ejecutando Gunicorn en http://127.0.0.1:8000"
echo "Presiona Ctrl+C para detener"
echo ""

# Ejecutar Gunicorn
# -w 4: 4 workers
# -b 127.0.0.1:8000: bind a localhost puerto 8000
# --access-logfile -: logs a consola
# --error-logfile -: logs de error a consola
# app:app: modulo:aplicacion
gunicorn -w 4 -b 127.0.0.1:8000 --access-logfile - --error-logfile - app:app