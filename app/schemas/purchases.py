from pydantic import BaseModel, ConfigDict


class SupplierCreate(BaseModel):
    name: str
    tax_id: str | None = None
    contact: str | None = None


class SupplierRead(SupplierCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ExpenseCategoryCreate(BaseModel):
    name: str


class ExpenseCategoryRead(ExpenseCategoryCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)
