from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = {'extend_existing': True}

    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True)
    password = Column(String)
    goal_nmci = Column(Float)
    learning_phase = Column(String, default="diagnostic")  # diagnostic, reinforcement, readiness
    session_count = Column(Integer, default=0)  # Track completed sessions


class Question(Base):
    __tablename__ = "questions"
    __table_args__ = {'extend_existing': True}

    question_id = Column(Integer, primary_key=True, index=True)
    topic = Column(String)
    subtopic = Column(String)
    question_text = Column(Text)
    options = Column(Text)
    correct_answer = Column(String)
    solution = Column(Text)
    difficulty = Column(Integer, default=1)
    weight = Column(Float, default=1.0)


class UserResponse(Base):
    __tablename__ = "user_responses"
    __table_args__ = {'extend_existing': True}

    response_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    question_id = Column(Integer, ForeignKey("questions.question_id"))
    selected_answer = Column(String)
    is_correct = Column(Integer)
    confidence = Column(Float)
    response_time = Column(Float)
    effective_score = Column(Float)  # Effective score for stability calculation
    timestamp = Column(DateTime(timezone=True), server_default=func.now())


class NMCIState(Base):
    __tablename__ = "nmci_state"
    __table_args__ = {'extend_existing': True}

    user_id = Column(Integer, primary_key=True)
    topic = Column(String, primary_key=True)
    mastery = Column(Float)
    gap = Column(Float)
    nmci = Column(Float)
    reinforcement_count = Column(Integer, default=0)
    selection_count = Column(Integer, default=0)
    total_reward = Column(Float, default=0.0)
    alpha = Column(Float, default=1.0)  # Thompson Sampling: success parameter
    beta = Column(Float, default=1.0)   # Thompson Sampling: failure parameter
    last_updated = Column(DateTime(timezone=True), server_default=func.now())


class NMCIHistory(Base):
    __tablename__ = "nmci_history"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    topic = Column(String)
    nmci = Column(Float)
    mastery = Column(Float)
    gap = Column(Float)
    session_number = Column(Integer)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())


class Syllabus(Base):
    __tablename__ = "syllabus"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer)
    section_name = Column(String)
    topic = Column(String)
    subtopic = Column(String, unique=True)
    gate_weight = Column(Float)
    recommended_priority = Column(String)
    difficulty_level = Column(Integer)


class SubtopicNMCIState(Base):
    __tablename__ = "subtopic_nmci_state"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    topic = Column(String)
    subtopic = Column(String)
    mastery = Column(Float, default=0.0)
    gap = Column(Float, default=1.0)
    nmci = Column(Float, default=0.0)
    last_updated = Column(DateTime(timezone=True), server_default=func.now())