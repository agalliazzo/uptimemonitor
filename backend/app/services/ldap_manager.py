import logging
from typing import Optional, List, Dict, Any
from ldap3 import Server, Connection, ALL, SUBTREE
from sqlalchemy.orm import Session
from backend.app.models.models import LdapConfig, LdapGroupMapping, User, Team, user_teams

logger = logging.getLogger("uptime-monitor")

class LdapManager:
    @staticmethod
    def authenticate(db: Session, username: str, password: str) -> Optional[Dict[str, Any]]:
        config = db.query(LdapConfig).first()
        if not config or not config.enabled:
            return None

        if not config.server_url:
            logger.warning("LDAP enabled but server_url not configured")
            return None

        try:
            server = Server(config.server_url, get_info=ALL)
            # 1. Bind with technical user to find the user DN
            conn = Connection(
                server,
                user=config.bind_dn,
                password=config.bind_password,
                auto_bind=True
            )

            user_filter = config.user_filter.format(username=username)
            conn.search(
                search_base=config.user_search_base or config.base_dn,
                search_filter=user_filter,
                search_scope=SUBTREE,
                attributes=['dn', 'cn', 'mail']
            )

            if not conn.entries:
                logger.info(f"LDAP user {username} not found")
                conn.unbind()
                return None

            user_entry = conn.entries[0]
            user_dn = user_entry.entry_dn

            # 2. Authenticate user with their own credentials
            user_conn = Connection(server, user=user_dn, password=password)
            if not user_conn.bind():
                logger.info(f"LDAP authentication failed for {username}")
                conn.unbind()
                return None

            # 3. Get user groups
            groups = []
            group_filter = config.group_filter.format(user_dn=user_dn, username=username)
            conn.search(
                search_base=config.group_search_base or config.base_dn,
                search_filter=group_filter,
                search_scope=SUBTREE,
                attributes=[config.group_name_attribute]
            )

            for entry in conn.entries:
                attr_name = config.group_name_attribute
                if hasattr(entry, attr_name):
                    group_name = getattr(entry, attr_name).value
                    if isinstance(group_name, list):
                        groups.extend(group_name)
                    else:
                        groups.append(group_name)

            user_data = {
                "username": username,
                "dn": user_dn,
                "groups": groups,
                "email": getattr(user_entry, 'mail').value if hasattr(user_entry, 'mail') else None
            }

            user_conn.unbind()
            conn.unbind()
            return user_data

        except Exception as e:
            logger.error(f"LDAP Error: {str(e)}")
            return None

    @staticmethod
    def sync_user(db: Session, ldap_user: Dict[str, Any]) -> User:
        username = ldap_user["username"]
        user = db.query(User).filter(User.username == username).first()

        if not user:
            logger.info(f"Creating new LDAP user: {username}")
            user = User(
                username=username,
                is_active=1,
                # LDAP users don't have a local password hash
                hashed_password="LDAP_EXTERNAL_AUTH"
            )
            db.add(user)
            db.flush() # Get user ID
        
        # Sync teams based on LDAP groups
        mappings = db.query(LdapGroupMapping).all()
        ldap_groups = ldap_user["groups"]
        
        target_team_ids = set()
        for mapping in mappings:
            if mapping.ldap_group in ldap_groups:
                target_team_ids.add(mapping.team_id)
        
        # Update user teams
        if target_team_ids:
            # Remove old mappings (optional: maybe keep manually assigned ones? 
            # Requisito dice: "poter associare gruppi LDAP a team in modo 1 a 1"
            # Quindi sincronizziamo i team mappati.
            
            # Clear current teams that are managed by LDAP mappings
            managed_team_ids = [m.team_id for m in mappings]
            
            # Filter out teams that are not managed by LDAP if we want to keep them, 
            # but usually for LDAP sync we manage the whole set.
            # Let's just set the teams to the ones found in LDAP.
            
            new_teams = db.query(Team).filter(Team.id.in_(list(target_team_ids))).all()
            user.teams = new_teams
            
        db.commit()
        db.refresh(user)
        return user
