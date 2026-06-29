import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserRegister
from app.schemas.common import TokenResponse
from app.schemas.user import UserUpdate


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.users = UserRepository(session)

    async def register(self, data: UserRegister) -> tuple[User, TokenResponse]:
        existing = await self.users.get_by_email(data.email)
        if existing:
            raise ConflictError("Email already registered", code="EMAIL_EXISTS")

        user = await self.users.create(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )
        return user, self._build_tokens(user.id)

    async def login(self, email: str, password: str) -> tuple[User, TokenResponse]:
        user = await self.users.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Incorrect email or password", code="INVALID_CREDENTIALS")
        if not user.is_active:
            raise UnauthorizedError("Inactive user account", code="INACTIVE_USER")
        return user, self._build_tokens(user.id)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
        except ValueError as exc:
            raise UnauthorizedError("Invalid refresh token", code="INVALID_TOKEN") from exc

        if payload.get("type") != "refresh":
            raise UnauthorizedError("Invalid token type", code="INVALID_TOKEN_TYPE")

        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedError("Invalid token payload", code="INVALID_TOKEN")

        user = await self.users.get_by_id(uuid.UUID(user_id))
        if not user or not user.is_active:
            raise UnauthorizedError("User not found or inactive", code="INVALID_USER")

        return self._build_tokens(user.id)

    def _build_tokens(self, user_id: uuid.UUID) -> TokenResponse:
        return TokenResponse(
            access_token=create_access_token(user_id),
            refresh_token=create_refresh_token(user_id),
        )


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.users = UserRepository(session)

    async def get_by_id(self, user_id: uuid.UUID) -> User:
        user = await self.users.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found", code="USER_NOT_FOUND")
        return user

    async def update(self, user: User, data: UserUpdate) -> User:
        if data.full_name is not None:
            user.full_name = data.full_name
        if data.password is not None:
            user.hashed_password = hash_password(data.password)
        return await self.users.update(user)

    async def list_users(self, *, skip: int = 0, limit: int = 100) -> list[User]:
        return await self.users.list_users(skip=skip, limit=limit)
