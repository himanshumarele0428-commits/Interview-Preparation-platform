import uuid

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class Technology(Base):
    __tablename__ = "technologies"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    slug = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, default="")
    icon = Column(String(50), default="")
    color = Column(String(20), default="#6366f1")
    sort_order = Column(Integer, default=0)

    topics = relationship("Topic", back_populates="technology", cascade="all, delete-orphan")
    mcq_questions = relationship("MCQuestion", back_populates="technology")
    coding_questions = relationship("CodingQuestion", back_populates="technology")


class Topic(Base):
    __tablename__ = "topics"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    technology_id = Column(String(36), ForeignKey("technologies.id", ondelete="CASCADE"), nullable=False)
    slug = Column(String(80), nullable=False)
    name = Column(String(120), nullable=False)

    technology = relationship("Technology", back_populates="topics")
    mcq_questions = relationship("MCQuestion", back_populates="topic")
    coding_questions = relationship("CodingQuestion", back_populates="topic")


class Difficulty(Base):
    __tablename__ = "difficulties"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    slug = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(40), nullable=False)
    sort_order = Column(Integer, default=0)


class MCQuestion(Base):
    __tablename__ = "mcq_questions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    technology_id = Column(String(36), ForeignKey("technologies.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(String(36), ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    difficulty = Column(String(20), nullable=False, index=True)
    category = Column(String(30), default="concept", index=True)
    question = Column(Text, nullable=False)
    options = Column(Text, nullable=False)  # JSON list of strings
    correct_index = Column(Integer, nullable=False)
    explanation = Column(Text, default="")
    tags = Column(Text, default="[]")  # JSON list of strings
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, server_default=func.now())

    technology = relationship("Technology", back_populates="mcq_questions")
    topic = relationship("Topic", back_populates="mcq_questions")


class CodingQuestion(Base):
    __tablename__ = "coding_questions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    technology_id = Column(String(36), ForeignKey("technologies.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(String(36), ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    difficulty = Column(String(20), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), nullable=False)
    problem_statement = Column(Text, nullable=False)
    input_format = Column(Text, default="")
    output_format = Column(Text, default="")
    constraints = Column(Text, default="")
    examples = Column(Text, default="[]")  # JSON list
    starter_code = Column(Text, default="")
    function_name = Column(String(100), nullable=False)
    hints = Column(Text, default="[]")  # JSON list
    solution_code = Column(Text, default="")
    solution_explanation = Column(Text, default="")
    expected_complexity = Column(String(200), default="")
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, server_default=func.now())

    technology = relationship("Technology", back_populates="coding_questions")
    topic = relationship("Topic", back_populates="coding_questions")
    test_cases = relationship("TestCase", back_populates="coding_question", cascade="all, delete-orphan")


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    coding_question_id = Column(String(36), ForeignKey("coding_questions.id", ondelete="CASCADE"), nullable=False)
    is_hidden = Column(Boolean, default=False, index=True)
    args = Column(Text, nullable=False)  # JSON list of positional args
    expected = Column(Text, nullable=False)  # JSON serialized expected value
    description = Column(String(255), default="")

    coding_question = relationship("CodingQuestion", back_populates="test_cases")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), nullable=True)  # seam for future auth
    technology_id = Column(String(36), ForeignKey("technologies.id", ondelete="CASCADE"), nullable=False)
    difficulty = Column(String(20), nullable=False)
    total = Column(Integer, default=0)
    attempted = Column(Integer, default=0)
    correct = Column(Integer, default=0)
    wrong = Column(Integer, default=0)
    unanswered = Column(Integer, default=0)
    percentage = Column(Float, default=0.0)
    created_at = Column(DateTime, server_default=func.now())

    technology = relationship("Technology")
    answers = relationship("QuizAnswer", back_populates="attempt", cascade="all, delete-orphan")


class QuizAnswer(Base):
    __tablename__ = "quiz_answers"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    quiz_attempt_id = Column(String(36), ForeignKey("quiz_attempts.id", ondelete="CASCADE"), nullable=False)
    question_id = Column(String(36), ForeignKey("mcq_questions.id", ondelete="CASCADE"), nullable=False)
    selected_index = Column(Integer, nullable=True)
    is_correct = Column(Boolean, default=False)

    attempt = relationship("QuizAttempt", back_populates="answers")
    question = relationship("MCQuestion")


class CodingSubmission(Base):
    __tablename__ = "coding_submissions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), nullable=True)  # seam for future auth
    coding_question_id = Column(String(36), ForeignKey("coding_questions.id", ondelete="CASCADE"), nullable=False)
    code = Column(Text, nullable=False)
    status = Column(String(20), default="PENDING")  # PASSED | FAILED | ERROR
    tests_passed = Column(Integer, default=0)
    tests_total = Column(Integer, default=0)
    results = Column(Text, default="[]")  # JSON list
    created_at = Column(DateTime, server_default=func.now())

    coding_question = relationship("CodingQuestion")
