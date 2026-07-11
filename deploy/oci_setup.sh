#!/bin/bash
# ---------------------------------------------------------------------------
# Script de instalación en una instancia OCI Compute (Ubuntu 22.04 / 24.04).
# Correr como: bash deploy/oci_setup.sh
#
# Antes de correrlo:
#   1. Cloná este repo en la instancia: git clone <URL_DEL_REPO> && cd alura-agente-logistica
#   2. Creá el archivo .env con tu GOOGLE_API_KEY (ver .env.example)
#   3. En la consola de OCI, abrí el puerto 8501 en la Security List / NSG
#      de la subred (Ingress Rule: 0.0.0.0/0, TCP, puerto 8501)
# ---------------------------------------------------------------------------
set -e

echo ">> Actualizando paquetes..."
sudo apt-get update -y

echo ">> Instalando Docker si no está presente..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker "$USER"
fi

echo ">> Abriendo el puerto 8501 en el firewall local (iptables) de la instancia..."
sudo iptables -I INPUT -p tcp --dport 8501 -j ACCEPT || true
# Persistir la regla (Ubuntu con netfilter-persistent, si está disponible)
sudo netfilter-persistent save 2>/dev/null || true

echo ">> Construyendo la imagen Docker..."
sudo docker build -t alura-agente-logistica .

echo ">> Levantando el contenedor..."
sudo docker rm -f alura-agente-logistica 2>/dev/null || true
sudo docker run -d \
    --name alura-agente-logistica \
    --restart unless-stopped \
    --env-file .env \
    -p 8501:8501 \
    alura-agente-logistica

echo ">> Listo. La aplicación debería estar disponible en:"
echo "   http://<IP_PUBLICA_DE_LA_INSTANCIA>:8501"
echo ">> Recordá también abrir el puerto 8501 en la Security List / NSG de OCI."
