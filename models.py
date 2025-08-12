from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base 
from sqlalchemy.sql import func
from sqlalchemy import DateTime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key = True, index = True)
    username = Column (String, unique = True, index = True)
    hashed_password = Column(String, nullable=False)
    articles = relationship("Article", back_populates = "author")
    
class Article(Base):
    __tablename__ = "articles"
    id = Column(Integer, primary_key = True, index = True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    is_private = Column(Boolean, default = False)
    created_at= Column(DateTime, default = func.now())
    user_id = Column(Integer, ForeignKey ("users.id"), nullable=False)
    author = relationship("User", back_populates = "articles")

