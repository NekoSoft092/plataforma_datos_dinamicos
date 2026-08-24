"""PostgreSQL adapter for dynamic user data stored in the schemas database."""

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from application.users.create_user_schema import UserSchemaKeyAlreadyExists
from domains.entities.user_schema import UserSchema


class SchemasBase(DeclarativeBase):
    pass


class UserSchemaRecord(SchemasBase):
    __tablename__ = "user_schemas"
    __table_args__ = (UniqueConstraint("user_email", "key", name="uq_user_schemas_email_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_email: Mapped[str] = mapped_column(String(320), nullable=False, index=True)
    key: Mapped[str] = mapped_column(String(100), nullable=False)
    value: Mapped[str] = mapped_column(String(1000), nullable=False)


class SQLAlchemyUserSchemaRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, user_schema: UserSchema) -> UserSchema:
        record = UserSchemaRecord(
            user_email=user_schema.user_email,
            key=user_schema.key,
            value=user_schema.value,
        )
        self._session.add(record)
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            raise UserSchemaKeyAlreadyExists from error
        self._session.refresh(record)
        return UserSchema(id=record.id, user_email=record.user_email, key=record.key, value=record.value)
