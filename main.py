from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import get_db
from models import User, Article
from schemas import UserCreate, UserResponse, UserLogin, ArticleCreate, ArticleResponse, UserWithArticles
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError, jwt
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from database import Base, engine
from fastapi.exception_handlers import RequestValidationError

app = FastAPI()

Base.metadata.create_all(bind=engine)

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "errors": "Validation error",
            "detail": exc.errors(),
        }
    )


app.add_exception_handler(RequestValidationError, validation_exception_handler)

@app.post("/register", response_model = UserResponse)
def register(user: UserCreate, db : Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code = 400, detail = "Username is already exist")

    hashed= hash_password(user.password)
    db_user = User(username = user.username, hashed_password = hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user



@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"sub": user.username})  
    return {"access_token": token, "token_type": "bearer"}  



oauth2_scheme = OAuth2PasswordBearer(tokenUrl = "login")



def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token error")

    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user




@app.get("/me", response_model = UserResponse)
def read_profile(current_user : User = Depends(get_current_user)):
    return {"user" : current_user}




@app.post("/articles", response_model=ArticleResponse)
def create_article(
    article: ArticleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) 
):
    db_article = Article(**article.model_dump(), user_id=current_user.id)  
    db.add(db_article)
    db.commit()
    db.refresh(db_article)
    return db_article




@app.get("/articles", response_model = list[ArticleResponse])
def get_article(db : Session = Depends(get_db)):
    article = db.query(Article).all()
    return article




@app.get("/articles/{article_id}", response_model = ArticleResponse)
def get_article_id(article_id : int, db : Session = Depends(get_db)):
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article



@app.put("/articles/{article_id}", response_model=ArticleResponse)
def update_article(
    article_id: int,
    updated_article: ArticleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    if article.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your article")
    
    for key, value in updated_article.model_dump().items():
        setattr(article, key, value)

    db.commit()
    db.refresh(article)
    return article




@app.delete("/articles/{article_id}")
def delete_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    if article.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your article")

    db.delete(article)
    db.commit()
    return {"message": "Article deleted"}



@app.get("/users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users



@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user



@app.get("/users/{user_id}/articles", response_model=UserWithArticles)
def get_user_with_articles(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.delete("/users/me")
def delete_own_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db.query(Article).filter(Article.user_id == current_user.id).delete()
    db.delete(current_user)
    db.commit()

    return {"message": "Your profile and all related articles have been deleted"}




