"""FastAPI application for the DevOps mini-project."""

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Author, Book, Loan, utc_now
from app.schemas import (
    AuthorCreate,
    AuthorRead,
    BookCreate,
    BookRead,
    BookUpdate,
    HealthRead,
    LoanCreate,
    LoanRead,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API de gestion de bibliothèque",
    version="1.0.0",
    description="Mini-projet DevOps : API REST avec Git, Docker, tests et CI/CD.",
)


@app.get("/", response_model=HealthRead, tags=["health"])
def root() -> HealthRead:
    return HealthRead(status="ok", service="library-api")


@app.get("/health", response_model=HealthRead, tags=["health"])
def health() -> HealthRead:
    return HealthRead(status="ok", service="library-api")


@app.post("/authors", response_model=AuthorRead, status_code=status.HTTP_201_CREATED, tags=["authors"])
def create_author(payload: AuthorCreate, db: Session = Depends(get_db)) -> Author:
    existing_author = db.scalar(select(Author).where(Author.name == payload.name))
    if existing_author:
        raise HTTPException(status_code=409, detail="Author already exists")

    author = Author(name=payload.name)
    db.add(author)
    db.commit()
    db.refresh(author)
    return author


@app.get("/authors", response_model=list[AuthorRead], tags=["authors"])
def list_authors(db: Session = Depends(get_db)) -> list[Author]:
    return list(db.scalars(select(Author).order_by(Author.name)))


@app.post("/books", response_model=BookRead, status_code=status.HTTP_201_CREATED, tags=["books"])
def create_book(payload: BookCreate, db: Session = Depends(get_db)) -> Book:
    author = db.get(Author, payload.author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    book = Book(
        title=payload.title,
        category=payload.category,
        total_copies=payload.total_copies,
        available_copies=payload.total_copies,
        author_id=payload.author_id,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@app.get("/books", response_model=list[BookRead], tags=["books"])
def list_books(
    search: str | None = Query(default=None, description="Recherche par titre ou catégorie"),
    db: Session = Depends(get_db),
) -> list[Book]:
    query = select(Book).order_by(Book.title)
    if search:
        like_value = f"%{search}%"
        query = query.where(or_(Book.title.ilike(like_value), Book.category.ilike(like_value)))
    return list(db.scalars(query))


@app.get("/books/{book_id}", response_model=BookRead, tags=["books"])
def get_book(book_id: int, db: Session = Depends(get_db)) -> Book:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.put("/books/{book_id}", response_model=BookRead, tags=["books"])
def update_book(book_id: int, payload: BookUpdate, db: Session = Depends(get_db)) -> Book:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if payload.author_id is not None and not db.get(Author, payload.author_id):
        raise HTTPException(status_code=404, detail="Author not found")

    if payload.title is not None:
        book.title = payload.title
    if payload.category is not None:
        book.category = payload.category
    if payload.author_id is not None:
        book.author_id = payload.author_id
    if payload.total_copies is not None:
        borrowed_count = book.total_copies - book.available_copies
        if payload.total_copies < borrowed_count:
            raise HTTPException(
                status_code=400,
                detail="Total copies cannot be lower than the number of active loans",
            )
        book.total_copies = payload.total_copies
        book.available_copies = payload.total_copies - borrowed_count

    db.commit()
    db.refresh(book)
    return book


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["books"])
def delete_book(book_id: int, db: Session = Depends(get_db)) -> None:
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    active_loan = db.scalar(
        select(Loan).where(Loan.book_id == book_id, Loan.returned_at.is_(None)).limit(1)
    )
    if active_loan:
        raise HTTPException(status_code=400, detail="Book has an active loan")

    db.delete(book)
    db.commit()


@app.post("/loans", response_model=LoanRead, status_code=status.HTTP_201_CREATED, tags=["loans"])
def create_loan(payload: LoanCreate, db: Session = Depends(get_db)) -> Loan:
    book = db.get(Book, payload.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.available_copies < 1:
        raise HTTPException(status_code=400, detail="Book is not available")

    book.available_copies -= 1
    loan = Loan(book_id=payload.book_id, borrower_name=payload.borrower_name)
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan


@app.get("/loans", response_model=list[LoanRead], tags=["loans"])
def list_loans(
    active: bool | None = Query(default=None, description="true = emprunts en cours"),
    db: Session = Depends(get_db),
) -> list[Loan]:
    query = select(Loan).order_by(Loan.borrowed_at.desc())
    if active is True:
        query = query.where(Loan.returned_at.is_(None))
    elif active is False:
        query = query.where(Loan.returned_at.is_not(None))
    return list(db.scalars(query))


@app.post("/loans/{loan_id}/return", response_model=LoanRead, tags=["loans"])
def return_book(loan_id: int, db: Session = Depends(get_db)) -> Loan:
    loan = db.get(Loan, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    if loan.returned_at is not None:
        raise HTTPException(status_code=400, detail="Loan already returned")

    book = db.get(Book, loan.book_id)
    if book:
        book.available_copies += 1
    loan.returned_at = utc_now()
    db.commit()
    db.refresh(loan)
    return loan
