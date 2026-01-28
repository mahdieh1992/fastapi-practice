from fastapi import FastAPI, Depends, status, HTTPException
from database import Base, engine, get_db, User, Expense, Wallet, Profile, Category
from sqlalchemy.orm import Session
from typing import List
from passlib.context import CryptContext

# Schema
from schema import (
    ResponseUserSchema, UserCreateSchema, UserUpdateSchema,
    WalletCreateSchema, WalletResponseSchema, WalletUpdateSchema,
    ProfileCreateSchema, ProfileUpdateSchema, ProfileResponseSchema,
    CategoryCreateSchema, CategoryUpdateSchema, CategoryResponseSchema,
    ExpenseCreateSchema, ExpenseResponseSchema
)

# ========== LIFESPAN ==========
async def lifespan(app: FastAPI):  
    print("Application starting up...")
    Base.metadata.create_all(engine)    
    yield 
    print("Application shutting down...")
          
app = FastAPI(lifespan=lifespan)

NOT_FOUND_MESSAGE = "Content not found"

#password hashing context
pwd_context = CryptContext(schemes= ["bcrypt"], deprecated = "auto")        

# ========== USER ENDPOINTS ==========
@app.get("/users", status_code=status.HTTP_200_OK, response_model=List[ResponseUserSchema])
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    if users:
        return users
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)

@app.get("/users/{user_id}", status_code=status.HTTP_200_OK, response_model=ResponseUserSchema)
def get_single_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).one_or_none()
    if user:
        return user
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)

@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=ResponseUserSchema)
def create_user(request: UserCreateSchema, db: Session = Depends(get_db)):
    check_user = db.query(User).filter(User.email == request.email).one_or_none()
    if check_user:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail= "Email already registered")
    hash_pass = pwd_context.hash(request.password)
    new_user = User(
        name=request.name,
        email=request.email,
        hashed_password=hash_pass
    )
    db.add(new_user)
    db.commit()
    return new_user
    
@app.put("/users/{user_id}", status_code=status.HTTP_200_OK, response_model=ResponseUserSchema)
def update_user(user_id: int, request: UserUpdateSchema, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    user.name = request.name
    user.email = request.email
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
    
@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    db.delete(user)
    db.commit()
    return

# ========== PROFILE ENDPOINTS ==========
@app.post("/profiles", status_code=status.HTTP_201_CREATED, response_model=ProfileResponseSchema)
def create_profile(request: ProfileCreateSchema, db: Session = Depends(get_db)):    
    profile = Profile(
        user_id=request.user_id,
        mobile=request.mobile,
        gender=request.gender,
        address=request.address
    )
    db.add(profile)
    db.commit()
    return profile

@app.get("/profiles", status_code=status.HTTP_200_OK, response_model=List[ProfileResponseSchema])
def get_all_profiles(db: Session = Depends(get_db)):
    profiles = db.query(Profile).all()
    if profiles:
        return profiles
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)

@app.get("/profiles/{profile_id}", status_code=status.HTTP_200_OK, response_model=ProfileResponseSchema)
def get_single_profile(profile_id: int, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).one_or_none()
    if profile:
        return profile
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)

@app.put("/profiles/{profile_id}", status_code=status.HTTP_200_OK, response_model=ProfileResponseSchema)
def update_profile(profile_id: int, request: ProfileUpdateSchema, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).one_or_none()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    profile.user_id = request.user_id
    profile.mobile = request.mobile
    profile.gender = request.gender
    profile.address = request.address
    db.commit()
    db.refresh(profile) 
    return profile

@app.delete("/profiles/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(profile_id: int, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).one_or_none()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    db.delete(profile)
    db.commit()
    return

# ========== CATEGORY ENDPOINTS ==========
@app.post("/categories", status_code=status.HTTP_201_CREATED, response_model=CategoryResponseSchema)
def create_category(request: CategoryCreateSchema, db: Session = Depends(get_db)):
    new_category = Category(
        name=request.name,
        parent_id=request.parent_id
    )
    db.add(new_category)
    db.commit()
    return new_category

@app.get("/categories", status_code=status.HTTP_200_OK, response_model=List[CategoryResponseSchema])
def get_all_categories(db: Session = Depends(get_db)):
    categories = db.query(Category).all()
    if categories:
        return categories
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)

