"""Schémas Rappel (M13)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RappelBase(BaseModel):
    patient_id: int
    type_rappel: str = Field(..., max_length=50)
    date_prevue: datetime | None = None
    envoye: bool = False
    canal: str | None = Field(None, max_length=20)


class RappelCreate(RappelBase):
    pass


class RappelUpdate(BaseModel):
    type_rappel: str | None = None
    date_prevue: datetime | None = None
    envoye: bool | None = None
    canal: str | None = None


class RappelResponse(RappelBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
