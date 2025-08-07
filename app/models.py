from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


# Enums for structured data
class SubjectType(str, Enum):
    MATHEMATICS = "Mathematics"
    SCIENCE = "Science"
    ENGLISH = "English"


class ContentType(str, Enum):
    TEXT = "text"
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    INTERACTIVE = "interactive"


class QuizType(str, Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    FILL_IN_BLANK = "fill_in_blank"
    MATCHING = "matching"
    DRAG_DROP = "drag_drop"
    DRAWING = "drawing"
    AUDIO_RESPONSE = "audio_response"


class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class AssessmentType(str, Enum):
    LESSON_QUIZ = "lesson_quiz"
    CHAPTER_TEST = "chapter_test"
    COMPREHENSIVE_EXAM = "comprehensive_exam"


# Persistent models (stored in database)
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(max_length=50, unique=True)
    full_name: str = Field(max_length=100)
    email: str = Field(max_length=255, unique=True)
    grade_level: int = Field(default=4)  # 4th grade focus
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = Field(default=None)

    # Relationships
    progress_records: List["UserProgress"] = Relationship(back_populates="user")
    quiz_attempts: List["QuizAttempt"] = Relationship(back_populates="user")
    assessment_results: List["AssessmentResult"] = Relationship(back_populates="user")


class Subject(SQLModel, table=True):
    __tablename__ = "subjects"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: SubjectType = Field()
    description: str = Field(max_length=500)
    icon_url: Optional[str] = Field(default=None, max_length=255)
    color_theme: Optional[str] = Field(default=None, max_length=7)  # Hex color
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    chapters: List["Chapter"] = Relationship(back_populates="subject")


class Chapter(SQLModel, table=True):
    __tablename__ = "chapters"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    subject_id: int = Field(foreign_key="subjects.id")
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    order_index: int = Field(default=0)
    estimated_duration_minutes: int = Field(default=60)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    subject: Subject = Relationship(back_populates="chapters")
    lessons: List["Lesson"] = Relationship(back_populates="chapter")


class Lesson(SQLModel, table=True):
    __tablename__ = "lessons"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    chapter_id: int = Field(foreign_key="chapters.id")
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    learning_objectives: List[str] = Field(default=[], sa_column=Column(JSON))
    order_index: int = Field(default=0)
    difficulty_level: DifficultyLevel = Field(default=DifficultyLevel.BEGINNER)
    estimated_duration_minutes: int = Field(default=30)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    chapter: Chapter = Relationship(back_populates="lessons")
    content_items: List["ContentItem"] = Relationship(back_populates="lesson")
    quizzes: List["Quiz"] = Relationship(back_populates="lesson")
    progress_records: List["UserProgress"] = Relationship(back_populates="lesson")


class ContentItem(SQLModel, table=True):
    __tablename__ = "content_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    lesson_id: int = Field(foreign_key="lessons.id")
    title: str = Field(max_length=200)
    content_type: ContentType = Field()
    content_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    media_url: Optional[str] = Field(default=None, max_length=500)
    transcript: Optional[str] = Field(default=None)  # For video/audio content
    order_index: int = Field(default=0)
    duration_seconds: Optional[int] = Field(default=None)
    is_interactive: bool = Field(default=False)
    interaction_config: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    lesson: Lesson = Relationship(back_populates="content_items")


class Quiz(SQLModel, table=True):
    __tablename__ = "quizzes"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    lesson_id: int = Field(foreign_key="lessons.id")
    title: str = Field(max_length=200)
    description: str = Field(max_length=500)
    quiz_type: QuizType = Field()
    question_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    correct_answer: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    explanation: str = Field(max_length=1000)
    points: int = Field(default=10)
    time_limit_seconds: Optional[int] = Field(default=None)
    order_index: int = Field(default=0)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # AI-powered features
    gemini_prompt: Optional[str] = Field(default=None, max_length=2000)
    adaptive_difficulty: bool = Field(default=False)

    # Relationships
    lesson: Lesson = Relationship(back_populates="quizzes")
    attempts: List["QuizAttempt"] = Relationship(back_populates="quiz")


class QuizAttempt(SQLModel, table=True):
    __tablename__ = "quiz_attempts"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    quiz_id: int = Field(foreign_key="quizzes.id")
    user_answer: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    is_correct: bool = Field(default=False)
    points_earned: int = Field(default=0)
    time_taken_seconds: int = Field(default=0)
    attempt_number: int = Field(default=1)
    feedback: Optional[str] = Field(default=None, max_length=1000)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # AI-generated feedback
    gemini_feedback: Optional[str] = Field(default=None, max_length=2000)

    # Relationships
    user: User = Relationship(back_populates="quiz_attempts")
    quiz: Quiz = Relationship(back_populates="attempts")


class Assessment(SQLModel, table=True):
    __tablename__ = "assessments"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    assessment_type: AssessmentType = Field()
    subject_id: int = Field(foreign_key="subjects.id")
    chapter_ids: List[int] = Field(default=[], sa_column=Column(JSON))
    lesson_ids: List[int] = Field(default=[], sa_column=Column(JSON))
    total_points: int = Field(default=100)
    passing_score: int = Field(default=70)
    time_limit_minutes: int = Field(default=60)
    max_attempts: int = Field(default=3)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    results: List["AssessmentResult"] = Relationship(back_populates="assessment")


class AssessmentResult(SQLModel, table=True):
    __tablename__ = "assessment_results"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    assessment_id: int = Field(foreign_key="assessments.id")
    score: int = Field(default=0)
    total_points: int = Field(default=100)
    percentage: float = Field(default=0.0)
    passed: bool = Field(default=False)
    attempt_number: int = Field(default=1)
    time_taken_minutes: int = Field(default=0)
    answers: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    detailed_feedback: str = Field(default="", max_length=2000)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # AI-generated comprehensive feedback
    gemini_analysis: Optional[str] = Field(default=None, max_length=3000)
    improvement_suggestions: List[str] = Field(default=[], sa_column=Column(JSON))

    # Relationships
    user: User = Relationship(back_populates="assessment_results")
    assessment: Assessment = Relationship(back_populates="results")


class UserProgress(SQLModel, table=True):
    __tablename__ = "user_progress"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    lesson_id: int = Field(foreign_key="lessons.id")
    is_completed: bool = Field(default=False)
    completion_percentage: float = Field(default=0.0)
    time_spent_minutes: int = Field(default=0)
    last_accessed: datetime = Field(default_factory=datetime.utcnow)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)

    # Performance tracking
    quiz_scores: List[int] = Field(default=[], sa_column=Column(JSON))
    average_quiz_score: float = Field(default=0.0)
    content_interactions: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Relationships
    user: User = Relationship(back_populates="progress_records")
    lesson: Lesson = Relationship(back_populates="progress_records")


