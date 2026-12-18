from typing import Annotated
from pydantic import BaseModel, ConfigDict, StringConstraints
from app.schemas.poster_v2 import NonEmptyString

VisualSubject = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=5, max_length=240)
]

class PhotographyConceptBase(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class SinglePhotographyConcept(PhotographyConceptBase):
    hero_subject: VisualSubject

class CarouselPhotographyConcept(SinglePhotographyConcept):
    featured_subject: VisualSubject

class PhotographyPromptOutput(PhotographyConceptBase):
    hero_prompt: NonEmptyString
    featured_prompt: NonEmptyString | None = None
