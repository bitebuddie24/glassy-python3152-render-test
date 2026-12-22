import sys
from importlib.metadata import version
from io import StringIO

import fastapi
import uvicorn
import pymongo
import jwt
import pwdlib
import argon2
import email_validator
import dotenv
import pydantic_settings

from fastapi import FastAPI
from pydantic_settings import BaseSettings
from pymongo import MongoClient
from pwdlib import PasswordHash
from argon2 import PasswordHasher
from email_validator import validate_email
from dotenv import dotenv_values


app = FastAPI(title="GlassY Python 3.15.2 Functional Test")

JWT_TEST_SECRET = "isolated-test-secret-not-for-production"

PACKAGES = [
    "fastapi",
    "uvicorn",
    "pymongo",
    "pydantic-settings",
    "PyJWT",
    "pwdlib",
    "argon2-cffi",
    "email-validator",
    "python-dotenv",
]


class TestSettings(BaseSettings):
    app_name: str = "GlassY Compatibility Test"
    environment: str = "test"


@app.get("/")
def root():
    return {
        "message": "Docker deployment successful",
        "python_version": sys.version,
        "python_version_short": sys.version.split()[0],
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/compatibility")
def compatibility():
    return {
        "status": "all imports successful",
        "python_version": sys.version.split()[0],
        "packages": {
            package: version(package)
            for package in PACKAGES
        },
    }


@app.get("/functional-checks")
def functional_checks():
    results = {}

    # 1. JWT creation and verification
    try:
        token = jwt.encode(
            {
                "sub": "glassy-test-user",
                "iss": "glassy-test",
                "aud": "glassy-test",
            },
            JWT_TEST_SECRET,
            algorithm="HS256",
        )

        decoded = jwt.decode(
            token,
            JWT_TEST_SECRET,
            algorithms=["HS256"],
            audience="glassy-test",
            issuer="glassy-test",
        )

        results["jwt"] = (
            "passed"
            if decoded["sub"] == "glassy-test-user"
            else "failed"
        )
    except Exception as exc:
        results["jwt"] = f"failed: {type(exc).__name__}"

    # 2. pwdlib password hashing and verification
    try:
        password_hash = PasswordHash.recommended()
        hashed = password_hash.hash("GlassY-Test-Password-123!")
        verified = password_hash.verify(
            "GlassY-Test-Password-123!",
            hashed,
        )
        results["pwdlib_password_hash"] = (
            "passed" if verified else "failed"
        )
    except Exception as exc:
        results["pwdlib_password_hash"] = (
            f"failed: {type(exc).__name__}"
        )

    # 3. Direct Argon2 password hashing and verification
    try:
        hasher = PasswordHasher()
        hashed = hasher.hash("GlassY-Test-Password-123!")
        verified = hasher.verify(
            hashed,
            "GlassY-Test-Password-123!",
        )
        results["argon2"] = "passed" if verified else "failed"
    except Exception as exc:
        results["argon2"] = f"failed: {type(exc).__name__}"

    # 4. Email validation without external DNS checks
    try:
        email = validate_email(
            "test@example.com",
            check_deliverability=False,
        )
        results["email_validation"] = (
            "passed" if email.normalized else "failed"
        )
    except Exception as exc:
        results["email_validation"] = (
            f"failed: {type(exc).__name__}"
        )

    # 5. Pydantic Settings construction
    try:
        settings = TestSettings()
        results["pydantic_settings"] = (
            "passed"
            if settings.environment == "test"
            else "failed"
        )
    except Exception as exc:
        results["pydantic_settings"] = (
            f"failed: {type(exc).__name__}"
        )

    # 6. dotenv parsing without reading real environment files
    try:
        parsed = dotenv_values(
            stream=StringIO("GLASSY_TEST_MODE=enabled\n")
        )
        results["python_dotenv"] = (
            "passed"
            if parsed.get("GLASSY_TEST_MODE") == "enabled"
            else "failed"
        )
    except Exception as exc:
        results["python_dotenv"] = (
            f"failed: {type(exc).__name__}"
        )

    # 7. PyMongo client construction without connecting to any database
    try:
        client = MongoClient(
            "mongodb://127.0.0.1:27017",
            connect=False,
            serverSelectionTimeoutMS=1000,
        )
        results["pymongo_client"] = (
            "passed" if client is not None else "failed"
        )
        client.close()
    except Exception as exc:
        results["pymongo_client"] = (
            f"failed: {type(exc).__name__}"
        )

    passed = sum(value == "passed" for value in results.values())

    return {
        "status": (
            "all functional checks passed"
            if passed == len(results)
            else "some functional checks failed"
        ),
        "python_version": sys.version.split()[0],
        "passed": passed,
        "total": len(results),
        "checks": results,
    }
