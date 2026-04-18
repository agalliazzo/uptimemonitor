from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import List, Optional
from jose import jwt, JWTError
from backend.app.db.session import get_db
from sqlalchemy import or_
from backend.app.models.models import Service, ServiceCheck, User, Configuration, Team, ServiceVisibility, LdapConfig, LdapGroupMapping
from backend.app.schemas import schemas
from backend.app.services.docker_manager import docker_service
from backend.app.core import security
from backend.app.services.ldap_manager import LdapManager
from datetime import timedelta, datetime
import logging

logger = logging.getLogger("uptime-monitor")
router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login/access-token")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/api/v1/login/access-token", auto_error=False)

def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    print(f"DEBUG: Validating token: {token[:10]}...")
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        username: str = payload.get("sub")
        print(f"DEBUG: Token payload username: {username}")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError as e:
        print(f"DEBUG: JWT Decode Error: {str(e)}")
        raise credentials_exception
    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None:
        print(f"DEBUG: User not found in DB: {token_data.username}")
        raise credentials_exception
    print(f"DEBUG: User authenticated: {user.username}")
    return user

@router.post("/login/access-token", response_model=schemas.Token)
def login_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    # Try LDAP first if enabled
    ldap_user = LdapManager.authenticate(db, form_data.username, form_data.password)
    if ldap_user:
        user = LdapManager.sync_user(db, ldap_user)
    else:
        # Fallback to local user
        user = db.query(User).filter(User.username == form_data.username).first()
        if not user or not security.verify_password(form_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.username, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }

@router.post("/worker/check", response_model=schemas.ServiceCheck)
def create_service_check_from_worker(check: schemas.ServiceCheckCreate, db: Session = Depends(get_db)):
    db_check = ServiceCheck(**check.model_dump())
    db.add(db_check)
    db.commit()
    return db_check

@router.post("/check", response_model=schemas.ServiceCheck)
def create_service_check(check: schemas.ServiceCheckCreate, db: Session = Depends(get_db)):
    db_check = ServiceCheck(**check.model_dump())
    db.add(db_check)
    db.commit()
    return db_check

# ruff: noqa: E722
def get_current_user_optional(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme_optional)):
    if not token:
        return None
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        user = db.query(User).filter(User.username == username).first()
        return user
    except:
        return None

@router.get("/services", response_model=List[schemas.Service])
def get_services(db: Session = Depends(get_db), current_user: User = Depends(get_current_user_optional)):
    query = db.query(Service)
    if current_user:
        # Se loggato: PUBLIC OR OWNER OR (TEAM AND SAME TEAM)
        user_team_ids = [team.id for team in current_user.teams]
        
        query = query.filter(
            or_(
                Service.visibility == ServiceVisibility.PUBLIC,
                Service.owner_id == current_user.id,
                (Service.visibility == ServiceVisibility.TEAM) & (Service.team_id.in_(user_team_ids))
            )
        )
    else:
        # Se non loggato: solo PUBLIC
        query = query.filter(Service.visibility == ServiceVisibility.PUBLIC)
    
    services = query.all()
    return services

@router.get("/services/{service_id}/checks", response_model=List[schemas.ServiceCheck])
def get_service_checks(service_id: int, range: str = "1h", db: Session = Depends(get_db), current_user: User = Depends(get_current_user_optional)):
    # Verifica permessi sul servizio
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    if service.visibility != ServiceVisibility.PUBLIC:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required for this service")
        
        # OWNER può sempre vedere
        if service.owner_id == current_user.id:
            pass
        elif service.visibility == ServiceVisibility.TEAM:
            # Verifica se l'utente appartiene al team del servizio
            user_team_ids = [team.id for team in current_user.teams]
            if service.team_id not in user_team_ids:
                raise HTTPException(status_code=403, detail="Not authorized for this team's service")
        else:
            # PRIVATE e non owner
            raise HTTPException(status_code=403, detail="Private service")

    # Logica di filtro temporale semplificata per ora
    query = db.query(ServiceCheck).filter(ServiceCheck.service_id == service_id)
    
    now = datetime.utcnow()
    if range == "15m":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(minutes=15))
    elif range == "30m":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(minutes=30))
    elif range == "1h":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(hours=1))
    elif range == "3h":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(hours=3))
    elif range == "6h":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(hours=6))
    elif range == "12h":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(hours=12))
    elif range == "24h":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(hours=24))
    elif range == "7d":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(days=7))
    elif range == "30d":
        query = query.filter(ServiceCheck.timestamp >= now - timedelta(days=30))

    checks = query.order_by(ServiceCheck.timestamp.asc()).all()
    return checks

