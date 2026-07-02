from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


def build_client(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path}/test.db",
        connect_args={"check_same_thread": False},
        future=True,
    )
    testing_session = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_health_endpoint(tmp_path):
    client = build_client(tmp_path)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    app.dependency_overrides.clear()


def test_author_book_loan_lifecycle(tmp_path):
    client = build_client(tmp_path)

    author_response = client.post("/authors", json={"name": "Victor Hugo"})
    assert author_response.status_code == 201
    author_id = author_response.json()["id"]

    book_response = client.post(
        "/books",
        json={
            "title": "Les Misérables",
            "category": "Roman",
            "total_copies": 1,
            "author_id": author_id,
        },
    )
    assert book_response.status_code == 201
    book = book_response.json()
    assert book["available_copies"] == 1

    search_response = client.get("/books", params={"search": "Roman"})
    assert search_response.status_code == 200
    assert len(search_response.json()) == 1

    loan_response = client.post(
        "/loans",
        json={"book_id": book["id"], "borrower_name": "Amina El Fassi"},
    )
    assert loan_response.status_code == 201
    loan_id = loan_response.json()["id"]

    unavailable_response = client.post(
        "/loans",
        json={"book_id": book["id"], "borrower_name": "Youssef Amrani"},
    )
    assert unavailable_response.status_code == 400

    active_loans = client.get("/loans", params={"active": "true"})
    assert active_loans.status_code == 200
    assert len(active_loans.json()) == 1

    return_response = client.post(f"/loans/{loan_id}/return")
    assert return_response.status_code == 200
    assert return_response.json()["returned_at"] is not None

    updated_book = client.get(f"/books/{book['id']}")
    assert updated_book.json()["available_copies"] == 1
    app.dependency_overrides.clear()


def test_author_name_must_be_unique(tmp_path):
    client = build_client(tmp_path)
    first_response = client.post("/authors", json={"name": "George Orwell"})
    second_response = client.post("/authors", json={"name": "George Orwell"})
    assert first_response.status_code == 201
    assert second_response.status_code == 409
    app.dependency_overrides.clear()
