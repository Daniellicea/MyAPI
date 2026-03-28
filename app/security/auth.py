from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi import Depends, HTTPException, status
import secrets

security = HTTPBasic()

# Credenciales de autenticación básica HTTP
# En producción, usar variables de entorno o un sistema más robusto
ADMIN_USERNAME = "Daniel"
ADMIN_PASSWORD = "1234"


def verificar_peticion(credentials: HTTPBasicCredentials = Depends(security)):
    """
    Verifica las credenciales HTTP Basic Auth.
    Se usa para proteger endpoints sensibles como DELETE.
    """
    usuario_correcto = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    password_correcto = secrets.compare_digest(credentials.password, ADMIN_PASSWORD)

    if not (usuario_correcto and password_correcto):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Basic"},
        )

    return credentials.username
