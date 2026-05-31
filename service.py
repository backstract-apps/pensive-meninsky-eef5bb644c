from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_study_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.StudySessions)

    study_sessions_all = query.all()
    study_sessions_all = (
        [new_data.to_dict() for new_data in study_sessions_all]
        if study_sessions_all
        else study_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_all": study_sessions_all},
    }
    return res


async def get_study_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))

    study_sessions_one = query.first()

    study_sessions_one = (
        (
            study_sessions_one.to_dict()
            if hasattr(study_sessions_one, "to_dict")
            else vars(study_sessions_one)
        )
        if study_sessions_one
        else study_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_one": study_sessions_one},
    }
    return res


async def post_study_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudySessions,
):
    user_id: Union[int, float] = raw_data.user_id
    character_id: Union[int, float] = raw_data.character_id
    session_date: str = convert_to_datetime(raw_data.session_date)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    topics_covered: str = raw_data.topics_covered
    mistakes_flagged: str = raw_data.mistakes_flagged
    conversation_log: str = raw_data.conversation_log
    xp_earned: Union[int, float] = raw_data.xp_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "xp_earned": xp_earned,
        "ended_at_dt": ended_at_dt,
        "character_id": character_id,
        "session_date": session_date,
        "created_at_dt": created_at_dt,
        "topics_covered": topics_covered,
        "conversation_log": conversation_log,
        "duration_minutes": duration_minutes,
        "mistakes_flagged": mistakes_flagged,
    }
    new_study_sessions = models.StudySessions(**record_to_be_added)
    db.add(new_study_sessions)
    db.commit()
    db.refresh(new_study_sessions)
    study_sessions_inserted_record = new_study_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_inserted_record": study_sessions_inserted_record},
    }
    return res


async def put_study_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudySessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    character_id: Union[int, float] = raw_data.character_id
    session_date: str = convert_to_datetime(raw_data.session_date)
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    topics_covered: str = raw_data.topics_covered
    mistakes_flagged: str = raw_data.mistakes_flagged
    conversation_log: str = raw_data.conversation_log
    xp_earned: Union[int, float] = raw_data.xp_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))
    study_sessions_edited_record = query.first()

    if study_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "xp_earned": xp_earned,
            "ended_at_dt": ended_at_dt,
            "character_id": character_id,
            "session_date": session_date,
            "created_at_dt": created_at_dt,
            "topics_covered": topics_covered,
            "conversation_log": conversation_log,
            "duration_minutes": duration_minutes,
            "mistakes_flagged": mistakes_flagged,
        }.items():
            setattr(study_sessions_edited_record, key, value)

        db.commit()

        db.refresh(study_sessions_edited_record)

        study_sessions_edited_record = (
            study_sessions_edited_record.to_dict()
            if hasattr(study_sessions_edited_record, "to_dict")
            else vars(study_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_edited_record": study_sessions_edited_record},
    }
    return res


async def delete_study_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudySessions)
    query = query.filter(and_(models.StudySessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_sessions_deleted = record_to_delete.to_dict()
    else:
        study_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_sessions_deleted": study_sessions_deleted},
    }
    return res


async def get_checkin_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.CheckinLogs)

    checkin_logs_all = query.all()
    checkin_logs_all = (
        [new_data.to_dict() for new_data in checkin_logs_all]
        if checkin_logs_all
        else checkin_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_logs_all": checkin_logs_all},
    }
    return res


async def get_checkin_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CheckinLogs)
    query = query.filter(and_(models.CheckinLogs.id == id))

    checkin_logs_one = query.first()

    checkin_logs_one = (
        (
            checkin_logs_one.to_dict()
            if hasattr(checkin_logs_one, "to_dict")
            else vars(checkin_logs_one)
        )
        if checkin_logs_one
        else checkin_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_logs_one": checkin_logs_one},
    }
    return res


async def post_checkin_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostCheckinLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    character_id: Union[int, float] = raw_data.character_id
    message: str = raw_data.message
    was_acknowledged: Union[int, float] = raw_data.was_acknowledged
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)

    record_to_be_added = {
        "message": message,
        "user_id": user_id,
        "character_id": character_id,
        "triggered_at_dt": triggered_at_dt,
        "was_acknowledged": was_acknowledged,
        "acknowledged_at_dt": acknowledged_at_dt,
    }
    new_checkin_logs = models.CheckinLogs(**record_to_be_added)
    db.add(new_checkin_logs)
    db.commit()
    db.refresh(new_checkin_logs)
    checkin_logs_inserted_record = new_checkin_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_logs_inserted_record": checkin_logs_inserted_record},
    }
    return res


