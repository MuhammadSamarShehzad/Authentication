from fastapi import FastAPI
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException, status
from typing import Annotated

app = FastAPI()

# -------------- Authentication related code --------------
from passlib.context import CryptContext

# This is our fake "database" for a single user
fake_users_db = {
    "johndoe": {
        "username": "johndoe",
        "hashed_password": "$2b$12$tED5um80t2quA1x1J9a/8OOo5G0CMr9XJi9gm37SGg33g62NlN4QW"
    }
}

# The password hashing tool
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_user(username: str):
    if username in fake_users_db:
        return fake_users_db[username]
    return None

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# -------------------------------------------------------

# -------------------JWT related code -------------------
from jose import jwt, JWTError

# This is a secret key that ONLY your server knows.
# In a real app, you would get this from a secure environment variable.
SECRET_KEY = "your-very-secure-and-long-secret-key-goes-here"
ALGORITHM = "HS256"

def create_access_token(data: dict):
    to_encode = data.copy()
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# -------------------------------------------------------


@app.get("/")
async def read_root():
    return {"Hello": "World"}

@app.post("/token")
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = get_user(form_data.username)
    print(user)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"subject": user["username"]}
    )   
    return {"access_token": access_token, "token_type": "bearer"}