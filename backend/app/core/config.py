from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Retail Data Warehouse API"
    DATABASE_URL: str = "mysql+mysqlconnector://root:Dmm%402005@localhost/retail_dw"
    SECRET_KEY: str = "your-secret-key-for-jwt"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    UPLOAD_DIR: str = "app/data/uploads"

    class Config:
        env_file = ".env"

settings = Settings()
