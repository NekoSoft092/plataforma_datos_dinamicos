"""PostgreSQL adapter for the platform user repository port."""

from sqlalchemy import String
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from application.users.create_user import UserEmailAlreadyRegistered
from domains.entities.user import User


class PlatformBase(DeclarativeBase):
    pass


class UserRecord(PlatformBase):
    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(320), primary_key=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(16), nullable=False)


class SQLAlchemyUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def find_by_email(self, email: str) -> User | None:
        record = self._session.query(UserRecord).filter_by(email=email).one_or_none()
        return self._to_entity(record) if record else None

    def create(self, user: User) -> User:
        record = UserRecord(
            name=user.name,
            email=user.email,
            password_hash=user.password_hash,
            phone_number=user.phone_number,
        )
        self._session.add(record)
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            raise UserEmailAlreadyRegistered from error
        self._session.refresh(record)
        return self._to_entity(record)

    @staticmethod
    def _to_entity(record: UserRecord) -> User:
        return User(
            name=record.name,
            email=record.email,
            password_hash=record.password_hash,
            phone_number=record.phone_number,
        )