async def put_checkin_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCheckinLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    character_id: Union[int, float] = raw_data.character_id
    message: str = raw_data.message
    was_acknowledged: Union[int, float] = raw_data.was_acknowledged
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)

    query = db.query(models.CheckinLogs)
    query = query.filter(and_(models.CheckinLogs.id == id))
    checkin_logs_edited_record = query.first()

    if checkin_logs_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "user_id": user_id,
            "character_id": character_id,
            "triggered_at_dt": triggered_at_dt,
            "was_acknowledged": was_acknowledged,
            "acknowledged_at_dt": acknowledged_at_dt,
        }.items():
            setattr(checkin_logs_edited_record, key, value)

        db.commit()

        db.refresh(checkin_logs_edited_record)

        checkin_logs_edited_record = (
            checkin_logs_edited_record.to_dict()
            if hasattr(checkin_logs_edited_record, "to_dict")
            else vars(checkin_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_logs_edited_record": checkin_logs_edited_record},
    }
    return res


async def delete_checkin_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CheckinLogs)
    query = query.filter(and_(models.CheckinLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        checkin_logs_deleted = record_to_delete.to_dict()
    else:
        checkin_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_logs_deleted": checkin_logs_deleted},
    }
    return res


async def get_study_materials(
    request: Request,
    db: Session,
):

    query = db.query(models.StudyMaterials)

    study_materials_all = query.all()
    study_materials_all = (
        [new_data.to_dict() for new_data in study_materials_all]
        if study_materials_all
        else study_materials_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_materials_all": study_materials_all},
    }
    return res


async def get_study_materials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyMaterials)
    query = query.filter(and_(models.StudyMaterials.id == id))

    study_materials_one = query.first()

    study_materials_one = (
        (
            study_materials_one.to_dict()
            if hasattr(study_materials_one, "to_dict")
            else vars(study_materials_one)
        )
        if study_materials_one
        else study_materials_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_materials_one": study_materials_one},
    }
    return res


async def post_study_materials(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudyMaterials,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    subject_tag: str = raw_data.subject_tag
    file_type: str = raw_data.file_type
    raw_content: str = raw_data.raw_content
    processed_summary: str = raw_data.processed_summary
    flashcards_generated: str = raw_data.flashcards_generated
    quiz_questions_generated: str = raw_data.quiz_questions_generated
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "file_type": file_type,
        "raw_content": raw_content,
        "subject_tag": subject_tag,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "processed_summary": processed_summary,
        "flashcards_generated": flashcards_generated,
        "quiz_questions_generated": quiz_questions_generated,
    }
    new_study_materials = models.StudyMaterials(**record_to_be_added)
    db.add(new_study_materials)
    db.commit()
    db.refresh(new_study_materials)
    study_materials_inserted_record = new_study_materials.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_materials_inserted_record": study_materials_inserted_record},
    }
    return res


async def put_study_materials_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudyMaterialsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    subject_tag: str = raw_data.subject_tag
    file_type: str = raw_data.file_type
    raw_content: str = raw_data.raw_content
    processed_summary: str = raw_data.processed_summary
    flashcards_generated: str = raw_data.flashcards_generated
    quiz_questions_generated: str = raw_data.quiz_questions_generated
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.StudyMaterials)
    query = query.filter(and_(models.StudyMaterials.id == id))
    study_materials_edited_record = query.first()

    if study_materials_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "file_type": file_type,
            "raw_content": raw_content,
            "subject_tag": subject_tag,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "processed_summary": processed_summary,
            "flashcards_generated": flashcards_generated,
            "quiz_questions_generated": quiz_questions_generated,
        }.items():
            setattr(study_materials_edited_record, key, value)

        db.commit()

        db.refresh(study_materials_edited_record)

        study_materials_edited_record = (
            study_materials_edited_record.to_dict()
            if hasattr(study_materials_edited_record, "to_dict")
            else vars(study_materials_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_materials_edited_record": study_materials_edited_record},
    }
    return res


async def delete_study_materials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudyMaterials)
    query = query.filter(and_(models.StudyMaterials.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        study_materials_deleted = record_to_delete.to_dict()
    else:
        study_materials_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"study_materials_deleted": study_materials_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_user_memory_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.UserMemoryNotes)

    user_memory_notes_all = query.all()
    user_memory_notes_all = (
        [new_data.to_dict() for new_data in user_memory_notes_all]
        if user_memory_notes_all
        else user_memory_notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_memory_notes_all": user_memory_notes_all},
    }
    return res


async def get_quiz_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizSessions)

    quiz_sessions_all = query.all()
    quiz_sessions_all = (
        [new_data.to_dict() for new_data in quiz_sessions_all]
        if quiz_sessions_all
        else quiz_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_all": quiz_sessions_all},
    }
    return res


async def get_quiz_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizSessions)
    query = query.filter(and_(models.QuizSessions.id == id))

    quiz_sessions_one = query.first()

    quiz_sessions_one = (
        (
            quiz_sessions_one.to_dict()
            if hasattr(quiz_sessions_one, "to_dict")
            else vars(quiz_sessions_one)
        )
        if quiz_sessions_one
        else quiz_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_one": quiz_sessions_one},
    }
    return res


