from pydantic import BaseModel, Field, field_validator


class ScanRequest(BaseModel):
    url: str = Field(..., min_length=1, description="Website URL to scan")

    @field_validator("url")
    @classmethod
    def validate_url_text(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("URL is required.")
        return value.strip()
