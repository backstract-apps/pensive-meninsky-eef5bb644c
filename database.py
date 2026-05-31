

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-18f0d689c0f7479cab5b716b70cd2533-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAyMTY2MTIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3ZDJkLWJjMDEtN2YxMC1hNjBkLTBmOThhNTE1ZWNlYSJdfSwicnciOnsibnMiOlsiMDE5ZTdkMmQtYmMwMS03ZjEwLWE2MGQtMGY5OGE1MTVlY2VhIl19fSwicmlkIjoiNmVjZGY4MmYtNmUwZi00M2ZjLTlmMzctMDY0OGQwMDU2ZTk0In0.NQ0Z12E4wH-LZJuMo-yJ6ga06J8SvQpJDK5YAhcisXVpCg2v2fXFi8bQmbVSomEfBziWU54o4n7ITFMswvOvAw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

