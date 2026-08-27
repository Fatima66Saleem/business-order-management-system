from pydantic import BaseModel


# Summary returned after an upload — tells the admin
# what happened (how many rows added, updated, or skipped)
class UploadSummary(BaseModel):
    total_rows: int
    added: int
    updated: int
    skipped: int
    errors: list[str]