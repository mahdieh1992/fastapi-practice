from fastapi import FastAPI,HTTPException,status,Body

app = FastAPI()

expenses = []

@app.post("/expenses/",status_code=status.HTTP_201_CREATED)
def create_cost(description : str = Body(), amount: float = Body()):
    global expenses
    if expenses:
        id = expenses[-1] + 1
    else:
        id = 1
    new_expense = {"id" : id , "description" : description, "amount" : amount}
    expenses.append(new_expense)
    return new_expense