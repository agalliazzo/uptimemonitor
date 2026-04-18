from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Enum as SQLAlchemyEnum, Table
from sqlalchemy.orm import relationship
from backend.app.models.base import Base
import enum

# Association table for User <-> Team (Many-to-Many)
user_teams = Table(
    "user_teams",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("team_id", Integer, ForeignKey("teams.id"), primary_key=True),
)

class ServiceProtocol(str, enum.Enum):
    HTTP = "HTTP"
    HTTPS = "HTTPS"
    FTP = "FTP"
    SSH = "SSH"
    PING = "PING"
    LDAP = "LDAP"
    MYSQL = "MYSQL"
    POSTGRESQL = "POSTGRESQL"

class ServiceVisibility(str, enum.Enum):
    PUBLIC = "PUBLIC"
    PRIVATE = "PRIVATE"
    TEAM = "TEAM"

class Team(Base):
    __tablename__ = "teams"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    
    users = relationship("User", secondary=user_teams, back_populates="teams")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Integer, default=1)
    
    teams = relationship("Team", secondary=user_teams, back_populates="users")
    services = relationship("Service", back_populates="owner")

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    hostname = Column(String, nullable=False)
    ip = Column(String, nullable=True)
    port = Column(Integer, nullable=False)
    protocol = Column(SQLAlchemyEnum(ServiceProtocol), default=ServiceProtocol.PING)
    refresh = Column(Integer, default=60) # seconds
    timeout = Column(Integer, default=5) # seconds
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    visibility = Column(SQLAlchemyEnum(ServiceVisibility), default=ServiceVisibility.PUBLIC)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    
    owner = relationship("User", back_populates="services")
    team = relationship("Team")
    checks = relationship("ServiceCheck", back_populates="service", cascade="all, delete-orphan")

class ServiceCheck(Base):
    __tablename__ = "service_checks"
    service_id = Column(Integer, ForeignKey("services.id"), primary_key=True)
    status = Column(Integer) # 1 for online, 0 for offline
    latency = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, primary_key=True)
    
    service = relationship("Service", back_populates="checks")

class Configuration(Base):
    __tablename__ = "configurations"
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True, nullable=False)
    value = Column(String, nullable=False)

class LdapConfig(Base):
    __tablename__ = "ldap_configs"
    id = Column(Integer, primary_key=True, index=True)
    enabled = Column(Integer, default=0) # 0=Disabled, 1=Enabled
    server_url = Column(String)
    base_dn = Column(String)
    bind_dn = Column(String)
    bind_password = Column(String)
    user_search_base = Column(String)
    user_filter = Column(String, default="(sAMAccountName={username})")
    group_search_base = Column(String)
    group_filter = Column(String, default="(member={user_dn})")
    group_name_attribute = Column(String, default="cn")

class LdapGroupMapping(Base):
    __tablename__ = "ldap_group_mappings"
    id = Column(Integer, primary_key=True, index=True)
    ldap_group = Column(String, nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    
    team = relationship("Team")
