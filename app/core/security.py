import datetime
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

SUPPORTED_SCHEMES = {"argon2", "argon2id"}


def _build_pwd_context() -> CryptContext:
    scheme = settings.password_hash_scheme.lower()
    if scheme not in SUPPORTED_SCHEMES:
        # Fail fast with a clear error rather than silently falling back to bcrypt
        raise ValueError(
            f"Unsupported password hash scheme '{scheme}'. Allowed schemes: {', '.join(sorted(SUPPORTED_SCHEMES))}"
        )
    return CryptContext(schemes=[scheme], deprecated="auto")


pwd_context = _build_pwd_context()


class TokenService:
    def __init__(self) -> None:
        self.access_secret = settings.jwt_secret_key
        self.refresh_secret = settings.jwt_refresh_secret_key
        self.algorithm = settings.jwt_algorithm
        self.access_expire_minutes = settings.access_token_expire_minutes
        self.refresh_expire_minutes = settings.refresh_token_expire_minutes
        self.revoked_tokens: set[str] = set()

    def create_access_token(self, subject: str, role: str) -> str:
        expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=self.access_expire_minutes)
        to_encode = {"sub": subject, "exp": expire, "role": role, "type": "access"}
        return jwt.encode(to_encode, self.access_secret, algorithm=self.algorithm)

    def create_refresh_token(self, subject: str, role: str) -> str:
        expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=self.refresh_expire_minutes)
        to_encode = {"sub": subject, "exp": expire, "role": role, "type": "refresh"}
        return jwt.encode(to_encode, self.refresh_secret, algorithm=self.algorithm)

    def decode_token(self, token: str, refresh: bool = False) -> Optional[dict]:
        secret = self.refresh_secret if refresh else self.access_secret
        try:
            payload = jwt.decode(token, secret, algorithms=[self.algorithm])
            if token in self.revoked_tokens:
                return None
            return payload
        except JWTError:
            return None

    def revoke(self, token: str) -> None:
        self.revoked_tokens.add(token)


token_service = TokenService()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    salted = f"{plain_password}{settings.password_salt}"
    return pwd_context.verify(salted, hashed_password)


def get_password_hash(password: str) -> str:
    salted = f"{password}{settings.password_salt}"
    return pwd_context.hash(salted)
