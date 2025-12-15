from pydantic import BaseModel,field_validator,StrictFloat,Field

class ExpenseBaseSchema(BaseModel):
    description: str = Field(...,pattern=r'^[a-zA-Z0-9 \.]{10,200}',description="Description must be 10-200 chars and contain only letter,.,space,number")
    amount : StrictFloat
    
    @field_validator("amount")
    @classmethod
    def validate_amount(cls,value):
        if value <= 0:
            raise ValueError("amount must be greater than 0")
        return value
    
class ExpenseCreateSchema(ExpenseBaseSchema):
    pass


class ExpenseResponseSchema(ExpenseBaseSchema):
    id : int
    