class AIInteraction(SQLModel, table=True):
    __tablename__ = "ai_interactions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    interaction_type: str = Field(max_length=50)  # question, explanation, feedback, etc.
    user_input: str = Field(max_length=2000)
    gemini_response: str = Field(max_length=5000)
    context_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    lesson_id: Optional[int] = Field(default=None, foreign_key="lessons.id")
    quiz_id: Optional[int] = Field(default=None, foreign_key="quizzes.id")
    response_time_ms: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class GamificationBadge(SQLModel, table=True):
    __tablename__ = "gamification_badges"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    description: str = Field(max_length=500)
    icon_url: str = Field(max_length=255)
    criteria: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    points_value: int = Field(default=10)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserBadge(SQLModel, table=True):
    __tablename__ = "user_badges"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    badge_id: int = Field(foreign_key="gamification_badges.id")
    earned_at: datetime = Field(default_factory=datetime.utcnow)
    progress_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))


# Non-persistent schemas (for validation, forms, API requests/responses)
class UserCreate(SQLModel, table=False):
    username: str = Field(max_length=50)
    full_name: str = Field(max_length=100)
    email: str = Field(max_length=255)
    grade_level: int = Field(default=4)


class UserUpdate(SQLModel, table=False):
    full_name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    grade_level: Optional[int] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)


class LessonCreate(SQLModel, table=False):
    chapter_id: int
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    learning_objectives: List[str] = Field(default=[])
    order_index: int = Field(default=0)
    difficulty_level: DifficultyLevel = Field(default=DifficultyLevel.BEGINNER)
    estimated_duration_minutes: int = Field(default=30)


class ContentItemCreate(SQLModel, table=False):
    lesson_id: int
    title: str = Field(max_length=200)
    content_type: ContentType
    content_data: Dict[str, Any] = Field(default={})
    media_url: Optional[str] = Field(default=None, max_length=500)
    transcript: Optional[str] = Field(default=None)
    order_index: int = Field(default=0)
    duration_seconds: Optional[int] = Field(default=None)
    is_interactive: bool = Field(default=False)
    interaction_config: Dict[str, Any] = Field(default={})


class QuizCreate(SQLModel, table=False):
    lesson_id: int
    title: str = Field(max_length=200)
    description: str = Field(max_length=500)
    quiz_type: QuizType
    question_data: Dict[str, Any] = Field(default={})
    correct_answer: Dict[str, Any] = Field(default={})
    explanation: str = Field(max_length=1000)
    points: int = Field(default=10)
    time_limit_seconds: Optional[int] = Field(default=None)
    order_index: int = Field(default=0)
    gemini_prompt: Optional[str] = Field(default=None, max_length=2000)
    adaptive_difficulty: bool = Field(default=False)


class QuizAttemptCreate(SQLModel, table=False):
    user_id: int
    quiz_id: int
    user_answer: Dict[str, Any] = Field(default={})
    time_taken_seconds: int = Field(default=0)


class AssessmentCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    assessment_type: AssessmentType
    subject_id: int
    chapter_ids: List[int] = Field(default=[])
    lesson_ids: List[int] = Field(default=[])
    total_points: int = Field(default=100)
    passing_score: int = Field(default=70)
    time_limit_minutes: int = Field(default=60)
    max_attempts: int = Field(default=3)


class ProgressUpdate(SQLModel, table=False):
    user_id: int
    lesson_id: int
    completion_percentage: float = Field(default=0.0)
    time_spent_minutes: int = Field(default=0)
    is_completed: bool = Field(default=False)
    content_interactions: Dict[str, Any] = Field(default={})


class AIInteractionCreate(SQLModel, table=False):
    user_id: int
    interaction_type: str = Field(max_length=50)
    user_input: str = Field(max_length=2000)
    context_data: Dict[str, Any] = Field(default={})
    lesson_id: Optional[int] = Field(default=None)
    quiz_id: Optional[int] = Field(default=None)
