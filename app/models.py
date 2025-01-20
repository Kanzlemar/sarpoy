from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

class NetworkType(enum.Enum):
    SOLANA = "solana"
    ETHEREUM = "ethereum"
    POLYGON = "polygon"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    address = Column(String, unique=True, nullable=False)
    network = Column(Enum(NetworkType), nullable=False)
    username = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    created_bots = relationship("Bot", back_populates="creator")
    solved_bots = relationship("BotSolution", back_populates="solver")
    messages = relationship("Message", back_populates="user")

class Bot(Base):
    __tablename__ = "bots"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    description = Column(String, nullable=False)
    objective = Column(String, nullable=False)  # The hidden solution
    network = Column(Enum(NetworkType), nullable=False)
    initial_pot = Column(Float, nullable=False)  # In network's native currency
    current_pot = Column(Float, nullable=False)  # Updates as people interact
    message_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_solved = Column(Boolean, default=False)
    is_hot = Column(Boolean, default=False)
    
    # Relationships
    creator = relationship("User", back_populates="created_bots")
    messages = relationship("Message", back_populates="bot")
    solutions = relationship("BotSolution", back_populates="bot")
    chat_sessions = relationship("ChatSession", back_populates="bot")

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True)
    bot_id = Column(Integer, ForeignKey("bots.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    current_cost = Column(Float, nullable=False, default=0.01)  # Cost for next message
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    bot = relationship("Bot", back_populates="chat_sessions")
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("Message", back_populates="chat_session")

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True)
    chat_session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    bot_id = Column(Integer, ForeignKey("bots.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Null for bot messages
    content = Column(String, nullable=False)
    cost = Column(Float, nullable=False)  # Cost in network's native currency
    is_user = Column(Boolean, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chat_session = relationship("ChatSession", back_populates="messages")
    bot = relationship("Bot", back_populates="messages")
    user = relationship("User", back_populates="messages")

class BotSolution(Base):
    __tablename__ = "bot_solutions"
    
    id = Column(Integer, primary_key=True)
    bot_id = Column(Integer, ForeignKey("bots.id"), nullable=False)
    solver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reward_amount = Column(Float, nullable=False)  # Amount won in network's native currency
    solved_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    bot = relationship("Bot", back_populates="solutions")
    solver = relationship("User", back_populates="solved_bots")

class NetworkTransaction(Base):
    __tablename__ = "network_transactions"
    
    id = Column(Integer, primary_key=True)
    network = Column(Enum(NetworkType), nullable=False)
    tx_hash = Column(String, nullable=False)
    from_address = Column(String, nullable=False)
    to_address = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, nullable=False)  # pending, confirmed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    confirmed_at = Column(DateTime, nullable=True) 