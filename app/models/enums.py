import enum


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class BookStatus(str, enum.Enum):
    AVAILABLE = "available"
    RENTED = "rented"


class RentalStatus(str, enum.Enum):
    ACTIVE = "active"
    RETURNED = "returned"
    OVERDUE = "overdue"
