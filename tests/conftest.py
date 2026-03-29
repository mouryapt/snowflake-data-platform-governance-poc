import pytest
from governance.data_catalog import (
    AssetType, ClassificationLevel, OwnershipTier, TagCategory,
    DataTag, CatalogAsset, DataCatalog
)
from snowflake.access_governance import (
    RoleType, PrivilegeScope, PrivilegeAction, AccessRequestStatus,
    RolePrivilege, AccessRequest, SnowflakeAccessGovernance
)


@pytest.fixture
def classification_tag():
    return DataTag("TAG001", "PII_Marker", TagCategory.CLASSIFICATION)


@pytest.fixture
def domain_tag():
    return DataTag("TAG002", "Finance_Domain", TagCategory.DOMAIN)


@pytest.fixture
def quality_tag():
    return DataTag("TAG003", "High_Quality", TagCategory.QUALITY)


@pytest.fixture
def business_term_tag():
    return DataTag("TAG004", "Customer_LTV", TagCategory.BUSINESS_TERM)


@pytest.fixture
def pii_table_asset():
    return CatalogAsset("ASSET001", "customer_pii", AssetType.TABLE,
                        ClassificationLevel.PII, OwnershipTier.DATA_OWNER)


@pytest.fixture
def public_pipeline_asset():
    return CatalogAsset("ASSET002", "etl_pipeline", AssetType.PIPELINE,
                        ClassificationLevel.PUBLIC, OwnershipTier.PLATFORM_ADMIN)


@pytest.fixture
def restricted_report_asset():
    return CatalogAsset("ASSET003", "finance_report", AssetType.REPORT,
                        ClassificationLevel.RESTRICTED, OwnershipTier.DATA_STEWARD)


@pytest.fixture
def sample_catalog():
    return DataCatalog("CAT001", "Snowflake Data Platform")


@pytest.fixture
def select_privilege():
    return RolePrivilege("PRIV001", "analyst_role", PrivilegeAction.SELECT,
                         PrivilegeScope.TABLE, "fact_sales")


@pytest.fixture
def ownership_privilege():
    return RolePrivilege("PRIV002", "admin_role", PrivilegeAction.OWNERSHIP,
                         PrivilegeScope.GLOBAL, "ALL_TABLES")


@pytest.fixture
def delete_privilege():
    return RolePrivilege("PRIV003", "dba_role", PrivilegeAction.DELETE,
                         PrivilegeScope.TABLE, "staging_table")


@pytest.fixture
def column_level_privilege():
    return RolePrivilege("PRIV004", "analyst_role", PrivilegeAction.SELECT,
                         PrivilegeScope.COLUMN, "customer_email")


@pytest.fixture
def pending_request():
    return AccessRequest("REQ001", "john.doe", "analyst_role", "Need read access for reporting")


@pytest.fixture
def approved_request():
    req = AccessRequest("REQ002", "jane.smith", "data_steward_role", "Data quality monitoring")
    req.approve()
    return req


@pytest.fixture
def sample_governance():
    return SnowflakeAccessGovernance("GOV001")
