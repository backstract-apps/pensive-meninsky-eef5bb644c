from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Achievements(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    badge_icon_url = Column(String, nullable=True)
    xp_reward = Column(Integer)
    achievement_type = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Characters(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    anime_series = Column(String)
    personality_type = Column(String)
    voice_profile_id = Column(String, nullable=True)
    emotion_sprite_map = Column(String, nullable=True)
    description = Column(String, nullable=True)
    is_default = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CheckinLogs(Base):
    __tablename__ = "checkin_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    character_id = Column(Integer)
    message = Column(String, nullable=True)
    was_acknowledged = Column(Integer)
    triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    acknowledged_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CheckinSchedules(Base):
    __tablename__ = "checkin_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    character_id = Column(Integer)
    scheduled_time = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FlashcardDecks(Base):
    __tablename__ = "flashcard_decks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    material_id = Column(Integer, nullable=True)
    title = Column(String)
    subject_tag = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Flashcards(Base):
    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    deck_id = Column(Integer)
    question = Column(String)
    answer = Column(String)
    mastery_level = Column(Integer)
    last_reviewed_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    avatar_url = Column(String, nullable=True)
    selected_character_id = Column(Integer, nullable=True)
    xp_points = Column(Integer)
    study_streak = Column(Integer)
    last_active_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuizAnswers(Base):
    __tablename__ = "quiz_answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quiz_session_id = Column(Integer)
    question_text = Column(String)
    user_answer = Column(String, nullable=True)
    correct_answer = Column(String)
    is_correct = Column(Integer)
    character_reaction = Column(String, nullable=True)
    answered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class QuizSessions(Base):
    __tablename__ = "quiz_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_id = Column(Integer, nullable=True)
    material_id = Column(Integer, nullable=True)
    total_questions = Column(Integer)
    correct_answers = Column(Integer)
    score_percentage = Column(Float, nullable=True)
    xp_awarded = Column(Integer)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionMaterials(Base):
    __tablename__ = "session_materials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    material_id = Column(Integer)
    linked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudyMaterials(Base):
    __tablename__ = "study_materials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    subject_tag = Column(String, nullable=True)
    file_type = Column(String, nullable=True)
    raw_content = Column(String, nullable=True)
    processed_summary = Column(String, nullable=True)
    flashcards_generated = Column(String, nullable=True)
    quiz_questions_generated = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudySessions(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    character_id = Column(Integer)
    session_date = Column(String, nullable=True)
    duration_minutes = Column(Integer)
    topics_covered = Column(String, nullable=True)
    mistakes_flagged = Column(String, nullable=True)
    conversation_log = Column(String, nullable=True)
    xp_earned = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserAchievements(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    achievement_id = Column(Integer)
    earned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserMemoryNotes(Base):
    __tablename__ = "user_memory_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_id = Column(Integer, nullable=True)
    memory_type = Column(String)
    content = Column(String)
    topic_tag = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VoiceInteractionLogs(Base):
    __tablename__ = "voice_interaction_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    user_id = Column(Integer)
    spoken_text = Column(String, nullable=True)
    detected_errors = Column(String, nullable=True)
    character_response = Column(String, nullable=True)
    emotion_state = Column(String, nullable=True)
    interaction_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


