# encuestas/context_processors.py
import os
import socket

def server_info(request):
    """
    Devuelve información del servidor y contenedor:
    - container_id: hostname del contenedor
    - ec2_private_ip: IP privada de la instancia EC2 (inyectada como variable de entorno)
    """
    container_id = socket.gethostname()
    ec2_private_ip = os.getenv("EC2_PRIVATE_IP", "desconocida")

    return {
        "container_id": container_id,
        "ec2_private_ip": ec2_private_ip
    }
