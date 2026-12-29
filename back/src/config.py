from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional, Annotated
from datetime import date



class Settings(BaseSettings):
	"""Application settings."""


