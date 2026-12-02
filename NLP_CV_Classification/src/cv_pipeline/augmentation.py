import os
import random

import albumentations as A
import cv2
import matplotlib.pyplot as plt

TARGET_IMG_SIZE = 224


def create_augmentation_pipeline(
    shift_limit: float = 0.0, scale_limit: float = 0.0, rotate_limit: int = 0,
    brightness_limit: float = 0.0, contrast_limit: float = 0.0, p_flip: float = 0.0,
    resize_crop_scale: tuple[float, float] = (0.8, 1.0),
    resize_crop_ratio: tuple[float, float] = (0.9, 1.1),
    coarse_dropout_max_holes: int = 0, coarse_dropout_max_height: int = 8,
    coarse_dropout_max_width: int = 8, blur_limit: int = 0,
) -> A.Compose:
    transforms = [
        A.ShiftScaleRotate(shift_limit=shift_limit, scale_limit=scale_limit, rotate_limit=rotate_limit, p=0.7),
        A.HorizontalFlip(p=p_flip),
        A.RandomResizedCrop(height=TARGET_IMG_SIZE, width=TARGET_IMG_SIZE, scale=resize_crop_scale, ratio=resize_crop_ratio, p=1.0),
        A.RandomBrightnessContrast(brightness_limit=brightness_limit, contrast_limit=contrast_limit, p=0.5),
    ]
    if coarse_dropout_max_holes > 0:
        transforms.append(A.CoarseDropout(max_holes=coarse_dropout_max_holes, max_height=coarse_dropout_max_height, max_width=coarse_dropout_max_width, fill_value=0, p=0.5))
    if blur_limit > 0:
        blur_limit = max(3, blur_limit | 1)
        transforms.append(A.Blur(blur_limit=blur_limit, p=0.3))
    return A.Compose(transforms)


def get_augmentation_config() -> dict:
    return {
        "name": "Strong Geometric + Extreme (N=2)",
        "num_augs_per_image": 2,
        "pipelines": [
            create_augmentation_pipeline(0.2, 0.2, 25, 0.1, 0.1, 0.7, (0.7, 1.0), (0.8, 1.2), 10, 10, 10, 5),
            create_augmentation_pipeline(0.3, 0.3, 45, 0.4, 0.4, 0.8, (0.6, 1.0), (0.7, 1.3), 15, 15, 15, 7),
        ],
    }


def show_augmentation_examples(df_row: dict, image_dir: str, aug_config: dict) -> None:
    img_path = os.path.join(image_dir, df_row["image"])
    original = cv2.imread(img_path)
    if original is None:
        print(f"Warning: Could not read {img_path}")
        return
    original = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
    n = aug_config["num_augs_per_image"] + 1
    fig, axes = plt.subplots(1, n, figsize=(20, 5))
    axes[0].imshow(original)
    axes[0].set_title("Original"); axes[0].axis("off")
    for i in range(aug_config["num_augs_per_image"]):
        pipeline = random.choice(aug_config["pipelines"])
        aug = pipeline(image=original)
        axes[i + 1].imshow(aug["image"], cmap="gray")
        axes[i + 1].set_title(f"Augmented {i + 1}"); axes[i + 1].axis("off")
    plt.suptitle(f"Category: {df_row.get('main_category', 'N/A')}")
    plt.show()
