from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean, Text, DateTime, func
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# ========== DATABASE SETTINGS ==========
SQLALCHEMY_DATABASE_URL = "sqlite:///./sqlite.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ========== USER TABLE ==========
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    profiles = relationship("Profile", backref="user", uselist=False)
    wallets = relationship("Wallet", backref="user")
    expenses = relationship("Expense", back_populates="user")
    
    def __repr__(self):
        return f"User(name='{self.name}', email='{self.email}')"

# ========== PROFILE TABLE ==========
class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    mobile = Column(String(20))
    gender = Column(Boolean, default=False)
    address = Column(Text, nullable=True)
    is_admin = Column(Boolean, default=False, nullable=False)
    
    def __repr__(self):
        return f"Profile(user_id={self.user_id}, mobile='{self.mobile}')"

# ========== WALLET TABLE ==========
class Wallet(Base):
    __tablename__ = "wallets"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(50), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    total_amount = Column(Integer, nullable=False)
    remaining_amount = Column(Integer, nullable=False)
    
    # Relationships
    expenses = relationship("Expense", back_populates="wallet")
    
    def __repr__(self):
        return f"Wallet(title='{self.title}', total={self.total_amount}, remaining={self.remaining_amount})"

# ========== CATEGORY TABLE ==========
class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    parent_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    
    # Relationships
    children = relationship("Category", backref="parent", remote_side=[id])
    expenses = relationship("Expense", back_populates="category")
    
    def __repr__(self):
        return f"Category(name='{self.name}', parent_id={self.parent_id})"

# ========== EXPENSE TABLE ==========
class Expense(Base):
    __tablename__ = "expenses"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    wallet_id = Column(Integer, ForeignKey("wallets.id"), nullable=False)
    description = Column(String(100))
    amount = Column(Integer, nullable=False)
    create_date = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="expenses")
    category = relationship("Category", back_populates="expenses")
    wallet = relationship("Wallet", back_populates="expenses")
    
    def __repr__(self):
        return f"Expense(description='{self.description}', amount={self.amount})"

# ========== DATABASE CONNECTION ==========
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()