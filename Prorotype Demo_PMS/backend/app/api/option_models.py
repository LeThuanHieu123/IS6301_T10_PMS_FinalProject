"""One option of a selector at the top of a list (decision 0024 B1): code + name shown in the box."""
from pydantic import BaseModel


class Option(BaseModel):
    code: str
    name: str                                   # cycle: "Appraisal Year 2026"; campus: org name
