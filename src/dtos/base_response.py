from pydantic import BaseModel
from typing import Optional, Union

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Union[list,dict]]=None