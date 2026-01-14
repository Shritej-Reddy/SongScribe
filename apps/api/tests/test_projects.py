import pytest
from fastapi.testclient import TestClient
from app.database import SessionLocal, Base, engine
from app.models import User, Project
from main import app

# Create test database
Base.metadata.create_all(bind=engine)

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def test_user(db):
    user = User(id="00000000-0000-0000-0000-000000000000", email="test@example.com")
    db.add(user)
    db.commit()
    return user

def test_create_project(client, test_user):
    response = client.post(
        "/api/v1/projects",
        json={"title": "Test Project"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Project"
    assert "id" in data

def test_list_projects(client, test_user):
    # Create a project first
    client.post("/api/v1/projects", json={"title": "Test Project"})
    
    response = client.get("/api/v1/projects")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

def test_get_project(client, test_user):
    # Create a project
    create_response = client.post("/api/v1/projects", json={"title": "Test Project"})
    project_id = create_response.json()["id"]
    
    response = client.get(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Project"
