import os


class Config:
    SECRET_KEY = os.getenv("CLIENT_SECRET_KEY", "development-client-change-me")
    API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:5001")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "0") == "1"
    LOG_DIR = os.getenv("CLIENT_LOG_DIR", "logs")


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-client-secret"
    API_BASE_URL = "http://api.test"
    WTF_CSRF_ENABLED = False
    LOG_DIR = os.getenv("TEST_CLIENT_LOG_DIR", "/tmp/leave-client-test-logs")
