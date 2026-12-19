"""Pydantic schemas used to validate LLM extraction results."""

from typing import List, Optional

from pydantic import BaseModel, Field


class InsolvencyEntity(BaseModel):
    name: str = Field(description="Full name of the company or individual mentioned")
    entity_type: str = Field(description="Either Company or Individual")
    gazette_notice_no: Optional[str] = Field(
        default=None, description="Gazette Notice Number, when present in the notice header"
    )
    action_or_reason: str = Field(
        description="Insolvency action, such as Liquidation, Bankruptcy, Administration or Receivership"
    )


class InsolvencyExtractionResult(BaseModel):
    entities: List[InsolvencyEntity] = Field(default_factory=list)