@router.get("/services/{service_id}/stats", response_model=schemas.ServiceStats)
def get_service_stats(service_id: int, range: str = "24h", db: Session = Depends(get_db), current_user: User = Depends(get_current_user_optional)):
    # Verifica permessi sul servizio (riutilizziamo la stessa logica di get_service_checks)
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    if service.visibility != ServiceVisibility.PUBLIC:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required")
        if service.owner_id != current_user.id:
            if service.visibility == ServiceVisibility.TEAM:
                user_team_ids = [team.id for team in current_user.teams]
                if service.team_id not in user_team_ids:
                    raise HTTPException(status_code=403, detail="Not authorized")
            else:
                raise HTTPException(status_code=403, detail="Private service")

    now = datetime.utcnow()
    start_time = now - timedelta(hours=24) # Default
    if range == "15m":
        start_time = now - timedelta(minutes=15)
    elif range == "30m":
        start_time = now - timedelta(minutes=30)
    elif range == "1h":
        start_time = now - timedelta(hours=1)
    elif range == "3h":
        start_time = now - timedelta(hours=3)
    elif range == "6h":
        start_time = now - timedelta(hours=6)
    elif range == "12h":
        start_time = now - timedelta(hours=12)
    elif range == "24h":
        start_time = now - timedelta(hours=24)
    elif range == "7d":
        start_time = now - timedelta(days=7)
    elif range == "30d":
        start_time = now - timedelta(days=30)

    checks = db.query(ServiceCheck).filter(
        ServiceCheck.service_id == service_id,
        ServiceCheck.timestamp >= start_time
    ).all()

    total = len(checks)
    if total == 0:
        return schemas.ServiceStats(
            uptime_percentage=0.0,
            avg_latency=0.0,
            total_checks=0,
            online_checks=0,
            offline_checks=0
        )

    online = sum(1 for c in checks if c.status == 1)
    offline = total - online
    uptime_pct = (online / total) * 100
    avg_lat = sum(c.latency for c in checks if c.latency is not None) / total if total > 0 else 0

    return schemas.ServiceStats(
        uptime_percentage=round(uptime_pct, 2),
        avg_latency=round(avg_lat, 2),
        total_checks=total,
        online_checks=online,
        offline_checks=offline
    )

@router.get("/services/{service_id}/last-online", response_model=Optional[schemas.ServiceCheck])
def get_last_online(service_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_optional)):
    # Verifica permessi sul servizio
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    if service.visibility != ServiceVisibility.PUBLIC:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authentication required")
        if service.owner_id != current_user.id:
            if service.visibility == ServiceVisibility.TEAM:
                user_team_ids = [team.id for team in current_user.teams]
                if service.team_id not in user_team_ids:
                    raise HTTPException(status_code=403, detail="Not authorized")
            else:
                raise HTTPException(status_code=403, detail="Private service")

    last_check = db.query(ServiceCheck).filter(
        ServiceCheck.service_id == service_id,
        ServiceCheck.status == 1
    ).order_by(ServiceCheck.timestamp.desc()).first()
    
    return last_check

