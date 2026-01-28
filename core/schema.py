from pydantic import BaseModel, Field, EmailStr, field_validator, StrictInt, StrictFloat
from typing import Optional

# ========== CONSTANTS ==========
PASSWORD_PATTERN = r"^[a-zA-Z\d&%$#@*?]{8,}$"
DESCRIPTION_PATTERN = r"^[a-zA-Z0-9 \.]{10,200}$"

# ========== USER SCHEMAS ==========
class BaseUserSchema(BaseModel):
    name: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserCreateSchema(BaseUserSchema):
    password: str = Field(
        ...,
        pattern=PASSWORD_PATTERN,
        description="Password must be at least 8 characters and include only letters, digits, &, %, $, #, @, *, ?"
    )
    
    confirm_password: str = Field(
        ...,
        pattern=PASSWORD_PATTERN,
        description="Confirm password must match password"
    )
    
    @field_validator("confirm_password")
    def match_password(cls, confirm_password, data):
        password = data.data.get("password")
        if password != confirm_password:
            raise ValueError("Password and confirm password must match")
        return confirm_password

class UserUpdateSchema(BaseUserSchema):
    id: int = StrictInt

class ResponseUserSchema(BaseModel):
    id: int
    name: str
    email: str

# ========== PROFILE SCHEMAS ==========
class ProfileBaseSchema(BaseModel):
    user_id: StrictInt
    mobile: str = Field(max_length=20)
    gender: bool
    address: str = Field(min_length=10, max_length=200)

class ProfileCreateSchema(ProfileBaseSchema):
    pass

class ProfileUpdateSchema(ProfileCreateSchema):
    id: StrictInt

class ProfileResponseSchema(ProfileCreateSchema):
    id: int

# ========== WALLET SCHEMAS ==========
class WalletBaseSchema(BaseModel):
    title: str = Field(min_length=5, max_length=50)
    user_id: StrictInt
    total_amount: StrictInt
    remaining_amount: StrictInt

class WalletCreateSchema(WalletBaseSchema):
    pass

class WalletUpdateSchema(BaseModel):
    id: StrictInt
    title: str = Field(min_length=5, max_length=50)
    user_id: StrictInt
    total_amount: StrictInt

class WalletResponseSchema(WalletBaseSchema):
    id: int

# ========== CATEGORY SCHEMAS ==========
class CategoryBaseSchema(BaseModel):
    name: str = Field(min_length=5, max_length=50)
    parent_id: int

class CategoryCreateSchema(CategoryBaseSchema):
    pass

class CategoryUpdateSchema(CategoryBaseSchema):
    id: StrictInt

class CategoryResponseSchema(BaseModel):
    id: int
    name: str
    parent_id: Optional[int] = None

# ========== EXPENSE SCHEMAS ==========
class ExpenseBaseSchema(BaseModel):
    description: str = Field(
        ...,
        pattern=DESCRIPTION_PATTERN,
        description="Description must be 10-200 characters and contain only letters, numbers, spaces, and dots"
    )
    amount: StrictFloat
    user_id: StrictInt
    category_id: StrictInt
    wallet_id: StrictInt
    
    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value):
        if value <= 0:
            raise ValueError("Amount must be greater than 0")
        return value

class ExpenseCreateSchema(ExpenseBaseSchema):
    pass

class ExpenseResponseSchema(ExpenseBaseSchema):
    id: int