async def get_user_memory_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserMemoryNotes)
    query = query.filter(and_(models.UserMemoryNotes.id == id))

    user_memory_notes_one = query.first()

    user_memory_notes_one = (
        (
            user_memory_notes_one.to_dict()
            if hasattr(user_memory_notes_one, "to_dict")
            else vars(user_memory_notes_one)
        )
        if user_memory_notes_one
        else user_memory_notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_memory_notes_one": user_memory_notes_one},
    }
    return res


async def post_quiz_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    material_id: Union[int, float] = raw_data.material_id
    total_questions: Union[int, float] = raw_data.total_questions
    correct_answers: Union[int, float] = raw_data.correct_answers
    score_percentage: float = raw_data.score_percentage
    xp_awarded: Union[int, float] = raw_data.xp_awarded
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "session_id": session_id,
        "xp_awarded": xp_awarded,
        "material_id": material_id,
        "started_at_dt": started_at_dt,
        "completed_at_dt": completed_at_dt,
        "correct_answers": correct_answers,
        "total_questions": total_questions,
        "score_percentage": score_percentage,
    }
    new_quiz_sessions = models.QuizSessions(**record_to_be_added)
    db.add(new_quiz_sessions)
    db.commit()
    db.refresh(new_quiz_sessions)
    quiz_sessions_inserted_record = new_quiz_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_inserted_record": quiz_sessions_inserted_record},
    }
    return res


async def post_user_memory_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserMemoryNotes,
):
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    memory_type: str = raw_data.memory_type
    content: str = raw_data.content
    topic_tag: str = raw_data.topic_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "user_id": user_id,
        "topic_tag": topic_tag,
        "session_id": session_id,
        "memory_type": memory_type,
        "created_at_dt": created_at_dt,
    }
    new_user_memory_notes = models.UserMemoryNotes(**record_to_be_added)
    db.add(new_user_memory_notes)
    db.commit()
    db.refresh(new_user_memory_notes)
    user_memory_notes_inserted_record = new_user_memory_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_memory_notes_inserted_record": user_memory_notes_inserted_record
        },
    }
    return res


