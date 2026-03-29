import pytest
from governance.data_catalog import (
    AssetType, ClassificationLevel, OwnershipTier, TagCategory,
    DataTag, CatalogAsset, DataCatalog
)


class TestDataTag:
    def test_creation(self, classification_tag):
        assert classification_tag.tag_id == "TAG001"
        assert classification_tag.category == TagCategory.CLASSIFICATION

    def test_is_classification(self, classification_tag):
        assert classification_tag.is_classification is True

    def test_is_not_classification(self, domain_tag):
        assert domain_tag.is_classification is False

    def test_is_domain(self, domain_tag):
        assert domain_tag.is_domain is True

    def test_is_not_domain(self, classification_tag):
        assert classification_tag.is_domain is False

    def test_is_quality(self, quality_tag):
        assert quality_tag.is_quality is True

    def test_is_not_quality(self, domain_tag):
        assert domain_tag.is_quality is False

    def test_is_business_term(self, business_term_tag):
        assert business_term_tag.is_business_term is True

    def test_is_not_business_term(self, classification_tag):
        assert classification_tag.is_business_term is False


class TestCatalogAsset:
    def test_creation(self, pii_table_asset):
        assert pii_table_asset.asset_id == "ASSET001"
        assert pii_table_asset.classification == ClassificationLevel.PII

    def test_add_tag(self, pii_table_asset, classification_tag):
        pii_table_asset.add_tag(classification_tag)
        assert len(pii_table_asset.tags) == 1

    def test_add_duplicate_tag_raises(self, pii_table_asset, classification_tag):
        pii_table_asset.add_tag(classification_tag)
        with pytest.raises(ValueError):
            pii_table_asset.add_tag(classification_tag)

    def test_get_tag(self, pii_table_asset, classification_tag):
        pii_table_asset.add_tag(classification_tag)
        assert pii_table_asset.get_tag("TAG001") == classification_tag

    def test_get_tag_not_found(self, pii_table_asset):
        assert pii_table_asset.get_tag("MISSING") is None

    def test_classification_tags(self, pii_table_asset, classification_tag, domain_tag):
        pii_table_asset.add_tag(classification_tag)
        pii_table_asset.add_tag(domain_tag)
        assert len(pii_table_asset.classification_tags) == 1

    def test_domain_tags(self, pii_table_asset, classification_tag, domain_tag):
        pii_table_asset.add_tag(classification_tag)
        pii_table_asset.add_tag(domain_tag)
        assert len(pii_table_asset.domain_tags) == 1

    def test_is_pii_pii(self, pii_table_asset):
        assert pii_table_asset.is_pii is True

    def test_is_pii_confidential(self):
        a = CatalogAsset("A1", "conf_data", AssetType.TABLE, ClassificationLevel.CONFIDENTIAL,
                         OwnershipTier.DATA_OWNER)
        assert a.is_pii is True

    def test_is_pii_restricted(self, restricted_report_asset):
        assert restricted_report_asset.is_pii is True

    def test_is_not_pii_public(self, public_pipeline_asset):
        assert public_pipeline_asset.is_pii is False

    def test_is_table(self, pii_table_asset):
        assert pii_table_asset.is_table is True

    def test_is_pipeline(self, public_pipeline_asset):
        assert public_pipeline_asset.is_pipeline is True

    def test_is_report(self, restricted_report_asset):
        assert restricted_report_asset.is_report is True

    def test_is_restricted_access_restricted(self, restricted_report_asset):
        assert restricted_report_asset.is_restricted_access is True

    def test_is_restricted_access_pii(self, pii_table_asset):
        assert pii_table_asset.is_restricted_access is True

    def test_is_not_restricted_access(self, public_pipeline_asset):
        assert public_pipeline_asset.is_restricted_access is False


class TestDataCatalog:
    def test_creation(self, sample_catalog):
        assert sample_catalog.catalog_id == "CAT001"
        assert sample_catalog.platform_name == "Snowflake Data Platform"

    def test_register_asset(self, sample_catalog, pii_table_asset):
        sample_catalog.register_asset(pii_table_asset)
        assert len(sample_catalog.assets) == 1

    def test_register_duplicate_asset_raises(self, sample_catalog, pii_table_asset):
        sample_catalog.register_asset(pii_table_asset)
        with pytest.raises(ValueError):
            sample_catalog.register_asset(pii_table_asset)

    def test_get_asset(self, sample_catalog, pii_table_asset):
        sample_catalog.register_asset(pii_table_asset)
        assert sample_catalog.get_asset("ASSET001") == pii_table_asset

    def test_get_asset_not_found(self, sample_catalog):
        assert sample_catalog.get_asset("MISSING") is None

    def test_pii_assets(self, sample_catalog, pii_table_asset, public_pipeline_asset):
        sample_catalog.register_asset(pii_table_asset)
        sample_catalog.register_asset(public_pipeline_asset)
        assert len(sample_catalog.pii_assets) == 1

    def test_restricted_assets(self, sample_catalog, pii_table_asset, restricted_report_asset):
        sample_catalog.register_asset(pii_table_asset)
        sample_catalog.register_asset(restricted_report_asset)
        assert len(sample_catalog.restricted_assets) == 2

    def test_get_by_type_table(self, sample_catalog, pii_table_asset, public_pipeline_asset):
        sample_catalog.register_asset(pii_table_asset)
        sample_catalog.register_asset(public_pipeline_asset)
        tables = sample_catalog.get_by_type(AssetType.TABLE)
        assert len(tables) == 1

    def test_get_by_owner_tier(self, sample_catalog, pii_table_asset, public_pipeline_asset):
        sample_catalog.register_asset(pii_table_asset)
        sample_catalog.register_asset(public_pipeline_asset)
        owner_assets = sample_catalog.get_by_owner_tier(OwnershipTier.DATA_OWNER)
        assert len(owner_assets) == 1

    def test_summary(self, sample_catalog, pii_table_asset):
        sample_catalog.register_asset(pii_table_asset)
        summary = sample_catalog.summary
        assert summary["catalog_id"] == "CAT001"
        assert summary["total_assets"] == 1
        assert summary["pii_assets"] == 1
