import os, time
import jwt
from jose import jwt as verify, JWTError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from dotenv import load_dotenv
from Feature_Generation import ROOT

load_dotenv(ROOT / ".env")
secret = os.environ["JWT_SECRET"]


def issue(subject):
    return jwt.encode(
        {"sub": subject, "exp": int(time.time()) + 7200}, secret, algorithm="HS256"
    )


def operator(credentials=Depends(HTTPBearer(auto_error=False))):
    if credentials:
        try:
            return verify.decode(
                credentials.credentials,
                secret,
                algorithms=["HS256"],
                options={"require_exp": True, "require_sub": True},
            )["sub"]
        except JWTError:
            pass
    raise HTTPException(401, "Valid bearer token required")
