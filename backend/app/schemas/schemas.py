from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List
from backend.app.models.models import ServiceProtocol, ServiceVisibility

class TeamBase(BaseModel):
    name: str

class TeamCreate(TeamBase):
    pass

class TeamUpdate(BaseModel):
    name: Optional[str] = None

class Team(TeamBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class UserBase(BaseModel):
    username: str
    teams: List[Team] = []

class UserCreate(UserBase):
    password: str
    team_ids: List[int] = []

class UserUpdate(BaseModel):
    username: Optional[str] = None
    team_ids: Optional[List[int]] = None
    password: Optional[str] = None
    is_active: Optional[int] = None

class UserPasswordUpdate(BaseModel):
    old_password: str
    new_password: str

class User(UserBase):
    id: int
    is_active: int
    model_config = ConfigDict(from_attributes=True)

class ServiceBase(BaseModel):
    name: str
    hostname: str
    ip: Optional[str] = None
    port: int
    protocol: ServiceProtocol = ServiceProtocol.PING
    refresh: int = 60
    timeout: int = 5
    visibility: ServiceVisibility = ServiceVisibility.PUBLIC
    team_id: Optional[int] = None

class ServiceCreate(ServiceBase):
    pass

class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    hostname: Optional[str] = None
    ip: Optional[str] = None
    port: Optional[int] = None
    protocol: Optional[ServiceProtocol] = None
    refresh: Optional[int] = None
    timeout: Optional[int] = None
    visibility: Optional[ServiceVisibility] = None
    team_id: Optional[int] = None

class Service(ServiceBase):
    id: int
    owner_id: Optional[int] = None
    model_config = ConfigDict(from_attributes=True)

class ServiceCheckBase(BaseModel):
    service_id: int
    status: int
    latency: Optional[float] = None

class ServiceCheckCreate(ServiceCheckBase):
    pass

class ServiceCheck(ServiceCheckBase):
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)

class ServiceStats(BaseModel):
    uptime_percentage: float
    avg_latency: Optional[float] = None
    total_checks: int
    online_checks: int
    offline_checks: int

class ConfigurationBase(BaseModel):
    key: str
    value: str

class ConfigurationCreate(ConfigurationBase):
    pass

class Configuration(ConfigurationBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# LDAP Config Schemas
class LdapConfigBase(BaseModel):
    enabled: int = 0
    server_url: Optional[str] = None
    base_dn: Optional[str] = None
    bind_dn: Optional[str] = None
    bind_password: Optional[str] = None
    user_search_base: Optional[str] = None
    user_filter: Optional[str] = "(sAMAccountName={username})"
    group_search_base: Optional[str] = None
    group_filter: Optional[str] = "(member={user_dn})"
    group_name_attribute: Optional[str] = "cn"

class LdapConfigUpdate(LdapConfigBase):
    pass

class LdapConfig(LdapConfigBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# LDAP Group Mapping Schemas
class LdapGroupMappingBase(BaseModel):
    ldap_group: str
    team_id: int

class LdapGroupMappingCreate(LdapGroupMappingBase):
    pass

class LdapGroupMapping(LdapGroupMappingBase):
    id: int
    team_name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