@router.post("/services", response_model=schemas.Service)
def create_service(service: schemas.ServiceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info(f"Creating new service: {service.name} (protocol: {service.protocol}, host: {service.hostname}) by {current_user.username}")
    try:
        db_service = Service(**service.model_dump())
        db_service.owner_id = current_user.id
        db.add(db_service)
        db.commit()
        db.refresh(db_service)
        
        logger.info(f"Service {db_service.id} created in DB, starting docker worker...")
        # Avvia il worker docker
        docker_service.create_worker(db_service, db)
        
        return db_service
    except Exception as e:
        logger.error(f"Error creating service: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Errore nella creazione del servizio: {str(e)}")

@router.delete("/services/{service_id}")
def delete_service(service_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_service = db.query(Service).filter(Service.id == service_id).first()
    if not db_service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    # Solo il proprietario può eliminare (o un admin se volessimo, ma qui current_user è genericamente chiunque loggato)
    if db_service.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this service")
    
    # Rimuove il worker docker
    docker_service.remove_worker(service_id, db)
    
    db.delete(db_service)
    db.commit()
    return {"message": "Service deleted"}

@router.put("/services/{service_id}")
def update_service(
    service_id: int, 
    service_in: schemas.ServiceUpdate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    db_service = db.query(Service).filter(Service.id == service_id).first()
    if not db_service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    if db_service.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this service")

    try:
        update_data = service_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_service, field, value)
        
        db.commit()
        db.refresh(db_service)
        
        # Riavvia il worker con i nuovi parametri
        docker_service.create_worker(db_service, db)
        
        return db_service
    except Exception as e:
        logger.error(f"Error updating service: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Errore nell'aggiornamento del servizio: {str(e)}")

@router.get("/users", response_model=List[schemas.User])
def get_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    users = db.query(User).all()
    return users

@router.post("/users", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    print(f"DEBUG: Creating user {user.username} by admin {current_user.username}")
    db_user = User(
        username=user.username,
        hashed_password=security.get_password_hash(user.password),
        is_active=1
    )
    if user.team_ids:
        teams = db.query(Team).filter(Team.id.in_(user.team_ids)).all()
        db_user.teams = teams
    
    db.add(db_user)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"DEBUG: Error committing user: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Could not create user: {str(e)}")
    db.refresh(db_user)
    return db_user

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(db_user)
    db.commit()
    return {"message": "User deleted"}

@router.put("/users/{user_id}", response_model=schemas.User)
def update_user(user_id: int, user_in: schemas.UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_in.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = security.get_password_hash(update_data.pop("password"))
    
    if "team_ids" in update_data:
        team_ids = update_data.pop("team_ids")
        if team_ids is not None:
            teams = db.query(Team).filter(Team.id.in_(team_ids)).all()
            db_user.teams = teams
        else:
            db_user.teams = []
            
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

@router.put("/users/me/password")
def change_password(password_in: schemas.UserPasswordUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not security.verify_password(password_in.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Vecchia password errata")
    
    current_user.hashed_password = security.get_password_hash(password_in.new_password)
    db.add(current_user)
    db.commit()
    return {"message": "Password aggiornata con successo"}

@router.get("/configurations", response_model=List[schemas.Configuration])
def get_configurations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    configs = db.query(Configuration).all()
    return configs

@router.post("/configurations", response_model=schemas.Configuration)
def update_configuration(config: schemas.ConfigurationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_config = db.query(Configuration).filter(Configuration.key == config.key).first()
    if db_config:
        db_config.value = config.value
    else:
        db_config = Configuration(**config.model_dump())
        db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config

# Team Endpoints
@router.get("/teams", response_model=List[schemas.Team])
def get_teams(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Team).all()

@router.post("/teams", response_model=schemas.Team)
def create_team(team: schemas.TeamCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_team = Team(**team.model_dump())
    db.add(db_team)
    try:
        db.commit()
        db.refresh(db_team)
        return db_team
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Could not create team: {str(e)}")

@router.delete("/teams/{team_id}")
def delete_team(team_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_team = db.query(Team).filter(Team.id == team_id).first()
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")
    db.delete(db_team)
    db.commit()
    return {"message": "Team deleted"}

@router.put("/teams/{team_id}", response_model=schemas.Team)
def update_team(team_id: int, team_in: schemas.TeamUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_team = db.query(Team).filter(Team.id == team_id).first()
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    update_data = team_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_team, key, value)
    
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team

# LDAP Configuration endpoints
@router.get("/ldap/config", response_model=schemas.LdapConfig)
def get_ldap_config(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    config = db.query(LdapConfig).first()
    if not config:
        config = LdapConfig(enabled=0)
        db.add(config)
        db.commit()
        db.refresh(config)
    return config

@router.put("/ldap/config", response_model=schemas.LdapConfig)
def update_ldap_config(config_in: schemas.LdapConfigUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    config = db.query(LdapConfig).first()
    if not config:
        config = LdapConfig()
        db.add(config)
    
    update_data = config_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)
    
    db.commit()
    db.refresh(config)
    return config

@router.get("/ldap/mappings", response_model=List[schemas.LdapGroupMapping])
def get_ldap_mappings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    mappings = db.query(LdapGroupMapping).all()
    result = []
    for m in mappings:
        mapping_dict = schemas.LdapGroupMapping.model_validate(m).model_dump()
        mapping_dict["team_name"] = m.team.name if m.team else "Unknown"
        result.append(mapping_dict)
    return result

@router.post("/ldap/mappings", response_model=schemas.LdapGroupMapping)
def create_ldap_mapping(mapping_in: schemas.LdapGroupMappingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_mapping = LdapGroupMapping(**mapping_in.model_dump())
    db.add(db_mapping)
    db.commit()
    db.refresh(db_mapping)
    
    result = schemas.LdapGroupMapping.model_validate(db_mapping).model_dump()
    result["team_name"] = db_mapping.team.name if db_mapping.team else "Unknown"
    return result

@router.delete("/ldap/mappings/{mapping_id}")
def delete_ldap_mapping(mapping_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_mapping = db.query(LdapGroupMapping).filter(LdapGroupMapping.id == mapping_id).first()
    if not db_mapping:
        raise HTTPException(status_code=404, detail="Mapping not found")
    db.delete(db_mapping)
    db.commit()
    return {"message": "Mapping deleted"}
