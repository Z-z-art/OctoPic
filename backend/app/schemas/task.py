from pydantic import BaseModel


class TaskResponse(BaseModel):
    task_id: str
    status: str
    file_name: str
    image_count: int
    error_msg: str | None
    created_at: str

    class Config:
        from_attributes = True


class ImageItem(BaseModel):
    id: int
    order_index: int
    file_name: str
    file_type: str
    file_size: int
    width: int | None
    height: int | None
    url: str

    class Config:
        from_attributes = True


class TaskDetailResponse(BaseModel):
    task_id: str
    status: str
    file_name: str
    file_type: str
    file_size: int
    image_count: int
    error_msg: str | None
    created_at: str
    images: list[ImageItem] = []

    class Config:
        from_attributes = True
