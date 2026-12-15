
from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
from email_validator import validate_email, EmailNotValidError

from .database import Base, engine, get_db
from .models import User
from .schemas import UserCreate, UserResponse
from .security import crypt_context

app = FastAPI(title="E-commerce API")

# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {"message": "E-commerce API is running"}


@app.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    # Validate email
    try:
        validate_email(user.email, check_deliverability=False)
    except EmailNotValidError:
        raise HTTPException(
            status_code=400,
            detail="Invalid email format"
        )

    # Validate password
    if not user.password:
        raise HTTPException(
            status_code=400,
            detail="Password is required"
        )

    if len(user.password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 8 characters long"
        )

    # Check duplicate email
    existing_user = (
        db.query(User)
        .filter(User.email == user.email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = crypt_context.hash(user.password)

    # Save user
    db_user = User(
        email=user.email,
        hashed_password=hashed_password
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user
