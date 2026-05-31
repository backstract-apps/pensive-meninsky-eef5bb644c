from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Achievements(BaseModel):
    name: str
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_reward: int
    achievement_type: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAchievements(BaseModel):
    name: str
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_reward: int
    achievement_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Characters(BaseModel):
    name: str
    anime_series: str
    personality_type: str
    voice_profile_id: Optional[str]=None
    emotion_sprite_map: Optional[str]=None
    description: Optional[str]=None
    is_default: int
    created_at_dt: Optional[Any]=None


class ReadCharacters(BaseModel):
    name: str
    anime_series: str
    personality_type: str
    voice_profile_id: Optional[str]=None
    emotion_sprite_map: Optional[str]=None
    description: Optional[str]=None
    is_default: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CheckinLogs(BaseModel):
    user_id: int
    character_id: int
    message: Optional[str]=None
    was_acknowledged: int
    triggered_at_dt: Optional[Any]=None
    acknowledged_at_dt: Optional[Any]=None


class ReadCheckinLogs(BaseModel):
    user_id: int
    character_id: int
    message: Optional[str]=None
    was_acknowledged: int
    triggered_at_dt: Optional[Any]=None
    acknowledged_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CheckinSchedules(BaseModel):
    user_id: int
    character_id: int
    scheduled_time: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCheckinSchedules(BaseModel):
    user_id: int
    character_id: int
    scheduled_time: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FlashcardDecks(BaseModel):
    user_id: int
    material_id: Optional[Union[int, float]]=None
    title: str
    subject_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFlashcardDecks(BaseModel):
    user_id: int
    material_id: Optional[Union[int, float]]=None
    title: str
    subject_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Flashcards(BaseModel):
    deck_id: int
    question: str
    answer: str
    mastery_level: int
    last_reviewed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadFlashcards(BaseModel):
    deck_id: int
    question: str
    answer: str
    mastery_level: int
    last_reviewed_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    selected_character_id: Optional[Union[int, float]]=None
    xp_points: int
    study_streak: int
    last_active_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    selected_character_id: Optional[Union[int, float]]=None
    xp_points: int
    study_streak: int
    last_active_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuizAnswers(BaseModel):
    quiz_session_id: int
    question_text: str
    user_answer: Optional[str]=None
    correct_answer: str
    is_correct: int
    character_reaction: Optional[str]=None
    answered_at_dt: Optional[Any]=None


