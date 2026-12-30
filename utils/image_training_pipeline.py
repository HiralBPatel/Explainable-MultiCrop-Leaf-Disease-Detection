"""Leakage-safe utilities for preparing the crop-leaf image training data."""

import hashlib
import json
import os
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import cv2
import numpy as np


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
AUGMENTED_PREFIXES = ("aug_", "aug-")


def keep_unique_original_images(
    image_labels: Dict[str, str],
    exclude_aug_prefixes: bool = False,
) -> Tuple[Dict[str, str], Dict[str, int], List[str]]:
    """Exclude exact duplicate files and unreadable images, and optionally named aug prefixes."""
    unique_labels: Dict[str, str] = {}
    excluded_paths: List[str] = []
    digest_records: Dict[str, List[Tuple[str, str]]] = {}

    for image_path, label in sorted(image_labels.items()):
        path = Path(image_path)
        if path.suffix.lower() not in IMAGE_EXTENSIONS:
            excluded_paths.append(str(path))
            continue
        if exclude_aug_prefixes and path.name.lower().startswith(AUGMENTED_PREFIXES):
            excluded_paths.append(str(path))
            continue
        if cv2.imread(str(path), cv2.IMREAD_COLOR) is None:
            excluded_paths.append(str(path))
            continue

        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        digest_records.setdefault(digest, []).append((label, str(path)))

    for records in digest_records.values():
        labels = {label for label, _ in records}
        if len(labels) > 1:
            excluded_paths.extend(path for _, path in records)
            continue

        keeper_label, keeper_path = records[0]
        unique_labels[keeper_path] = keeper_label
        excluded_paths.extend(path for _, path in records[1:])

    labels = sorted(set(unique_labels.values()))
    label_encoding = {label: index for index, label in enumerate(labels)}
    if not unique_labels:
        raise ValueError("No original images remain after filtering duplicates.")
    return unique_labels, label_encoding, excluded_paths


def create_stratified_split_indices(
    labels: Sequence[int],
    train_fraction: float = 0.70,
    validation_fraction: float = 0.15,
    test_fraction: float = 0.15,
    random_state: int = 42,
) -> Dict[str, List[int]]:
    """Create a deterministic stratified split with small-class-safe allocation."""
    fractions = (train_fraction, validation_fraction, test_fraction)
    if any(value <= 0 for value in fractions) or not np.isclose(sum(fractions), 1.0):
        raise ValueError("Train, validation, and test fractions must be positive and sum to 1.")

    labels_array = np.asarray(labels)
    if labels_array.ndim != 1 or labels_array.size == 0:
        raise ValueError("labels must be a non-empty one-dimensional sequence.")

    classes, counts = np.unique(labels_array, return_counts=True)
    too_small = {int(cls): int(count) for cls, count in zip(classes, counts) if count < 3}
    if too_small:
        raise ValueError(
            "Each class needs at least 3 original images for train/validation/test "
            f"evaluation; insufficient counts: {too_small}"
        )

    rng = np.random.default_rng(random_state)
    train_indices: List[int] = []
    validation_indices: List[int] = []
    test_indices: List[int] = []

    for cls in classes:
        cls_indices = np.flatnonzero(labels_array == cls)
        rng.shuffle(cls_indices)
        count = len(cls_indices)

        train_count = int(round(count * train_fraction))
        train_count = max(1, min(train_count, count - 2))
        val_count = max(1, int(round(count * validation_fraction)))
        test_count = count - train_count - val_count
        if test_count < 1:
            test_count = 1
            val_count = count - train_count - test_count

        train_indices.extend(cls_indices[:train_count].tolist())
        validation_indices.extend(
            cls_indices[train_count:train_count + val_count].tolist()
        )
        test_indices.extend(
            cls_indices[train_count + val_count:].tolist()
        )

    rng.shuffle(train_indices)
    rng.shuffle(validation_indices)
    rng.shuffle(test_indices)
    return {
        "train_indices": train_indices,
        "val_indices": validation_indices,
        "test_indices": test_indices,
    }


def generate_training_augmentations(
    image_paths: Sequence[str],
    labels: Sequence[str],
    train_indices: Sequence[int],
    output_dir: str,
    augmentations_per_image: int = 8,
    random_state: int = 42,
    overwrite: bool = False,
) -> Dict[str, object]:
    """Write transformed copies of training images only to a fresh output folder."""
    if augmentations_per_image < 1:
        raise ValueError("augmentations_per_image must be at least 1.")
    if len(image_paths) != len(labels):
        raise ValueError("image_paths and labels must have equal lengths.")

    output_path = Path(output_dir)
    if output_path.exists() and any(output_path.iterdir()):
        if overwrite:
            import shutil
            shutil.rmtree(output_path)
        else:
            raise FileExistsError(
                f"{output_path} is not empty. Choose a new run folder or pass overwrite=True; existing "
                "augmentation outputs are never reused or overwritten."
            )
    output_path.mkdir(parents=True, exist_ok=True)

    try:
        from .data_utils import preprocess_image_complete
    except ImportError:
        from data_utils import preprocess_image_complete

    rng = np.random.default_rng(random_state)
    records: List[Dict[str, str]] = []
    for source_index in train_indices:
        source_path = Path(image_paths[int(source_index)])
        image = cv2.imread(str(source_path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Unable to read training image: {source_path}")

        image = cv2.resize(image, (224, 224))
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        label = labels[int(source_index)]
        label_dir = output_path / label
        label_dir.mkdir(parents=True, exist_ok=True)
        height, width = image.shape[:2]

        for variant in range(augmentations_per_image):
            angle = float(rng.uniform(-18.0, 18.0))
            scale = float(rng.uniform(0.9, 1.1))
            matrix = cv2.getRotationMatrix2D((width / 2.0, height / 2.0), angle, scale)
            matrix[0, 2] += float(rng.uniform(-0.08, 0.08) * width)
            matrix[1, 2] += float(rng.uniform(-0.08, 0.08) * height)
            augmented = cv2.warpAffine(
                image,
                matrix,
                (width, height),
                borderMode=cv2.BORDER_REFLECT_101,
            )
            if bool(rng.integers(0, 2)):
                augmented = cv2.flip(augmented, 1)
            alpha = float(rng.uniform(0.9, 1.1))
            beta = float(rng.uniform(-12.0, 12.0))
            augmented = cv2.convertScaleAbs(augmented, alpha=alpha, beta=beta)
            augmented = augmented.astype(np.float32) / 255.0
            augmented, _ = preprocess_image_complete(
                augmented,
                denoise=True,
                enhance=True,
                sharpen=True,
                check_quality=False,
            )
            augmented = np.clip(augmented * 255.0, 0, 255).astype(np.uint8)
            augmented = cv2.cvtColor(augmented, cv2.COLOR_RGB2BGR)

            filename = f"{source_path.stem}_train_aug_{variant + 1:02d}.jpg"
            destination = label_dir / filename
            if not cv2.imwrite(str(destination), augmented):
                raise OSError(f"Unable to save augmented image: {destination}")
            records.append({
                "path": str(destination.relative_to(output_path)),
                "label": label,
                "source": str(source_path),
            })

    manifest_path = output_path / "augmentation_manifest.json"
    with manifest_path.open("w", encoding="utf-8") as manifest_file:
        json.dump(
            {
                "source_split": "train",
                "augmentations_per_image": augmentations_per_image,
                "images": records,
            },
            manifest_file,
            indent=2,
        )
    return {
        "output_dir": str(output_path),
        "augmented_count": len(records),
        "manifest_path": str(manifest_path),
    }
