from fastapi import FastAPI,HTTPException,status,Body
from schema import ExpenseCreateSchema,ExpenseResponseSchema
from typing import List
app = FastAPI()

expenses = []

@app.post("/expenses",status_code= status.HTTP_201_CREATED,response_model=ExpenseResponseSchema)
def create_expense(expense_c: ExpenseCreateSchema):
    if expenses:
        id = len(expenses) + 1
    else:
        id = 1
    new_expense = {"id": id, "description": expense_c.description, "amount": expense_c.amount}
    expenses.append(new_expense)
    return new_expense


@app.get("/expenses",status_code=status.HTTP_200_OK,response_model=List[ExpenseResponseSchema])
def get_expenses():
    if expenses:
        return expenses
    message = "not found Content"
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail= message)


@app.get("/expenses/{expense_id}",status_code=status.HTTP_200_OK,response_model=ExpenseResponseSchema)
def get_expense(expense_id: int):
    for expense in expenses:
        if expense["id"] == expense_id:
            return expense
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail= f"not found expense with  id {expense_id}")


@app.put("/expenses/{expense_id}",status_code=status.HTTP_200_OK,response_model=ExpenseResponseSchema)
def update_expense(expense_id: int, expense_c:ExpenseCreateSchema):
    for expense in expenses:
        if expense["id"] == expense_id:
            expense["description"] = expense_c.description
            expense["amount"] = expense_c.amount
            return expense
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"not fount expense with id {expense_id}")

@app.delete("/expenses/{expense_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(expense_id: int):
    for expense in expenses:
        if expense["id"] == expense_id:
            expenses.remove(expense)
            return
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"not fount expense with id {expense_id}")

    


