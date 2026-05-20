class AppError(Exception):
    """Base application exception handled by the API layer."""


class EntityNotFoundError(AppError):
    def __init__(self, entity: str, entity_id: int | str) -> None:
        self.entity = entity
        self.entity_id = entity_id
        super().__init__(f"{entity} {entity_id} was not found")


class DuplicateEntityError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message)


class InvalidPeriodError(AppError):
    def __init__(self) -> None:
        super().__init__("from must be less than or equal to to")
