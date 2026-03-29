import pytest
from snowflake.access_governance import (
    RoleType, PrivilegeScope, PrivilegeAction, AccessRequestStatus,
    RolePrivilege, AccessRequest, SnowflakeAccessGovernance
)


class TestRolePrivilege:
    def test_creation(self, select_privilege):
        assert select_privilege.privilege_id == "PRIV001"
        assert select_privilege.action == PrivilegeAction.SELECT

    def test_is_select(self, select_privilege):
        assert select_privilege.is_select is True

    def test_is_not_select(self, ownership_privilege):
        assert ownership_privilege.is_select is False

    def test_is_create(self):
        p = RolePrivilege("P1", "role", PrivilegeAction.CREATE, PrivilegeScope.SCHEMA, "obj")
        assert p.is_create is True

    def test_is_ownership(self, ownership_privilege):
        assert ownership_privilege.is_ownership is True

    def test_is_not_ownership(self, select_privilege):
        assert select_privilege.is_ownership is False

    def test_is_global_scope(self, ownership_privilege):
        assert ownership_privilege.is_global_scope is True

    def test_is_not_global_scope(self, select_privilege):
        assert select_privilege.is_global_scope is False

    def test_is_column_level(self, column_level_privilege):
        assert column_level_privilege.is_column_level is True

    def test_is_not_column_level(self, select_privilege):
        assert select_privilege.is_column_level is False

    def test_is_sensitive_action_ownership(self, ownership_privilege):
        assert ownership_privilege.is_sensitive_action is True

    def test_is_sensitive_action_delete(self, delete_privilege):
        assert delete_privilege.is_sensitive_action is True

    def test_is_not_sensitive_action(self, select_privilege):
        assert select_privilege.is_sensitive_action is False


class TestAccessRequest:
    def test_creation(self, pending_request):
        assert pending_request.request_id == "REQ001"
        assert pending_request.status == AccessRequestStatus.PENDING

    def test_is_pending(self, pending_request):
        assert pending_request.is_pending is True

    def test_approve(self, pending_request):
        pending_request.approve()
        assert pending_request.is_approved is True

    def test_is_active_after_approve(self, pending_request):
        pending_request.approve()
        assert pending_request.is_active is True

    def test_reject(self, pending_request):
        pending_request.reject("Insufficient justification")
        assert pending_request.is_rejected is True
        assert pending_request.rejection_reason == "Insufficient justification"

    def test_is_not_active_after_reject(self, pending_request):
        pending_request.reject("No reason")
        assert pending_request.is_active is False

    def test_revoke(self, approved_request):
        approved_request.revoke()
        assert approved_request.status == AccessRequestStatus.REVOKED
        assert approved_request.is_active is False

    def test_is_not_pending_after_approve(self, pending_request):
        pending_request.approve()
        assert pending_request.is_pending is False

    def test_is_approved(self, approved_request):
        assert approved_request.is_approved is True


class TestSnowflakeAccessGovernance:
    def test_creation(self, sample_governance):
        assert sample_governance.governance_id == "GOV001"

    def test_register_privilege(self, sample_governance, select_privilege):
        sample_governance.register_privilege(select_privilege)
        assert sample_governance.get_privilege("PRIV001") == select_privilege

    def test_register_duplicate_privilege_raises(self, sample_governance, select_privilege):
        sample_governance.register_privilege(select_privilege)
        with pytest.raises(ValueError):
            sample_governance.register_privilege(select_privilege)

    def test_get_privilege_not_found(self, sample_governance):
        assert sample_governance.get_privilege("MISSING") is None

    def test_add_request(self, sample_governance, pending_request):
        sample_governance.add_request(pending_request)
        assert len(sample_governance.pending_requests) == 1

    def test_add_duplicate_request_raises(self, sample_governance, pending_request):
        sample_governance.add_request(pending_request)
        with pytest.raises(ValueError):
            sample_governance.add_request(pending_request)

    def test_get_request(self, sample_governance, pending_request):
        sample_governance.add_request(pending_request)
        assert sample_governance.get_request("REQ001") == pending_request

    def test_sensitive_privileges(self, sample_governance, select_privilege, ownership_privilege):
        sample_governance.register_privilege(select_privilege)
        sample_governance.register_privilege(ownership_privilege)
        assert len(sample_governance.sensitive_privileges) == 1

    def test_get_privileges_for_role(self, sample_governance, select_privilege, column_level_privilege):
        sample_governance.register_privilege(select_privilege)
        sample_governance.register_privilege(column_level_privilege)
        analyst_privs = sample_governance.get_privileges_for_role("analyst_role")
        assert len(analyst_privs) == 2

    def test_pending_requests(self, sample_governance, pending_request, approved_request):
        sample_governance.add_request(pending_request)
        sample_governance.add_request(approved_request)
        assert len(sample_governance.pending_requests) == 1

    def test_approved_requests(self, sample_governance, pending_request, approved_request):
        sample_governance.add_request(pending_request)
        sample_governance.add_request(approved_request)
        assert len(sample_governance.approved_requests) == 1

    def test_rejected_requests(self, sample_governance, pending_request):
        pending_request.reject("Denied")
        sample_governance.add_request(pending_request)
        assert len(sample_governance.rejected_requests) == 1

    def test_summary(self, sample_governance, select_privilege, ownership_privilege):
        sample_governance.register_privilege(select_privilege)
        sample_governance.register_privilege(ownership_privilege)
        summary = sample_governance.summary
        assert summary["governance_id"] == "GOV001"
        assert summary["total_privileges"] == 2
        assert summary["sensitive_privileges"] == 1
