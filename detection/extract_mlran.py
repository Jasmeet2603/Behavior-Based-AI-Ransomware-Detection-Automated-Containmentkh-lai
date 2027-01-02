import json
from pathlib import Path
from collections import defaultdict

import numpy as np
import pandas as pd
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "datasets" / "raw"

OUTPUT = ROOT / "datasets" / "behavioral_dataset.csv"

EXCLUDED_IDS = {
    11898,
    11899,
    12057,
    12107
}

CHUNK_SIZE = 512

OPERATIONS = {
    "CREATED": "files_created",
    "MODIFIED": "files_modified",
    "DELETED": "files_deleted",
    "RENAMED": "files_renamed"
}


def extract_dataset():

    print("Loading metadata...")

    metadata = pd.read_csv(
        RAW / "mlran_dataset_metadata.csv"
    )

    metadata = metadata[
        ~metadata["sample_id"].isin(EXCLUDED_IDS)
    ]

    print("Loading feature dictionary...")

    with open(
        RAW / "3_file_feature_names_dic.json",
        encoding="utf-8"
    ) as file:

        feature_names = json.load(file)

    groups = defaultdict(list)

    observed_operations = set()

    for feature_id, name in feature_names.items():

        parts = name.split(":", 2)

        if len(parts) != 3:
            continue

        category, operation, path = parts

        if category != "FILE":
            continue

        observed_operations.add(operation)

        if operation in OPERATIONS and path:

            groups[OPERATIONS[operation]].append(
                str(feature_id)
            )

    print("Available operations:")
    print(sorted(observed_operations))

    print("\nSelected feature groups:")

    for name, columns in groups.items():
        print(name, len(columns))

    del feature_names

    print("\nOpening Parquet dataset...")

    parquet = pq.ParquetFile(
        RAW / "3_file_dataset.parquet",
        thrift_string_size_limit=1024**3,
        thrift_container_size_limit=1024**3
    )

    sample_table = parquet.read(
        columns=["sample_id"]
    )

    sample_ids = (
        sample_table.column("sample_id")
        .to_numpy()
    )

    result = pd.DataFrame({
        "sample_id": sample_ids
    })

    available_columns = set(
        parquet.schema.names
    )

    for name, columns in groups.items():

        columns = [
            column for column in columns
            if column in available_columns
        ]

        if not columns:
            continue

        totals = np.zeros(
            len(sample_ids),
            dtype=np.int64
        )

        for start in range(
            0, len(columns), CHUNK_SIZE
        ):

            chunk = columns[
                start:start + CHUNK_SIZE
            ]

            table = parquet.read(
                columns=chunk,
                use_threads=False
            )

            values = table.to_pandas().to_numpy()

            if not np.isfinite(values).all():
                raise ValueError(
                    "Non-finite feature values"
                )

            if (values < 0).any():
                raise ValueError(
                    "Unexpected negative values"
                )

            totals += np.count_nonzero(
                values > 0,
                axis=1
            )

            del table, values

            if start % (CHUNK_SIZE * 50) == 0:

                print(
                    f"{name}: "
                    f"{start}/{len(columns)}"
                )

        result[name] = totals

    if len(result.columns) == 1:
        raise ValueError(
            "No compatible features found"
        )

    result = result.merge(
        metadata[[
            "sample_id",
            "sha256",
            "sample_type",
            "ransomware_family"
        ]],
        on="sample_id",
        how="inner",
        validate="one_to_one"
    )

    result = result.rename(
        columns={"sample_type": "label"}
    )

    result["source"] = "MLRan"

    if set(result["label"].unique()) != {0, 1}:
        raise ValueError("Invalid labels")

    result.to_csv(
        OUTPUT,
        index=False
    )

    print("\nDataset created:", OUTPUT)

    print("Shape:", result.shape)

    print(result["label"].value_counts())

    print(result.head())


if __name__ == "__main__":
    extract_dataset()