async def put_user_memory_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserMemoryNotesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    memory_type: str = raw_data.memory_type
    content: str = raw_data.content
    topic_tag: str = raw_data.topic_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserMemoryNotes)
    query = query.filter(and_(models.UserMemoryNotes.id == id))
    user_memory_notes_edited_record = query.first()

    if user_memory_notes_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "user_id": user_id,
            "topic_tag": topic_tag,
            "session_id": session_id,
            "memory_type": memory_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_memory_notes_edited_record, key, value)

        db.commit()

        db.refresh(user_memory_notes_edited_record)

        user_memory_notes_edited_record = (
            user_memory_notes_edited_record.to_dict()
            if hasattr(user_memory_notes_edited_record, "to_dict")
            else vars(user_memory_notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_memory_notes_edited_record": user_memory_notes_edited_record},
    }
    return res


async def delete_user_memory_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserMemoryNotes)
    query = query.filter(and_(models.UserMemoryNotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_memory_notes_deleted = record_to_delete.to_dict()
    else:
        user_memory_notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_memory_notes_deleted": user_memory_notes_deleted},
    }
    return res


async def put_quiz_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    material_id: Union[int, float] = raw_data.material_id
    total_questions: Union[int, float] = raw_data.total_questions
    correct_answers: Union[int, float] = raw_data.correct_answers
    score_percentage: float = raw_data.score_percentage
    xp_awarded: Union[int, float] = raw_data.xp_awarded
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.QuizSessions)
    query = query.filter(and_(models.QuizSessions.id == id))
    quiz_sessions_edited_record = query.first()

    if quiz_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "session_id": session_id,
            "xp_awarded": xp_awarded,
            "material_id": material_id,
            "started_at_dt": started_at_dt,
            "completed_at_dt": completed_at_dt,
            "correct_answers": correct_answers,
            "total_questions": total_questions,
            "score_percentage": score_percentage,
        }.items():
            setattr(quiz_sessions_edited_record, key, value)

        db.commit()

        db.refresh(quiz_sessions_edited_record)

        quiz_sessions_edited_record = (
            quiz_sessions_edited_record.to_dict()
            if hasattr(quiz_sessions_edited_record, "to_dict")
            else vars(quiz_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_edited_record": quiz_sessions_edited_record},
    }
    return res


async def delete_quiz_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizSessions)
    query = query.filter(and_(models.QuizSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_sessions_deleted = record_to_delete.to_dict()
    else:
        quiz_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_sessions_deleted": quiz_sessions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """nlYRNVjxvDU7iHOdZXV_uSsVgMkxT06Zg_Mh_RCjros="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    selected_character_id: Union[int, float] = raw_data.selected_character_id
    xp_points: Union[int, float] = raw_data.xp_points
    study_streak: Union[int, float] = raw_data.study_streak
    last_active_dt: str = convert_to_datetime(raw_data.last_active_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "xp_points": xp_points,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "study_streak": study_streak,
        "updated_at_dt": updated_at_dt,
        "last_active_dt": last_active_dt,
        "selected_character_id": selected_character_id,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    selected_character_id: Union[int, float] = raw_data.selected_character_id
    xp_points: Union[int, float] = raw_data.xp_points
    study_streak: Union[int, float] = raw_data.study_streak
    last_active_dt: str = convert_to_datetime(raw_data.last_active_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "xp_points": xp_points,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "study_streak": study_streak,
            "updated_at_dt": updated_at_dt,
            "last_active_dt": last_active_dt,
            "selected_character_id": selected_character_id,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_voice_interaction_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.VoiceInteractionLogs)

    voice_interaction_logs_all = query.all()
    voice_interaction_logs_all = (
        [new_data.to_dict() for new_data in voice_interaction_logs_all]
        if voice_interaction_logs_all
        else voice_interaction_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_interaction_logs_all": voice_interaction_logs_all},
    }
    return res


async def get_voice_interaction_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceInteractionLogs)
    query = query.filter(and_(models.VoiceInteractionLogs.id == id))

    voice_interaction_logs_one = query.first()

    voice_interaction_logs_one = (
        (
            voice_interaction_logs_one.to_dict()
            if hasattr(voice_interaction_logs_one, "to_dict")
            else vars(voice_interaction_logs_one)
        )
        if voice_interaction_logs_one
        else voice_interaction_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_interaction_logs_one": voice_interaction_logs_one},
    }
    return res


async def post_voice_interaction_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostVoiceInteractionLogs,
):
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    spoken_text: str = raw_data.spoken_text
    detected_errors: str = raw_data.detected_errors
    character_response: str = raw_data.character_response
    emotion_state: str = raw_data.emotion_state
    interaction_dt: str = convert_to_datetime(raw_data.interaction_dt)

    record_to_be_added = {
        "user_id": user_id,
        "session_id": session_id,
        "spoken_text": spoken_text,
        "emotion_state": emotion_state,
        "interaction_dt": interaction_dt,
        "detected_errors": detected_errors,
        "character_response": character_response,
    }
    new_voice_interaction_logs = models.VoiceInteractionLogs(**record_to_be_added)
    db.add(new_voice_interaction_logs)
    db.commit()
    db.refresh(new_voice_interaction_logs)
    voice_interaction_logs_inserted_record = new_voice_interaction_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "voice_interaction_logs_inserted_record": voice_interaction_logs_inserted_record
        },
    }
    return res


async def put_voice_interaction_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVoiceInteractionLogsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    spoken_text: str = raw_data.spoken_text
    detected_errors: str = raw_data.detected_errors
    character_response: str = raw_data.character_response
    emotion_state: str = raw_data.emotion_state
    interaction_dt: str = convert_to_datetime(raw_data.interaction_dt)

    query = db.query(models.VoiceInteractionLogs)
    query = query.filter(and_(models.VoiceInteractionLogs.id == id))
    voice_interaction_logs_edited_record = query.first()

    if voice_interaction_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "session_id": session_id,
            "spoken_text": spoken_text,
            "emotion_state": emotion_state,
            "interaction_dt": interaction_dt,
            "detected_errors": detected_errors,
            "character_response": character_response,
        }.items():
            setattr(voice_interaction_logs_edited_record, key, value)

        db.commit()

        db.refresh(voice_interaction_logs_edited_record)

        voice_interaction_logs_edited_record = (
            voice_interaction_logs_edited_record.to_dict()
            if hasattr(voice_interaction_logs_edited_record, "to_dict")
            else vars(voice_interaction_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "voice_interaction_logs_edited_record": voice_interaction_logs_edited_record
        },
    }
    return res


async def put_user_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserAchievementsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))
    user_achievements_edited_record = query.first()

    if user_achievements_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "earned_at_dt": earned_at_dt,
            "achievement_id": achievement_id,
        }.items():
            setattr(user_achievements_edited_record, key, value)

        db.commit()

        db.refresh(user_achievements_edited_record)

        user_achievements_edited_record = (
            user_achievements_edited_record.to_dict()
            if hasattr(user_achievements_edited_record, "to_dict")
            else vars(user_achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_edited_record": user_achievements_edited_record},
    }
    return res


async def delete_voice_interaction_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceInteractionLogs)
    query = query.filter(and_(models.VoiceInteractionLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        voice_interaction_logs_deleted = record_to_delete.to_dict()
    else:
        voice_interaction_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_interaction_logs_deleted": voice_interaction_logs_deleted},
    }
    return res


async def get_user_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.UserAchievements)

    user_achievements_all = query.all()
    user_achievements_all = (
        [new_data.to_dict() for new_data in user_achievements_all]
        if user_achievements_all
        else user_achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_all": user_achievements_all},
    }
    return res


