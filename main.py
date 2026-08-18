from fastapi import FastAPI,Depends,HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import engine, Base ,SessionLocal
import models
from typing import Literal
from passlib.context import CryptContext

Base.metadata.create_all(bind=engine)

app = FastAPI()

pwd_context =CryptContext(
    schemes = ["bcrypt"],
    deprecated = "auto"
)

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(password: str,password_hash: str):
    return pwd_context.verify(password,password_hash)

class JobCreate(BaseModel):
    title: str 
    company: str
    description: str | None = None

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    
class ApplicationCreate(BaseModel):
    user_id: int
    job_id: int
    status: str = "Applied"
    
class JobResponse(BaseModel):
    id: int
    title: str    
    company: str
    description: str | None = None
    
class ApplicationResponse(BaseModel):
    id: int 
    status: str
    job: JobResponse
    
class StatusUpdate(BaseModel):
    status: Literal[
        "Applied",
        "Shortlisted",
        "Rejected",
        "Selected",
        "Interview"
    ]
    
def get_db():
    db = SessionLocal()
    try: 
        yield db
    finally:
        db.close()
        

@app.get("/")
def home():
    return {"message" : "Job Application Api is running"}

@app.get("/jobs")
def get_jobs(db: Session = Depends(get_db)):
    return db.query(models.Job).all()

@app.get("/jobs/{job_id}")
def get_job(job_id: int,db: Session = Depends(get_db)):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job Not Found"
        )
    return job

@app.post("/jobs")
def create_job(job: JobCreate,db: Session = Depends(get_db)):
    new_job = models.Job(
        title = job.title,
        company = job.company,
        description = job.description
    )
    
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    
    return new_job

@app.post("/jobs/{job_id}")
def update_jobs(
    job_id: int,
    job_data: JobCreate,
    db: Session = Depends(get_db)
):
    job =db.query(models.Job).filter(models.Job.id == job_id).first()
    
    if not job:
            raise HTTPException(
                status_code=404,
                detail="Job Not Found"
            )
    
    job.title = job_data.title
    job.company = job_data.company
    job.description = job_data.description
    db.commit()
    db.refresh(job)
    return job


@app.delete("/jobs/{job_id}")
def delete_job(job_id: int,db: Session = Depends(get_db)):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job Not Found"
        )
    db.delete(job)
    db.commit()
    
    return {"message": "Job Deleted Successfully"}

@app.post("/users")
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = (
        db.query(models.User)
        .filter(models.User.email == user.email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    hashed_password = hash_password(user.password)

    new_user = models.User(
        name=user.name,
        email=user.email,
        password_hash=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email
    }

@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()

@app.post("/applications")
def create_application(
    application: ApplicationCreate,
    db: Session = Depends(get_db)
):
    new_application = models.Application(
        user_id = application.user_id,
        job_id = application.job_id,
        status = application.status
    )
    
    db.add(new_application)
    db.commit()
    db.refresh(new_application)
    
    return new_application

@app.get(
    "/users/{user_id}/applications"
    ,response_model=list[ApplicationResponse])
def get_user_applications(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User Not Found"
        )
        
    applications = (
        db.query(models.Application).filter(models.Application.user_id == user_id).all()
    )
    
    return applications

@app.patch("/applications/{application_id}/status")
def update_application_status(
    application_id: int,
    status_data: StatusUpdate,
    db: Session = Depends(get_db)
):
    application = (
        db.query(models.Application)
        .filter(models.Application.id == application_id)
        .first()
    )
    
    if not application:
        return {"message": "Application Not Found"}
    application.status = status_data.status
    db.commit()
    db.refresh(application)
    
    return application