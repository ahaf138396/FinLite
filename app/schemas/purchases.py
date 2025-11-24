from pydantic import BaseModel


class SupplierCreate(BaseModel):
    name: str
    tax_id: str | None = None
    contact: str | None = None


class SupplierRead(SupplierCreate):
    id: int

    class Config:
        orm_mode = True


class ExpenseCategoryCreate(BaseModel):
    name: str


class ExpenseCategoryRead(ExpenseCategoryCreate):
    id: int

    class Config:
        orm_mode = True
