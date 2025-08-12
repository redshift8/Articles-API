from pydantic import BaseModel, Field
from datetime import datetime
from typing import List


class UserCreate(BaseModel):
    username: str = Field(..., min_length = 5, max_length = 20)
    password : str

class UserResponse(BaseModel):
    id : int 
    username : str
    class Config():
        orm_mode = True


class UserLogin(BaseModel):
    username : str
    password : str

class ArticleCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    content: str = Field(..., min_length=5)
    is_private: bool = False

class ArticleResponse(BaseModel):
    id : int
    title: str
    content : str
    is_private : bool
    created_at : datetime
    author : UserResponse
    class Config():
        orm_mode = True

class UserWithArticles(BaseModel):
    id: int
    username : str
    articles: List[ArticleResponse]
    class Config():
        orm_mode = True

    