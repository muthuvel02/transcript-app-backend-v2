from fastapi import Header, HTTPException
from jose import jwt, JWTError

SECRET_KEY = "MY_SUPER_SECRET_KEY"
ALGORITHM = "HS256"

def verify_jwt(authorization: str = Header(None)):
    if authorization is None:
        raise HTTPException(status_code=401, detail="Missing token")

    token = authorization.split(" ")[1]

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
