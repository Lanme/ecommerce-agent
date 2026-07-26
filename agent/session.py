# session.py
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Text, DateTime, ForeignKey, JSON, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import AsyncSession

from schemas.message import Message, Role


# ==========================================
# 1. ORM 模型定义 (Database Models)
# ==========================================

class Base(DeclarativeBase):
    pass


class ChatSessionModel(Base):
    """会话主表"""
    __tablename__ = "chat_sessions"

    session_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # 一对多关联消息表
    messages: Mapped[List["ChatMessageModel"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="ChatMessageModel.id.asc()",
    )


class ChatMessageModel(Base):
    """消息明细表"""
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("chat_sessions.session_id"))
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tool_calls: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    tool_call_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    session: Mapped["ChatSessionModel"] = relationship(back_populates="messages")


# ==========================================
# 2. ChatSession 管理类 (Session Manager)
# ==========================================

class ChatSession:

    def __init__(self, session_id: str, db: AsyncSession):
        """
        初始化 ChatSession
        :param session_id: 唯一会话标识
        :param db: SQLAlchemy 异步数据库会话
        """
        self.session_id = session_id
        self.db = db

    async def init_session(self):
        """确保当前 session 在数据库中已创建"""
        stmt = select(ChatSessionModel).where(ChatSessionModel.session_id == self.session_id)
        result = await self.db.execute(stmt)
        session_obj = result.scalar_one_or_none()
        
        if not session_obj:
            session_obj = ChatSessionModel(session_id=self.session_id)
            self.db.add(session_obj)
            await self.db.commit()

    async def add_message(self, message: Message):
        """
        将单条消息实时追加落库
        """
        # 处理 tool_calls 的序列化
        tool_calls_data = None
        if message.tool_calls:
            tool_calls_data = [
                tc.model_dump() if hasattr(tc, "model_dump") else tc.__dict__
                for tc in message.tool_calls
            ]

        msg_record = ChatMessageModel(
            session_id=self.session_id,
            role=message.role.value if isinstance(message.role, Role) else message.role,
            content=message.content,
            tool_calls=tool_calls_data,
            tool_call_id=getattr(message, "tool_call_id", None),
        )

        self.db.add(msg_record)
        await self.db.commit()

    async def get_history(self, limit: int = 50) -> List[Message]:
        """
        从数据库加载历史记录
        """
        stmt = (
            select(ChatMessageModel)
            .where(ChatMessageModel.session_id == self.session_id)
            .order_by(ChatMessageModel.id.asc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        records = result.scalars().all()

        history = []
        for r in records:
            history.append(
                Message(
                    role=Role(r.role),
                    content=r.content,
                    tool_calls=r.tool_calls,
                    tool_call_id=r.tool_call_id,
                )
            )
        return history