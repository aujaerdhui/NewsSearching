from pydantic import BaseModel, HttpUrl
from typing import List, Optional


class SearchRequest(BaseModel):
    feeds: List[HttpUrl]
    keywords: List[str]
    limit: Optional[int] = 50
    deep_check: Optional[bool] = True