async def get_user_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))

    user_achievements_one = query.first()

    user_achievements_one = (
        (
            user_achievements_one.to_dict()
            if hasattr(user_achievements_one, "to_dict")
            else vars(user_achievements_one)
        )
        if user_achievements_one
        else user_achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_one": user_achievements_one},
    }
    return res


async def post_user_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserAchievements,
):
    user_id: Union[int, float] = raw_data.user_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "earned_at_dt": earned_at_dt,
        "achievement_id": achievement_id,
    }
    new_user_achievements = models.UserAchievements(**record_to_be_added)
    db.add(new_user_achievements)
    db.commit()
    db.refresh(new_user_achievements)
    user_achievements_inserted_record = new_user_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_achievements_inserted_record": user_achievements_inserted_record
        },
    }
    return res


async def delete_user_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserAchievements)
    query = query.filter(and_(models.UserAchievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_achievements_deleted = record_to_delete.to_dict()
    else:
        user_achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_achievements_deleted": user_achievements_deleted},
    }
    return res


async def get_flashcard_decks(
    request: Request,
    db: Session,
):

    query = db.query(models.FlashcardDecks)

    flashcard_decks_all = query.all()
    flashcard_decks_all = (
        [new_data.to_dict() for new_data in flashcard_decks_all]
        if flashcard_decks_all
        else flashcard_decks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_all": flashcard_decks_all},
    }
    return res


async def get_flashcard_decks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FlashcardDecks)
    query = query.filter(and_(models.FlashcardDecks.id == id))

    flashcard_decks_one = query.first()

    flashcard_decks_one = (
        (
            flashcard_decks_one.to_dict()
            if hasattr(flashcard_decks_one, "to_dict")
            else vars(flashcard_decks_one)
        )
        if flashcard_decks_one
        else flashcard_decks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_one": flashcard_decks_one},
    }
    return res


async def post_flashcard_decks(
    request: Request,
    db: Session,
    raw_data: schemas.PostFlashcardDecks,
):
    user_id: Union[int, float] = raw_data.user_id
    material_id: Union[int, float] = raw_data.material_id
    title: str = raw_data.title
    subject_tag: str = raw_data.subject_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "material_id": material_id,
        "subject_tag": subject_tag,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_flashcard_decks = models.FlashcardDecks(**record_to_be_added)
    db.add(new_flashcard_decks)
    db.commit()
    db.refresh(new_flashcard_decks)
    flashcard_decks_inserted_record = new_flashcard_decks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_inserted_record": flashcard_decks_inserted_record},
    }
    return res


async def put_flashcard_decks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFlashcardDecksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    material_id: Union[int, float] = raw_data.material_id
    title: str = raw_data.title
    subject_tag: str = raw_data.subject_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FlashcardDecks)
    query = query.filter(and_(models.FlashcardDecks.id == id))
    flashcard_decks_edited_record = query.first()

    if flashcard_decks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "material_id": material_id,
            "subject_tag": subject_tag,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(flashcard_decks_edited_record, key, value)

        db.commit()

        db.refresh(flashcard_decks_edited_record)

        flashcard_decks_edited_record = (
            flashcard_decks_edited_record.to_dict()
            if hasattr(flashcard_decks_edited_record, "to_dict")
            else vars(flashcard_decks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_edited_record": flashcard_decks_edited_record},
    }
    return res


async def delete_flashcard_decks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FlashcardDecks)
    query = query.filter(and_(models.FlashcardDecks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        flashcard_decks_deleted = record_to_delete.to_dict()
    else:
        flashcard_decks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcard_decks_deleted": flashcard_decks_deleted},
    }
    return res


async def get_session_materials(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionMaterials)

    session_materials_all = query.all()
    session_materials_all = (
        [new_data.to_dict() for new_data in session_materials_all]
        if session_materials_all
        else session_materials_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_materials_all": session_materials_all},
    }
    return res


async def get_checkin_schedules(
    request: Request,
    db: Session,
):

    query = db.query(models.CheckinSchedules)

    checkin_schedules_all = query.all()
    checkin_schedules_all = (
        [new_data.to_dict() for new_data in checkin_schedules_all]
        if checkin_schedules_all
        else checkin_schedules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_schedules_all": checkin_schedules_all},
    }
    return res


async def get_checkin_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CheckinSchedules)
    query = query.filter(and_(models.CheckinSchedules.id == id))

    checkin_schedules_one = query.first()

    checkin_schedules_one = (
        (
            checkin_schedules_one.to_dict()
            if hasattr(checkin_schedules_one, "to_dict")
            else vars(checkin_schedules_one)
        )
        if checkin_schedules_one
        else checkin_schedules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_schedules_one": checkin_schedules_one},
    }
    return res


