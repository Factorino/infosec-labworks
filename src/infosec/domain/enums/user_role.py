from enum import Flag, auto


class UserRole(Flag):
    USER = auto()
    ADMIN = auto()
