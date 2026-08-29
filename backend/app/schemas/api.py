from typing import Any, Optional

from pydantic import BaseModel, Field


class DifficultyOut(BaseModel):
    slug: str
    name: str
    sort_order: int


class TopicOut(BaseModel):
    slug: str
    name: str


class TechnologyOut(BaseModel):
    slug: str
    name: str
    description: str = ""
    icon: str = ""
    color: str = "#6366f1"
    topics: list[TopicOut] = []
    mcq_count: int = 0
    coding_count: int = 0


class MCQOption(BaseModel):
    text: str


class MCQOut(BaseModel):
    """Safe question payload — never includes correct_index or explanation."""

    id: str
    technology: str
    topic: str = ""
    difficulty: str
    category: str = "concept"
    question: str
    options: list[str]
    tags: list[str] = []


class GeneratedQuestion(BaseModel):
    """A generated question. correct_index is returned so the frontend can show
    the answer immediately after a reveal, but is intentionally not persisted."""

    technology: str
    topic: str
    difficulty: str
    category: str
    question: str
    options: list[str]
    correct_index: int
    explanation: str
    tags: list[str] = []
    source: str = "verified_bank"


class MCQReviewOut(BaseModel):
    """Review payload — only exposed after quiz submission."""

    id: str
    question: str
    options: list[str]
    correct_index: int
    explanation: str
    selected_index: Optional[int] = None
    is_correct: bool = False


class QuizStartRequest(BaseModel):
    technology: str
    difficulty: str
    count: Optional[int] = Field(default=None, ge=1, le=50)


class QuizStartResponse(BaseModel):
    attempt_id: str
    technology: str
    difficulty: str
    total: int
    questions: list[MCQOut]


class AnswerSubmit(BaseModel):
    question_id: str
    selected_index: Optional[int] = None


class QuizSubmitRequest(BaseModel):
    answers: list[AnswerSubmit]


class QuizSubmitResponse(BaseModel):
    attempt_id: str
    total: int
    attempted: int
    correct: int
    wrong: int
    unanswered: int
    percentage: float


class QuizResultResponse(BaseModel):
    attempt_id: str
    technology: str
    difficulty: str
    total: int
    attempted: int
    correct: int
    wrong: int
    unanswered: int
    percentage: float
    questions: list[MCQReviewOut]


class VisibleTestCase(BaseModel):
    id: str
    description: str
    args: list[Any]
    expected: Any


class CodingQuestionListItem(BaseModel):
    id: str
    technology: str
    topic: str = ""
    difficulty: str
    title: str
    slug: str


class CodingQuestionDetail(BaseModel):
    id: str
    technology: str
    topic: str = ""
    difficulty: str
    title: str
    slug: str
    problem_statement: str
    input_format: str = ""
    output_format: str = ""
    constraints: str = ""
    examples: list[dict] = []
    starter_code: str = ""
    function_name: str
    hints: list[str] = []
    expected_complexity: str = ""
    visible_tests: list[VisibleTestCase] = []


class CodingSubmitRequest(BaseModel):
    question_id: str
    code: str = Field(..., min_length=1, max_length=20000)
    slug: Optional[str] = None


class TestResultOut(BaseModel):
    status: str  # PASS | FAIL | ERROR
    label: str
    passed: bool
    input: Any
    expected: Any
    actual: Any
    error: Optional[str] = None


class CodingSubmitResponse(BaseModel):
    submission_id: str
    question_id: str
    status: str  # PASSED | FAILED | ERROR
    tests_passed: int
    tests_total: int
    results: list[TestResultOut]


class DashboardResponse(BaseModel):
    total_quiz_attempts: int
    total_coding_submissions: int
    coding_solved: int
    average_quiz_percentage: float
    technologies: list[dict]
    difficulty_breakdown: list[dict]
    weakest_topics: list[dict]
    recent_activity: list[dict]
    recommendation: dict
