from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class AssetType(Enum):
    TABLE = "TABLE"
    VIEW = "VIEW"
    COLUMN = "COLUMN"
    PIPELINE = "PIPELINE"
    REPORT = "REPORT"
    METRIC = "METRIC"


class ClassificationLevel(Enum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"
    PII = "PII"


class OwnershipTier(Enum):
    DATA_OWNER = "DATA_OWNER"
    DATA_STEWARD = "DATA_STEWARD"
    DATA_CONSUMER = "DATA_CONSUMER"
    PLATFORM_ADMIN = "PLATFORM_ADMIN"


class TagCategory(Enum):
    DOMAIN = "DOMAIN"
    QUALITY = "QUALITY"
    CLASSIFICATION = "CLASSIFICATION"
    BUSINESS_TERM = "BUSINESS_TERM"


@dataclass
class DataTag:
    tag_id: str
    tag_name: str
    category: TagCategory

    @property
    def is_classification(self) -> bool:
        return self.category == TagCategory.CLASSIFICATION

    @property
    def is_domain(self) -> bool:
        return self.category == TagCategory.DOMAIN

    @property
    def is_quality(self) -> bool:
        return self.category == TagCategory.QUALITY

    @property
    def is_business_term(self) -> bool:
        return self.category == TagCategory.BUSINESS_TERM


@dataclass
class CatalogAsset:
    asset_id: str
    asset_name: str
    asset_type: AssetType
    classification: ClassificationLevel
    owner_tier: OwnershipTier
    _tags: Dict[str, DataTag] = field(default_factory=dict)

    def add_tag(self, tag: DataTag) -> None:
        if tag.tag_id in self._tags:
            raise ValueError(f"Tag {tag.tag_id} already exists on asset")
        self._tags[tag.tag_id] = tag

    def get_tag(self, tag_id: str) -> Optional[DataTag]:
        return self._tags.get(tag_id)

    @property
    def tags(self) -> List[DataTag]:
        return list(self._tags.values())

    @property
    def classification_tags(self) -> List[DataTag]:
        return [t for t in self._tags.values() if t.is_classification]

    @property
    def domain_tags(self) -> List[DataTag]:
        return [t for t in self._tags.values() if t.is_domain]

    @property
    def is_pii(self) -> bool:
        return self.classification in (ClassificationLevel.CONFIDENTIAL, ClassificationLevel.RESTRICTED, ClassificationLevel.PII)

    @property
    def is_table(self) -> bool:
        return self.asset_type == AssetType.TABLE

    @property
    def is_pipeline(self) -> bool:
        return self.asset_type == AssetType.PIPELINE

    @property
    def is_report(self) -> bool:
        return self.asset_type == AssetType.REPORT

    @property
    def is_restricted_access(self) -> bool:
        return self.classification in (ClassificationLevel.RESTRICTED, ClassificationLevel.PII)


@dataclass
class DataCatalog:
    catalog_id: str
    platform_name: str
    _assets: Dict[str, CatalogAsset] = field(default_factory=dict)

    def register_asset(self, asset: CatalogAsset) -> None:
        if asset.asset_id in self._assets:
            raise ValueError(f"Asset {asset.asset_id} already registered")
        self._assets[asset.asset_id] = asset

    def get_asset(self, asset_id: str) -> Optional[CatalogAsset]:
        return self._assets.get(asset_id)

    @property
    def assets(self) -> List[CatalogAsset]:
        return list(self._assets.values())

    @property
    def pii_assets(self) -> List[CatalogAsset]:
        return [a for a in self._assets.values() if a.is_pii]

    @property
    def restricted_assets(self) -> List[CatalogAsset]:
        return [a for a in self._assets.values() if a.is_restricted_access]

    def get_by_type(self, asset_type: AssetType) -> List[CatalogAsset]:
        return [a for a in self._assets.values() if a.asset_type == asset_type]

    def get_by_owner_tier(self, owner_tier: OwnershipTier) -> List[CatalogAsset]:
        return [a for a in self._assets.values() if a.owner_tier == owner_tier]

    @property
    def summary(self) -> dict:
        return {
            "catalog_id": self.catalog_id,
            "platform_name": self.platform_name,
            "total_assets": len(self._assets),
            "pii_assets": len(self.pii_assets),
            "restricted_assets": len(self.restricted_assets),
        }