class ReadQuizAnswers(BaseModel):
    quiz_session_id: int
    question_text: str
    user_answer: Optional[str]=None
    correct_answer: str
    is_correct: int
    character_reaction: Optional[str]=None
    answered_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class QuizSessions(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    material_id: Optional[Union[int, float]]=None
    total_questions: int
    correct_answers: int
    score_percentage: Optional[float]=None
    xp_awarded: int
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadQuizSessions(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    material_id: Optional[Union[int, float]]=None
    total_questions: int
    correct_answers: int
    score_percentage: Optional[float]=None
    xp_awarded: int
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionMaterials(BaseModel):
    session_id: int
    material_id: int
    linked_at_dt: Optional[Any]=None


class ReadSessionMaterials(BaseModel):
    session_id: int
    material_id: int
    linked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudyMaterials(BaseModel):
    user_id: int
    title: str
    subject_tag: Optional[str]=None
    file_type: Optional[str]=None
    raw_content: Optional[str]=None
    processed_summary: Optional[str]=None
    flashcards_generated: Optional[str]=None
    quiz_questions_generated: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStudyMaterials(BaseModel):
    user_id: int
    title: str
    subject_tag: Optional[str]=None
    file_type: Optional[str]=None
    raw_content: Optional[str]=None
    processed_summary: Optional[str]=None
    flashcards_generated: Optional[str]=None
    quiz_questions_generated: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudySessions(BaseModel):
    user_id: int
    character_id: int
    session_date: Optional[str]=None
    duration_minutes: int
    topics_covered: Optional[str]=None
    mistakes_flagged: Optional[str]=None
    conversation_log: Optional[str]=None
    xp_earned: int
    created_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadStudySessions(BaseModel):
    user_id: int
    character_id: int
    session_date: Optional[str]=None
    duration_minutes: int
    topics_covered: Optional[str]=None
    mistakes_flagged: Optional[str]=None
    conversation_log: Optional[str]=None
    xp_earned: int
    created_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserAchievements(BaseModel):
    user_id: int
    achievement_id: int
    earned_at_dt: Optional[Any]=None


class ReadUserAchievements(BaseModel):
    user_id: int
    achievement_id: int
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserMemoryNotes(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    memory_type: str
    content: str
    topic_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUserMemoryNotes(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    memory_type: str
    content: str
    topic_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class VoiceInteractionLogs(BaseModel):
    session_id: int
    user_id: int
    spoken_text: Optional[str]=None
    detected_errors: Optional[str]=None
    character_response: Optional[str]=None
    emotion_state: Optional[str]=None
    interaction_dt: Optional[Any]=None


class ReadVoiceInteractionLogs(BaseModel):
    session_id: int
    user_id: int
    spoken_text: Optional[str]=None
    detected_errors: Optional[str]=None
    character_response: Optional[str]=None
    emotion_state: Optional[str]=None
    interaction_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostStudySessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    session_date: Optional[str]=None
    duration_minutes: Union[int, float] = Field(...)
    topics_covered: Optional[str]=None
    mistakes_flagged: Optional[str]=None
    conversation_log: Optional[str]=None
    xp_earned: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudySessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    session_date: Optional[str]=None
    duration_minutes: Union[int, float] = Field(...)
    topics_covered: Optional[str]=None
    mistakes_flagged: Optional[str]=None
    conversation_log: Optional[str]=None
    xp_earned: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCheckinLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    message: Optional[str]=None
    was_acknowledged: Union[int, float] = Field(...)
    triggered_at_dt: Optional[str]=None
    acknowledged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCheckinLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    message: Optional[str]=None
    was_acknowledged: Union[int, float] = Field(...)
    triggered_at_dt: Optional[str]=None
    acknowledged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudyMaterials(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    subject_tag: Optional[str]=None
    file_type: Optional[str]=None
    raw_content: Optional[str]=None
    processed_summary: Optional[str]=None
    flashcards_generated: Optional[str]=None
    quiz_questions_generated: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudyMaterialsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    subject_tag: Optional[str]=None
    file_type: Optional[str]=None
    raw_content: Optional[str]=None
    processed_summary: Optional[str]=None
    flashcards_generated: Optional[str]=None
    quiz_questions_generated: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    material_id: Optional[Union[int, float]]=None
    total_questions: Union[int, float] = Field(...)
    correct_answers: Union[int, float] = Field(...)
    score_percentage: Optional[Any]=None
    xp_awarded: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserMemoryNotes(BaseModel):
    user_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    memory_type: str = Field(..., max_length=50)
    content: str = Field(..., max_length=100)
    topic_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserMemoryNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    memory_type: str = Field(..., max_length=50)
    content: str = Field(..., max_length=100)
    topic_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    material_id: Optional[Union[int, float]]=None
    total_questions: Union[int, float] = Field(...)
    correct_answers: Union[int, float] = Field(...)
    score_percentage: Optional[Any]=None
    xp_awarded: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    selected_character_id: Optional[Union[int, float]]=None
    xp_points: Union[int, float] = Field(...)
    study_streak: Union[int, float] = Field(...)
    last_active_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    selected_character_id: Optional[Union[int, float]]=None
    xp_points: Union[int, float] = Field(...)
    study_streak: Union[int, float] = Field(...)
    last_active_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVoiceInteractionLogs(BaseModel):
    session_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    spoken_text: Optional[str]=None
    detected_errors: Optional[str]=None
    character_response: Optional[str]=None
    emotion_state: Optional[str]=None
    interaction_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVoiceInteractionLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    spoken_text: Optional[str]=None
    detected_errors: Optional[str]=None
    character_response: Optional[str]=None
    emotion_state: Optional[str]=None
    interaction_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserAchievements(BaseModel):
    user_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFlashcardDecks(BaseModel):
    user_id: Union[int, float] = Field(...)
    material_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=200)
    subject_tag: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFlashcardDecksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    material_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=200)
    subject_tag: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCheckinSchedules(BaseModel):
    user_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    scheduled_time: str = Field(..., max_length=10)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCheckinSchedulesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    scheduled_time: str = Field(..., max_length=10)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionMaterials(BaseModel):
    session_id: Union[int, float] = Field(...)
    material_id: Union[int, float] = Field(...)
    linked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionMaterialsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    material_id: Union[int, float] = Field(...)
    linked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCharacters(BaseModel):
    name: str = Field(..., max_length=100)
    anime_series: str = Field(..., max_length=150)
    personality_type: str = Field(..., max_length=50)
    voice_profile_id: Optional[str]=None
    emotion_sprite_map: Optional[str]=None
    description: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCharactersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    anime_series: str = Field(..., max_length=150)
    personality_type: str = Field(..., max_length=50)
    voice_profile_id: Optional[str]=None
    emotion_sprite_map: Optional[str]=None
    description: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostQuizAnswers(BaseModel):
    quiz_session_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    user_answer: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    is_correct: Union[int, float] = Field(...)
    character_reaction: Optional[str]=None
    answered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizAnswersId(BaseModel):
    id: str = Field(..., max_length=100)
    quiz_session_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    user_answer: Optional[str]=None
    correct_answer: str = Field(..., max_length=100)
    is_correct: Union[int, float] = Field(...)
    character_reaction: Optional[str]=None
    answered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAchievements(BaseModel):
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_reward: Union[int, float] = Field(...)
    achievement_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_reward: Union[int, float] = Field(...)
    achievement_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFlashcards(BaseModel):
    deck_id: Union[int, float] = Field(...)
    question: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=100)
    mastery_level: Union[int, float] = Field(...)
    last_reviewed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFlashcardsId(BaseModel):
    id: str = Field(..., max_length=100)
    deck_id: Union[int, float] = Field(...)
    question: str = Field(..., max_length=100)
    answer: str = Field(..., max_length=100)
    mastery_level: Union[int, float] = Field(...)
    last_reviewed_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStudySessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudySessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCheckinLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_checkin_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCheckinLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_checkin_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudyMaterialsIdQueryParams(BaseModel):
    """Query parameter validation for get_study_materials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudyMaterialsIdQueryParams(BaseModel):
    """Query parameter validation for delete_study_materials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserMemoryNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_memory_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserMemoryNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_memory_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVoiceInteractionLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_voice_interaction_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVoiceInteractionLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_voice_interaction_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFlashcardDecksIdQueryParams(BaseModel):
    """Query parameter validation for get_flashcard_decks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFlashcardDecksIdQueryParams(BaseModel):
    """Query parameter validation for delete_flashcard_decks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCheckinSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for get_checkin_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCheckinSchedulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_checkin_schedules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionMaterialsIdQueryParams(BaseModel):
    """Query parameter validation for get_session_materials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionMaterialsIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_materials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCharactersIdQueryParams(BaseModel):
    """Query parameter validation for get_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCharactersIdQueryParams(BaseModel):
    """Query parameter validation for delete_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizAnswersIdQueryParams(BaseModel):
    """Query parameter validation for get_quiz_answers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizAnswersIdQueryParams(BaseModel):
    """Query parameter validation for delete_quiz_answers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFlashcardsIdQueryParams(BaseModel):
    """Query parameter validation for get_flashcards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFlashcardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_flashcards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
