import sys
from importlib.metadata import version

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
from dotenv import load_dotenv

app = FastAPI(title="GlassY Python 3.15.2 Dependency Test")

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
