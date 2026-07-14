from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_hostname: str
    database_port: str
    database_password: str
    database_name: str
    database_username: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    # এই লাইনটি নিশ্চিত করো যাতে এটি প্রজেক্টের রুট থেকে .env রিড করে
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()