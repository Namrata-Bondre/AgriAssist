
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from database.users import add_user, verify_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/register")
def register(data: RegisterRequest):
    if len(data.password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 8 characters long."
        )

    try:
        result = add_user(
            data.name,
            str(data.email),
            data.password,
            data.phone
        )
        return result
    except Exception as exc:
        message = str(exc)
        if "UNIQUE" in message.upper() or "DUPLICATE" in message.upper():
            raise HTTPException(status_code=409, detail="Email already registered.")
        raise HTTPException(status_code=500, detail="Could not register user.")


@router.post("/login")
def login(data: LoginRequest):
    user = verify_user(str(data.email), data.password)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    return {"success": True, "user": user}