async def post_checkin_schedules(
    request: Request,
    db: Session,
    raw_data: schemas.PostCheckinSchedules,
):
    user_id: Union[int, float] = raw_data.user_id
    character_id: Union[int, float] = raw_data.character_id
    scheduled_time: str = convert_to_datetime(raw_data.scheduled_time)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "character_id": character_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "scheduled_time": scheduled_time,
    }
    new_checkin_schedules = models.CheckinSchedules(**record_to_be_added)
    db.add(new_checkin_schedules)
    db.commit()
    db.refresh(new_checkin_schedules)
    checkin_schedules_inserted_record = new_checkin_schedules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "checkin_schedules_inserted_record": checkin_schedules_inserted_record
        },
    }
    return res


async def put_checkin_schedules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCheckinSchedulesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    character_id: Union[int, float] = raw_data.character_id
    scheduled_time: str = convert_to_datetime(raw_data.scheduled_time)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CheckinSchedules)
    query = query.filter(and_(models.CheckinSchedules.id == id))
    checkin_schedules_edited_record = query.first()

    if checkin_schedules_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "character_id": character_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "scheduled_time": scheduled_time,
        }.items():
            setattr(checkin_schedules_edited_record, key, value)

        db.commit()

        db.refresh(checkin_schedules_edited_record)

        checkin_schedules_edited_record = (
            checkin_schedules_edited_record.to_dict()
            if hasattr(checkin_schedules_edited_record, "to_dict")
            else vars(checkin_schedules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_schedules_edited_record": checkin_schedules_edited_record},
    }
    return res


async def delete_checkin_schedules_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CheckinSchedules)
    query = query.filter(and_(models.CheckinSchedules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        checkin_schedules_deleted = record_to_delete.to_dict()
    else:
        checkin_schedules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"checkin_schedules_deleted": checkin_schedules_deleted},
    }
    return res


async def get_session_materials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionMaterials)
    query = query.filter(and_(models.SessionMaterials.id == id))

    session_materials_one = query.first()

    session_materials_one = (
        (
            session_materials_one.to_dict()
            if hasattr(session_materials_one, "to_dict")
            else vars(session_materials_one)
        )
        if session_materials_one
        else session_materials_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_materials_one": session_materials_one},
    }
    return res


async def post_session_materials(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionMaterials,
):
    session_id: Union[int, float] = raw_data.session_id
    material_id: Union[int, float] = raw_data.material_id
    linked_at_dt: str = convert_to_datetime(raw_data.linked_at_dt)

    record_to_be_added = {
        "session_id": session_id,
        "material_id": material_id,
        "linked_at_dt": linked_at_dt,
    }
    new_session_materials = models.SessionMaterials(**record_to_be_added)
    db.add(new_session_materials)
    db.commit()
    db.refresh(new_session_materials)
    session_materials_inserted_record = new_session_materials.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "session_materials_inserted_record": session_materials_inserted_record
        },
    }
    return res


async def get_characters(
    request: Request,
    db: Session,
):

    query = db.query(models.Characters)

    characters_all = query.all()
    characters_all = (
        [new_data.to_dict() for new_data in characters_all]
        if characters_all
        else characters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_all": characters_all},
    }
    return res


async def put_session_materials_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionMaterialsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    material_id: Union[int, float] = raw_data.material_id
    linked_at_dt: str = convert_to_datetime(raw_data.linked_at_dt)

    query = db.query(models.SessionMaterials)
    query = query.filter(and_(models.SessionMaterials.id == id))
    session_materials_edited_record = query.first()

    if session_materials_edited_record:
        for key, value in {
            "id": id,
            "session_id": session_id,
            "material_id": material_id,
            "linked_at_dt": linked_at_dt,
        }.items():
            setattr(session_materials_edited_record, key, value)

        db.commit()

        db.refresh(session_materials_edited_record)

        session_materials_edited_record = (
            session_materials_edited_record.to_dict()
            if hasattr(session_materials_edited_record, "to_dict")
            else vars(session_materials_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_materials_edited_record": session_materials_edited_record},
    }
    return res


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def delete_session_materials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionMaterials)
    query = query.filter(and_(models.SessionMaterials.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_materials_deleted = record_to_delete.to_dict()
    else:
        session_materials_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_materials_deleted": session_materials_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyZXNodml0aGFhZGFzaUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIzYWM0ZTQyMTBhYWY0MDAwOTdhMjc4MjMzODQ4ODM2MSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJSZXNodml0aGFEYXNpIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgwODIxNDUzLCAiZXhwaXJ5X3RpbWUiOiAxNzgwODIxNDUzffplJLD4GGkVRexZkYvIiwr73-WGIWPVl4gAPMZu3ASsVmJ3-YCfl3HZf9ZxB_pBXbfis6DrOOZiQTMzzCdusgg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_18f0d689c0f7479cab5b716b70cd2533",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))

    characters_one = query.first()

    characters_one = (
        (
            characters_one.to_dict()
            if hasattr(characters_one, "to_dict")
            else vars(characters_one)
        )
        if characters_one
        else characters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_one": characters_one},
    }
    return res