@app.get("/categories/{category_id}", status_code=status.HTTP_200_OK, response_model=CategoryResponseSchema)
def get_single_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).one_or_none()
    if category:
        return category
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)

@app.put("/categories/{category_id}", status_code=status.HTTP_200_OK, response_model=CategoryResponseSchema)
def update_category(category_id: int, request: CategoryUpdateSchema, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).one_or_none()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    category.name = request.name
    db.commit()
    db.refresh(category)
    return category

@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).one_or_none()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    db.delete(category)
    db.commit()
    return True

# ========== WALLET ENDPOINTS ==========
@app.post("/wallets", status_code=status.HTTP_201_CREATED, response_model=WalletResponseSchema)
def create_wallet(request: WalletCreateSchema, db: Session = Depends(get_db)):
    new_wallet = Wallet(
        title=request.title,
        user_id=request.user_id,
        total_amount=request.total_amount,
        remaining_amount=request.total_amount
    )
    db.add(new_wallet)
    db.commit()
    return new_wallet

@app.get("/wallets", status_code=status.HTTP_200_OK, response_model=List[WalletResponseSchema])
def get_all_wallets(db: Session = Depends(get_db)):
    wallets = db.query(Wallet).all()
    if wallets:
        return wallets
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
@app.put("/wallets/{wallet_id}", status_code=status.HTTP_200_OK, response_model=WalletResponseSchema)
def update_wallet(wallet_id: int, request: WalletUpdateSchema, db: Session = Depends(get_db)):
    wallet = db.query(Wallet).filter(Wallet.id == wallet_id).one_or_none()
    if not wallet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    wallet.title = request.title
    wallet.total_amount = request.total_amount
    db.commit()
    db.refresh(wallet)
    return wallet

@app.get("/wallets/{wallet_id}", status_code=status.HTTP_200_OK, response_model=WalletResponseSchema)
def get_single_wallet(wallet_id: int, db: Session = Depends(get_db)):
    wallet = db.query(Wallet).filter(Wallet.id == wallet_id).one_or_none()
    if wallet:
        return wallet
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
@app.delete("/wallets/{wallet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_wallet(wallet_id: int, db: Session = Depends(get_db)):
    wallet = db.query(Wallet).filter(Wallet.id == wallet_id).one_or_none()
    if not wallet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    db.delete(wallet)
    db.commit()
    return

# ========== EXPENSE ENDPOINTS ==========
@app.post("/expenses", status_code=status.HTTP_201_CREATED, response_model=ExpenseResponseSchema)
def create_expense(request: ExpenseCreateSchema, db: Session = Depends(get_db)):
    new_expense = Expense(
        user_id=request.user_id,
        category_id=request.category_id,
        wallet_id=request.wallet_id,
        description=request.description,
        amount=request.amount
    )
    
    wallet = db.query(Wallet).filter(Wallet.id == request.wallet_id).one_or_none()
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )
    
    if wallet.remaining_amount < new_expense.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient wallet balance. Available: {wallet.remaining_amount}"
        )
    
    db.add(new_expense)
    wallet.remaining_amount -= new_expense.amount
    db.commit()
    return new_expense

@app.get("/expenses", status_code=status.HTTP_200_OK, response_model=List[ExpenseResponseSchema])
def get_all_expenses(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    if expenses:
        return expenses
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
@app.put("/expenses/{expense_id}", status_code=status.HTTP_200_OK, response_model=ExpenseResponseSchema)
def update_expense(expense_id: int, request: ExpenseCreateSchema, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).one_or_none()
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {expense_id} not found"
        )
    
    expense.user_id = request.user_id
    expense.category_id = request.category_id
    expense.wallet_id = request.wallet_id
    expense.description = request.description
    expense.amount = request.amount
    db.commit()
    db.refresh(expense)
    return expense

@app.get("/expenses/{expense_id}", status_code=status.HTTP_200_OK, response_model=ExpenseResponseSchema)
def get_single_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).one_or_none()
    if expense:
        return expense
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)

@app.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).one_or_none()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_FOUND_MESSAGE)
    
    db.delete(expense)
    db.commit()