from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class RoleType(Enum):
    FUNCTIONAL = "FUNCTIONAL"
    DATA_ACCESS = "DATA_ACCESS"
    TECHNICAL = "TECHNICAL"
    SYSTEM_ADMIN = "SYSTEM_ADMIN"


class PrivilegeScope(Enum):
    GLOBAL = "GLOBAL"
    DATABASE = "DATABASE"
    SCHEMA = "SCHEMA"
    TABLE = "TABLE"
    COLUMN = "COLUMN"


class PrivilegeAction(Enum):
    SELECT = "SELECT"
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    REFERENCES = "REFERENCES"
    USAGE = "USAGE"
    CREATE = "CREATE"
    OWNERSHIP = "OWNERSHIP"


class AccessRequestStatus(Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    REVOKED = "REVOKED"


@dataclass
class RolePrivilege:
    privilege_id: str
    role_name: str
    action: PrivilegeAction
    scope: PrivilegeScope
    object_name: str

    @property
    def is_select(self) -> bool:
        return self.action == PrivilegeAction.SELECT

    @property
    def is_create(self) -> bool:
        return self.action == PrivilegeAction.CREATE

    @property
    def is_ownership(self) -> bool:
        return self.action == PrivilegeAction.OWNERSHIP

    @property
    def is_global_scope(self) -> bool:
        return self.scope == PrivilegeScope.GLOBAL

    @property
    def is_column_level(self) -> bool:
        return self.scope == PrivilegeScope.COLUMN

    @property
    def is_sensitive_action(self) -> bool:
        return self.action in (PrivilegeAction.OWNERSHIP, PrivilegeAction.DELETE)


@dataclass
class AccessRequest:
    request_id: str
    requester: str
    role_requested: str
    business_justification: str
    status: AccessRequestStatus = field(default=AccessRequestStatus.PENDING)
    rejection_reason: Optional[str] = None

    def approve(self) -> None:
        self.status = AccessRequestStatus.APPROVED

    def reject(self, reason: str) -> None:
        self.rejection_reason = reason
        self.status = AccessRequestStatus.REJECTED

    def revoke(self) -> None:
        self.status = AccessRequestStatus.REVOKED

    @property
    def is_approved(self) -> bool:
        return self.status == AccessRequestStatus.APPROVED

    @property
    def is_rejected(self) -> bool:
        return self.status == AccessRequestStatus.REJECTED

    @property
    def is_active(self) -> bool:
        return self.status == AccessRequestStatus.APPROVED

    @property
    def is_pending(self) -> bool:
        return self.status == AccessRequestStatus.PENDING


@dataclass
class SnowflakeAccessGovernance:
    governance_id: str
    _privileges: Dict[str, RolePrivilege] = field(default_factory=dict)
    _requests: Dict[str, AccessRequest] = field(default_factory=dict)

    def register_privilege(self, privilege: RolePrivilege) -> None:
        if privilege.privilege_id in self._privileges:
            raise ValueError(f"Privilege {privilege.privilege_id} already registered")
        self._privileges[privilege.privilege_id] = privilege

    def get_privilege(self, privilege_id: str) -> Optional[RolePrivilege]:
        return self._privileges.get(privilege_id)

    def add_request(self, request: AccessRequest) -> None:
        if request.request_id in self._requests:
            raise ValueError(f"Request {request.request_id} already exists")
        self._requests[request.request_id] = request

    def get_request(self, request_id: str) -> Optional[AccessRequest]:
        return self._requests.get(request_id)

    @property
    def privileges(self) -> List[RolePrivilege]:
        return list(self._privileges.values())

    @property
    def sensitive_privileges(self) -> List[RolePrivilege]:
        return [p for p in self._privileges.values() if p.is_sensitive_action]

    def get_privileges_for_role(self, role_name: str) -> List[RolePrivilege]:
        return [p for p in self._privileges.values() if p.role_name == role_name]

    @property
    def pending_requests(self) -> List[AccessRequest]:
        return [r for r in self._requests.values() if r.is_pending]

    @property
    def approved_requests(self) -> List[AccessRequest]:
        return [r for r in self._requests.values() if r.is_approved]

    @property
    def rejected_requests(self) -> List[AccessRequest]:
        return [r for r in self._requests.values() if r.is_rejected]

    @property
    def summary(self) -> dict:
        return {
            "governance_id": self.governance_id,
            "total_privileges": len(self._privileges),
            "sensitive_privileges": len(self.sensitive_privileges),
            "total_requests": len(self._requests),
            "pending_requests": len(self.pending_requests),
            "approved_requests": len(self.approved_requests),
            "rejected_requests": len(self.rejected_requests),
        }
