import json
import tempfile
import unittest
from pathlib import Path
import sys

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "utils"))
from image_training_pipeline import (
    create_stratified_split_indices,
    generate_training_augmentations,
    keep_unique_original_images,
)
from efficient_data_loader import create_train_val_test_datasets


class ImageTrainingPipelineTests(unittest.TestCase):
    def test_exact_duplicates_and_prior_augmentations_are_excluded(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            first = root / "original.jpg"
            duplicate = root / "copy.jpg"
            prior_augmentation = root / "aug_rot_001.jpg"
            image = np.full((16, 16, 3), 100, dtype=np.uint8)
            self.assertTrue(cv2.imwrite(str(first), image))
            self.assertTrue(cv2.imwrite(str(duplicate), image))
            self.assertTrue(cv2.imwrite(str(prior_augmentation), image + 1))

            unique, encoding, excluded = keep_unique_original_images({
                str(first): "class_a",
                str(duplicate): "class_a",
                str(prior_augmentation): "class_a",
            })

            self.assertEqual(len(unique), 1)
            self.assertIn(next(iter(unique)), {str(first), str(duplicate)})
            self.assertEqual(encoding, {"class_a": 0})
            retained = next(iter(unique))
            self.assertEqual(
                set(excluded),
                ({str(first), str(duplicate)} - {retained}) | {str(prior_augmentation)},
            )

    def test_split_is_disjoint_and_stratified(self):
        labels = [label for label in range(3) for _ in range(30)]
        split = create_stratified_split_indices(labels, random_state=7)

        train = set(split["train_indices"])
        validation = set(split["val_indices"])
        test = set(split["test_indices"])
        self.assertFalse(train & validation)
        self.assertFalse(train & test)
        self.assertFalse(validation & test)
        self.assertEqual(train | validation | test, set(range(len(labels))))
        for indices in (train, validation, test):
            self.assertEqual({labels[index] for index in indices}, {0, 1, 2})

    def test_split_handles_small_classes_with_holdout_in_both_splits(self):
        labels = [0] * 5 + [1] * 11
        split = create_stratified_split_indices(labels, random_state=7)

        train = set(split["train_indices"])
        validation = set(split["val_indices"])
        test = set(split["test_indices"])

        self.assertFalse(train & validation)
        self.assertFalse(train & test)
        self.assertFalse(validation & test)
        self.assertEqual(train | validation | test, set(range(len(labels))))
        for class_id in (0, 1):
            class_indices = {index for index, label in enumerate(labels) if label == class_id}
            self.assertTrue(class_indices & train)
            self.assertTrue(class_indices & validation)
            self.assertTrue(class_indices & test)

    def test_default_split_is_70_15_15(self):
        labels = [0] * 100
        split = create_stratified_split_indices(labels, random_state=7)

        self.assertEqual(len(split["train_indices"]), 70)
        self.assertEqual(len(split["val_indices"]), 15)
        self.assertEqual(len(split["test_indices"]), 15)

    def test_augmentations_are_saved_only_for_training_indices(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            image_paths = []
            labels = []
            for index in range(6):
                image_path = root / f"image_{index}.jpg"
                image = np.full((24, 24, 3), 30 + index * 20, dtype=np.uint8)
                self.assertTrue(cv2.imwrite(str(image_path), image))
                image_paths.append(str(image_path))
                labels.append("class_a" if index < 3 else "class_b")

            output_dir = root / "Training_Augmented_images"
            result = generate_training_augmentations(
                image_paths,
                labels,
                train_indices=[0, 1, 3, 4],
                output_dir=str(output_dir),
                augmentations_per_image=2,
                random_state=11,
            )
            manifest = json.loads(
                (output_dir / "augmentation_manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual(result["augmented_count"], 8)
            self.assertEqual(len(manifest["images"]), 8)
            self.assertEqual(
                {record["source"] for record in manifest["images"]},
                {image_paths[index] for index in [0, 1, 3, 4]},
            )
            self.assertTrue(all((output_dir / record["path"]).is_file() for record in manifest["images"]))

            with self.assertRaises(FileExistsError):
                generate_training_augmentations(
                    image_paths,
                    labels,
                    train_indices=[0],
                    output_dir=str(output_dir),
                )

    def test_loader_adds_manifest_images_to_training_only(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            base_path = root / "preprocessed"
            augmentation_dir = root / "Training_Augmented_images"
            for split in ("train_images", "val_images", "test_images"):
                (base_path / split).mkdir(parents=True)

            source_paths = []
            for index in range(4):
                source_path = root / f"original_{index}.jpg"
                source_path.write_bytes(b"source")
                source_paths.append(str(source_path))

            for index in range(2):
                np.savez_compressed(
                    base_path / "train_images" / f"train_{index:05d}.npz",
                    image=np.zeros((224, 224, 3), dtype=np.float32),
                )
            for split, prefix in (("val_images", "val"), ("test_images", "test")):
                np.savez_compressed(
                    base_path / split / f"{prefix}_00000.npz",
                    image=np.zeros((224, 224, 3), dtype=np.float32),
                )

            (base_path / "split_indices.json").write_text(
                json.dumps({
                    "train_indices": [0, 1],
                    "val_indices": [2],
                    "test_indices": [3],
                    "train_count": 2,
                    "val_count": 1,
                    "test_count": 1,
                }),
                encoding="utf-8",
            )
            (base_path / "image_metadata.json").write_text(
                json.dumps({"image_paths": source_paths, "labels": [0, 0, 0, 0]}),
                encoding="utf-8",
            )
            (base_path / "label_encoding.json").write_text(
                json.dumps({"class_a": 0}), encoding="utf-8"
            )
            (base_path / "preprocessing_info.json").write_text(
                json.dumps({"num_classes": 1}), encoding="utf-8"
            )

            augmentation_dir.mkdir()
            self.assertTrue(cv2.imwrite(
                str(augmentation_dir / "augmented.jpg"),
                np.full((224, 224, 3), 100, dtype=np.uint8),
            ))
            (augmentation_dir / "augmentation_manifest.json").write_text(
                json.dumps({
                    "source_split": "train",
                    "images": [{
                        "path": "augmented.jpg",
                        "source": source_paths[0],
                        "label": "class_a",
                    }],
                }),
                encoding="utf-8",
            )

            train_ds, val_ds, test_ds, metadata = create_train_val_test_datasets(
                str(base_path),
                batch_size=2,
                training_augmented_dir=str(augmentation_dir),
            )

            def sample_count(dataset):
                return sum(int(images.shape[0]) for images, _ in dataset)

            self.assertEqual(metadata["num_train"], 3)
            self.assertEqual(metadata["training_augmented_images"], 1)
            self.assertEqual(sample_count(train_ds), 3)
            self.assertEqual(metadata["num_val"], 1)
            self.assertEqual(sample_count(val_ds), 1)
            self.assertEqual(metadata["num_test"], 1)
            self.assertEqual(sample_count(test_ds), 1)


if __name__ == "__main__":
    unittest.main()
