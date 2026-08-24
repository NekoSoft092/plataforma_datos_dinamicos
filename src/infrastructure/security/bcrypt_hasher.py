"""bcrypt implementation of the password-hashing port."""

import bcrypt


class BcryptPasswordHasher:
    def hash(self, plain_password: str) -> str:
        return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
