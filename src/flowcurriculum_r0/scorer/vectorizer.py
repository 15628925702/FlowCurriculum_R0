from __future__ import annotations

from dataclasses import dataclass

from flowcurriculum_r0.schemas import DifficultyFeatureRecord

NUMERIC_FEATURES = [
    "pass_k",
    "prediction_entropy",
    "self_consistency",
    "semantic_judge_score",
    "novelty_score",
    "repairability",
    "risk_score",
    "query_length",
    "call_depth",
    "dependency_density",
    "solver_domain_accuracy",
    "solver_overall_accuracy",
]


@dataclass(slots=True)
class FeatureVectorizer:
    domains: list[str]
    error_types: list[str]
    numeric_means: list[float]
    numeric_stds: list[float]

    @classmethod
    def fit(cls, records: list[DifficultyFeatureRecord]) -> "FeatureVectorizer":
        domains = sorted({record.domain for record in records})
        error_types = sorted({record.error_type for record in records})
        columns = [[float(getattr(record, field)) for record in records] for field in NUMERIC_FEATURES]
        means = [sum(column) / len(column) for column in columns]
        stds = [_std(column, mean) for column, mean in zip(columns, means, strict=True)]
        return cls(
            domains=domains,
            error_types=error_types,
            numeric_means=means,
            numeric_stds=stds,
        )

    def transform(self, record: DifficultyFeatureRecord) -> list[float]:
        raw_values = [float(getattr(record, field)) for field in NUMERIC_FEATURES]
        values = [
            (value - mean) / std
            for value, mean, std in zip(
                raw_values, self.numeric_means, self.numeric_stds, strict=True
            )
        ]
        values.extend(1.0 if record.domain == domain else 0.0 for domain in self.domains)
        values.extend(
            1.0 if record.error_type == error_type else 0.0 for error_type in self.error_types
        )
        return values

    def transform_many(self, records: list[DifficultyFeatureRecord]) -> list[list[float]]:
        return [self.transform(record) for record in records]

    def feature_names(self) -> list[str]:
        return (
            list(NUMERIC_FEATURES)
            + [f"domain={domain}" for domain in self.domains]
            + [f"error={error_type}" for error_type in self.error_types]
        )

    def to_dict(self) -> dict:
        return {
            "domains": self.domains,
            "error_types": self.error_types,
            "numeric_means": self.numeric_means,
            "numeric_stds": self.numeric_stds,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "FeatureVectorizer":
        return cls(
            domains=[str(item) for item in data.get("domains", [])],
            error_types=[str(item) for item in data.get("error_types", [])],
            numeric_means=[float(item) for item in data.get("numeric_means", [])],
            numeric_stds=[float(item) for item in data.get("numeric_stds", [])],
        )


def _std(values: list[float], mean: float) -> float:
    variance = sum((value - mean) ** 2 for value in values) / len(values)
    std = variance**0.5
    return std if std > 1e-9 else 1.0
