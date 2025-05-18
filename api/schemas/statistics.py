from pydantic import BaseModel


class Statistics(BaseModel):
    total_moderators: int
    total_admins: int

    users_from_email: int
    users_from_social: int

    total_legal_entities: int
    total_individual_entrepreneurs: int
    total_tags: int
    total_categories: int
    total_spheres: int

    class Config:
        from_attributes = True
