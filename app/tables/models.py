from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Базовый класс для всех таблиц."""


class Admin(Base):
    """Администратор бота."""

    __tablename__ = 'admins'

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255))


class Support(Base):
    """Сотрудник поддержки."""

    __tablename__ = 'supports'

    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(255))


class Question(Base):
    """Вопрос из FAQ с ответом."""

    __tablename__ = 'questions'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)


class QuestionToSupport(Base):
    """Вопрос, отправленный пользователем в поддержку."""

    __tablename__ = 'questions_to_support'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    question: Mapped[str] = mapped_column(Text)
    user_id: Mapped[int] = mapped_column(BigInteger)

    support_messages: Mapped[list['SupportMessage']] = relationship(
        back_populates='question_to_support',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )


class SupportMessage(Base):
    """Сообщение, отправленное сотрудником поддержки в ответ на вопрос."""

    __tablename__ = 'support_messages'

    support_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    message_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    question_to_support_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('questions_to_support.id', ondelete='CASCADE')
    )

    question_to_support: Mapped[QuestionToSupport] = relationship(
        back_populates='support_messages'
    )

class InviteLink(Base):
    """Одноразовая ссылка на добавление админа или сотрудника поддержки."""

    __tablename__ = 'invite_links'

    link: Mapped[str] = mapped_column(String(64), primary_key=True)
    type: Mapped[str] = mapped_column(String(16))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

