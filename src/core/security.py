"""
Helpers de seguridad: JWT y cifrado simétrico de tokens.
"""

from datetime import datetime, timedelta, timezone
from typing import Dict, Any

from jose import jwt
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.backends import default_backend
from cryptography.fernet import Fernet

from .config import settings
from .errors import AuthenticationError
from .logging import get_logger

logger = get_logger(__name__)


def _get_fernet() -> Fernet:
    import base64

    salt = b"mindlytics-mvp-fernet"
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=b"integration-token-encryption",
        backend=default_backend(),
    )
    key_material = hkdf.derive(settings.secret_key.encode("utf-8"))
    key_b64 = base64.urlsafe_b64encode(key_material)
    return Fernet(key_b64)


def encrypt_text(plain_text: str) -> str:
    """Cifrar texto arbitrario usando Fernet basado en SECRET_KEY."""
    f = _get_fernet()
    token = f.encrypt(plain_text.encode("utf-8"))
    return token.decode("utf-8")


def decrypt_text(cipher_text: str) -> str:
    """Descifrar texto cifrado previamente con encrypt_text."""
    try:
        f = _get_fernet()
        plain = f.decrypt(cipher_text.encode("utf-8"))
        return plain.decode("utf-8")
    except Exception as e:
        logger.warning("Token de integración no se pudo descifrar", error=str(e))
        raise AuthenticationError("Invalid encrypted integration token")


def create_jwt(payload: Dict[str, Any]) -> str:
    """Firmar un JWT con HS256 usando SECRET_KEY."""
    token = jwt.encode(payload, settings.secret_key, algorithm="HS256")
    return token


def create_session_jwt(*, user_id: int, company_id: int, role: str) -> str:
    """Crear JWT de sesión con expiración en minutos (JWT_EXP_MIN)."""
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=settings.jwt_exp_min)
    payload = {
        "sub": str(user_id),
        "company_id": int(company_id),
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return create_jwt(payload)


def verify_jwt(token: str) -> Dict[str, Any]:
    """Verificar y decodificar JWT; lanzar AuthenticationError si inválido."""
    from jose import JWTError

    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        return payload
    except JWTError as e:
        logger.warning("JWT verification failed", error=str(e))
        raise AuthenticationError("Invalid or expired token")