async def post_characters(
    request: Request,
    db: Session,
    raw_data: schemas.PostCharacters,
):
    name: str = raw_data.name
    anime_series: str = raw_data.anime_series
    personality_type: str = raw_data.personality_type
    voice_profile_id: str = raw_data.voice_profile_id
    emotion_sprite_map: str = raw_data.emotion_sprite_map
    description: str = raw_data.description
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_default": is_default,
        "description": description,
        "anime_series": anime_series,
        "created_at_dt": created_at_dt,
        "personality_type": personality_type,
        "voice_profile_id": voice_profile_id,
        "emotion_sprite_map": emotion_sprite_map,
    }
    new_characters = models.Characters(**record_to_be_added)
    db.add(new_characters)
    db.commit()
    db.refresh(new_characters)
    characters_inserted_record = new_characters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_inserted_record": characters_inserted_record},
    }
    return res


async def put_characters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCharactersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    anime_series: str = raw_data.anime_series
    personality_type: str = raw_data.personality_type
    voice_profile_id: str = raw_data.voice_profile_id
    emotion_sprite_map: str = raw_data.emotion_sprite_map
    description: str = raw_data.description
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))
    characters_edited_record = query.first()

    if characters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_default": is_default,
            "description": description,
            "anime_series": anime_series,
            "created_at_dt": created_at_dt,
            "personality_type": personality_type,
            "voice_profile_id": voice_profile_id,
            "emotion_sprite_map": emotion_sprite_map,
        }.items():
            setattr(characters_edited_record, key, value)

        db.commit()

        db.refresh(characters_edited_record)

        characters_edited_record = (
            characters_edited_record.to_dict()
            if hasattr(characters_edited_record, "to_dict")
            else vars(characters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_edited_record": characters_edited_record},
    }
    return res


async def delete_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        characters_deleted = record_to_delete.to_dict()
    else:
        characters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_deleted": characters_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """nlYRNVjxvDU7iHOdZXV_uSsVgMkxT06Zg_Mh_RCjros="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_quiz_answers(
    request: Request,
    db: Session,
):

    query = db.query(models.QuizAnswers)

    quiz_answers_all = query.all()
    quiz_answers_all = (
        [new_data.to_dict() for new_data in quiz_answers_all]
        if quiz_answers_all
        else quiz_answers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_answers_all": quiz_answers_all},
    }
    return res


async def get_quiz_answers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAnswers)
    query = query.filter(and_(models.QuizAnswers.id == id))

    quiz_answers_one = query.first()

    quiz_answers_one = (
        (
            quiz_answers_one.to_dict()
            if hasattr(quiz_answers_one, "to_dict")
            else vars(quiz_answers_one)
        )
        if quiz_answers_one
        else quiz_answers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_answers_one": quiz_answers_one},
    }
    return res


async def post_quiz_answers(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizAnswers,
):
    quiz_session_id: Union[int, float] = raw_data.quiz_session_id
    question_text: str = raw_data.question_text
    user_answer: str = raw_data.user_answer
    correct_answer: str = raw_data.correct_answer
    is_correct: Union[int, float] = raw_data.is_correct
    character_reaction: str = raw_data.character_reaction
    answered_at_dt: str = convert_to_datetime(raw_data.answered_at_dt)

    record_to_be_added = {
        "is_correct": is_correct,
        "user_answer": user_answer,
        "question_text": question_text,
        "answered_at_dt": answered_at_dt,
        "correct_answer": correct_answer,
        "quiz_session_id": quiz_session_id,
        "character_reaction": character_reaction,
    }
    new_quiz_answers = models.QuizAnswers(**record_to_be_added)
    db.add(new_quiz_answers)
    db.commit()
    db.refresh(new_quiz_answers)
    quiz_answers_inserted_record = new_quiz_answers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_answers_inserted_record": quiz_answers_inserted_record},
    }
    return res


