from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
import logging

from app.database import get_db
from app.models import Project, User
from app.schemas import ProjectCreate, ProjectResponse, ProjectDetail
from app.routers.auth import get_current_user_id

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Create a new project"""
    try:
        # For MVP, create or get default user
        db_user = db.query(User).filter(User.id == UUID(user_id)).first()
        if not db_user:
            db_user = User(id=UUID(user_id), email="user@example.com")
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
        
        db_project = Project(
            title=project.title,
            user_id=db_user.id
        )
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        logger.info(f"Created project {db_project.id} for user {user_id}")
        return db_project
    except Exception as e:
        logger.error(f"Error creating project: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create project"
        )

@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """List all projects for the authenticated user"""
    projects = db.query(Project).filter(
        Project.user_id == UUID(user_id)
    ).offset(skip).limit(limit).all()
    return projects

@router.get("/{project_id}", response_model=ProjectDetail)
async def get_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Get project details"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == UUID(user_id)
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return project

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: UUID,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id)
):
    """Delete a project"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == UUID(user_id)
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    db.delete(project)
    db.commit()
    return None
