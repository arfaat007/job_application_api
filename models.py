from sqlalchemy import Column, Integer, String , Text , ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100),nullable=False)
    company = Column(String(100),nullable=False)
    description = Column(Text,nullable=True) 
    
    applications = relationship("Application", back_populates="job")
    
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer , primary_key=True,index = True)
    name = Column(String(100),nullable=False)
    email = Column(String(100),nullable= False,unique=True)
    password_hash = Column(String(255),nullable=False)
    
    applications = relationship("Application", back_populates="user")
    
class Application(Base):
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key = True,index = True)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    job_id = Column(Integer,ForeignKey("jobs.id"),nullable=False)
    status = Column(String(50),nullable=False,default="Applied")
    
    user = relationship("User",back_populates = "applications")
    job = relationship("Job",back_populates = "applications")