async def put_quiz_answers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizAnswersId,
):
    id: str = raw_data.id
    quiz_session_id: Union[int, float] = raw_data.quiz_session_id
    question_text: str = raw_data.question_text
    user_answer: str = raw_data.user_answer
    correct_answer: str = raw_data.correct_answer
    is_correct: Union[int, float] = raw_data.is_correct
    character_reaction: str = raw_data.character_reaction
    answered_at_dt: str = convert_to_datetime(raw_data.answered_at_dt)

    query = db.query(models.QuizAnswers)
    query = query.filter(and_(models.QuizAnswers.id == id))
    quiz_answers_edited_record = query.first()

    if quiz_answers_edited_record:
        for key, value in {
            "id": id,
            "is_correct": is_correct,
            "user_answer": user_answer,
            "question_text": question_text,
            "answered_at_dt": answered_at_dt,
            "correct_answer": correct_answer,
            "quiz_session_id": quiz_session_id,
            "character_reaction": character_reaction,
        }.items():
            setattr(quiz_answers_edited_record, key, value)

        db.commit()

        db.refresh(quiz_answers_edited_record)

        quiz_answers_edited_record = (
            quiz_answers_edited_record.to_dict()
            if hasattr(quiz_answers_edited_record, "to_dict")
            else vars(quiz_answers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_answers_edited_record": quiz_answers_edited_record},
    }
    return res


async def delete_quiz_answers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.QuizAnswers)
    query = query.filter(and_(models.QuizAnswers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quiz_answers_deleted = record_to_delete.to_dict()
    else:
        quiz_answers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quiz_answers_deleted": quiz_answers_deleted},
    }
    return res


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def get_flashcards(
    request: Request,
    db: Session,
):

    query = db.query(models.Flashcards)

    flashcards_all = query.all()
    flashcards_all = (
        [new_data.to_dict() for new_data in flashcards_all]
        if flashcards_all
        else flashcards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_all": flashcards_all},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    name: str = raw_data.name
    description: str = raw_data.description
    badge_icon_url: str = raw_data.badge_icon_url
    xp_reward: Union[int, float] = raw_data.xp_reward
    achievement_type: str = raw_data.achievement_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "xp_reward": xp_reward,
        "description": description,
        "created_at_dt": created_at_dt,
        "badge_icon_url": badge_icon_url,
        "achievement_type": achievement_type,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
    }
    return res


async def get_flashcards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Flashcards)
    query = query.filter(and_(models.Flashcards.id == id))

    flashcards_one = query.first()

    flashcards_one = (
        (
            flashcards_one.to_dict()
            if hasattr(flashcards_one, "to_dict")
            else vars(flashcards_one)
        )
        if flashcards_one
        else flashcards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_one": flashcards_one},
    }
    return res


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    badge_icon_url: str = raw_data.badge_icon_url
    xp_reward: Union[int, float] = raw_data.xp_reward
    achievement_type: str = raw_data.achievement_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "xp_reward": xp_reward,
            "description": description,
            "created_at_dt": created_at_dt,
            "badge_icon_url": badge_icon_url,
            "achievement_type": achievement_type,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
    }
    return res


async def post_flashcards(
    request: Request,
    db: Session,
    raw_data: schemas.PostFlashcards,
):
    deck_id: Union[int, float] = raw_data.deck_id
    question: str = raw_data.question
    answer: str = raw_data.answer
    mastery_level: Union[int, float] = raw_data.mastery_level
    last_reviewed_dt: str = convert_to_datetime(raw_data.last_reviewed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "answer": answer,
        "deck_id": deck_id,
        "question": question,
        "created_at_dt": created_at_dt,
        "mastery_level": mastery_level,
        "last_reviewed_dt": last_reviewed_dt,
    }
    new_flashcards = models.Flashcards(**record_to_be_added)
    db.add(new_flashcards)
    db.commit()
    db.refresh(new_flashcards)
    flashcards_inserted_record = new_flashcards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_inserted_record": flashcards_inserted_record},
    }
    return res


async def put_flashcards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFlashcardsId,
):
    id: str = raw_data.id
    deck_id: Union[int, float] = raw_data.deck_id
    question: str = raw_data.question
    answer: str = raw_data.answer
    mastery_level: Union[int, float] = raw_data.mastery_level
    last_reviewed_dt: str = convert_to_datetime(raw_data.last_reviewed_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Flashcards)
    query = query.filter(and_(models.Flashcards.id == id))
    flashcards_edited_record = query.first()

    if flashcards_edited_record:
        for key, value in {
            "id": id,
            "answer": answer,
            "deck_id": deck_id,
            "question": question,
            "created_at_dt": created_at_dt,
            "mastery_level": mastery_level,
            "last_reviewed_dt": last_reviewed_dt,
        }.items():
            setattr(flashcards_edited_record, key, value)

        db.commit()

        db.refresh(flashcards_edited_record)

        flashcards_edited_record = (
            flashcards_edited_record.to_dict()
            if hasattr(flashcards_edited_record, "to_dict")
            else vars(flashcards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_edited_record": flashcards_edited_record},
    }
    return res


async def delete_flashcards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Flashcards)
    query = query.filter(and_(models.Flashcards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        flashcards_deleted = record_to_delete.to_dict()
    else:
        flashcards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"flashcards_deleted": flashcards_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """nlYRNVjxvDU7iHOdZXV_uSsVgMkxT06Zg_Mh_RCjros=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
