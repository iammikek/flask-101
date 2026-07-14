"""Domain exceptions with {detail, code} JSON shape."""

from __future__ import annotations


class DomainError(Exception):
    status: int = 400
    code: str | None = None

    def __init__(self, detail: str, *, status: int | None = None, code: str | None = None):
        super().__init__(detail)
        self.detail = detail
        if status is not None:
            self.status = status
        if code is not None:
            self.code = code


class ValidationError(DomainError):
    status = 422


class UnauthorizedError(DomainError):
    status = 401
    code = None

    def __init__(self, detail: str = "Unauthorized"):
        super().__init__(detail, status=401)


class ItemNotFoundError(DomainError):
    status = 404
    code = "ITEM_NOT_FOUND"

    def __init__(self, item_id: int):
        super().__init__("Item not found", status=404, code=self.code)


class CategoryNotFoundError(DomainError):
    status = 404
    code = "CATEGORY_NOT_FOUND"

    def __init__(self, category_id: int):
        super().__init__("Category not found", status=404, code=self.code)


class CategoryNameExistsError(DomainError):
    status = 409
    code = "CATEGORY_NAME_EXISTS"

    def __init__(self, name: str):
        super().__init__(f"Category name '{name}' already exists", status=409, code=self.code)


class CategoryInUseError(DomainError):
    status = 409
    code = "CATEGORY_IN_USE"

    def __init__(self):
        super().__init__("Category has items and cannot be deleted", status=409, code=self.code)


class UserEmailExistsError(DomainError):
    status = 409
    code = "USER_EMAIL_EXISTS"

    def __init__(self, email: str):
        super().__init__(f"User email '{email}' already exists", status=409, code=self.code)
