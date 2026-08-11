from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import SessionLocal, engine, Base
import models, schemas, auth

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/signup")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        mobile_number=user.mobile_number,
        hashed_password=auth.hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    return {"message": "User registered successfully"}

@app.post("/login")
def login(user: schemas.UserLogin,response:Response, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user or not auth.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = auth.create_access_token({"sub": db_user.email})
    
    response.set_cookie (
        key="access_token", 
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=60 * 60
    )
    return {"message":"Login Successful"}
@app.post("/logout")
def logout(response:Response):
    response.delete_cookie("access_token")
    return {"message": "Looged out"}
@app.get("/me")
def get_me(request:Request, db:Session=Depends(get_db)):
    token=request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    email=auth.decode_access_token(token)
    if not email:
        raise HTTPException(status_code=401, detail="Invalid or experied token")
    db_user = db.query(models.User).filter(models.User.email==email).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="User not found")
    return {
        "first_name":db_user.first_name,
        "last_name": db_user.last_name,
        "email": db_user.email,
        "mobile_number": db_user.mobile_number
    }