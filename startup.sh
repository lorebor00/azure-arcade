#!/bin/bash
# Script di avvio per Azure App Service (Linux)
gunicorn --bind=0.0.0.0:8000 --timeout 600 --workers 2 app:app
