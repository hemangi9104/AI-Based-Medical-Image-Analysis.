
import os
import csv
import numpy as np
import matplotlib.pyplot as plt

from PIL import Image, ImageOps, ImageEnhance


# Folder paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

IMAGE_DIR = os.path.join(PROJECT_DIR, "IMAGES")
OUTPUT_DIR = os.path.join(BASE_DIR, "processed_images")
GRID_DIR = os.path.join(BASE_DIR, "comparison_grids")


# Preprocessing settings
SIZE_1 = (224, 224)
SIZE_2 = (512, 512)

CONTRAST_FACTOR = 1.10
SAMPLE_COUNT = 6


# Check image folder
if not os.path.isdir(IMAGE_DIR):
    print("Error: Image folder not found.")
    exit()


# Create output folders
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(GRID_DIR, exist_ok=True)

os.makedirs(os.path.join(OUTPUT_DIR, "224 x 224"), exist_ok=True)
os.makedirs(os.path.join(OUTPUT_DIR, "512 x 512"), exist_ok=True)
os.makedirs(os.path.join(OUTPUT_DIR, "minmax_512"), exist_ok=True)
os.makedirs(os.path.join(OUTPUT_DIR, "contrast_512"), exist_ok=True)


# Resize image while preserving aspect ratio
def resize_image(image, target_size):

    resized = ImageOps.contain(
        image,
        target_size,
        method=Image.Resampling.LANCZOS
    )

    new_image = Image.new("L", target_size, 0)

    x = (target_size[0] - resized.width) // 2
    y = (target_size[1] - resized.height) // 2

    new_image.paste(resized, (x, y))

    return new_image


# Apply Min-Max normalization
def normalize_image(image):

    image_array = np.array(image).astype("float32")

    minimum = image_array.min()
    maximum = image_array.max()

    if maximum > minimum:
        image_array = (
            (image_array - minimum) /
            (maximum - minimum)
        )
    else:
        image_array = np.zeros_like(image_array)

    return image_array


# Reproducible X-ray image loader
def load_xray(image_path, target_size=(512, 512)):

    image = Image.open(image_path).convert("L")

    image = resize_image(image, target_size)

    image_array = normalize_image(image)

    return image_array


# Read image filenames
image_files = []

for file_name in os.listdir(IMAGE_DIR):

    if file_name.lower().endswith(".png"):
        image_files.append(file_name)

image_files.sort()

print("Total Image Found:", len(image_files))

sample_files = image_files[:SAMPLE_COUNT]

print("Sample Image Selected:", len(sample_files))


# Process sample images
processed_images = []

for file_name in sample_files:

    image_path = os.path.join(IMAGE_DIR, file_name)

    original = Image.open(image_path).convert("L")

    image_224 = resize_image(original, SIZE_1)
    image_512 = resize_image(original, SIZE_2)

    normalized_array = normalize_image(image_512)

    normalized_image = Image.fromarray(
        (normalized_array * 255).astype("uint8")
    )

    contrast_image = ImageEnhance.Contrast(
        image_512
    ).enhance(CONTRAST_FACTOR)

    # Save processed images
    image_224.save(
        os.path.join(OUTPUT_DIR, "224 x 224", file_name)
    )

    image_512.save(
        os.path.join(OUTPUT_DIR, "512 x 512", file_name)
    )

    normalized_image.save(
        os.path.join(OUTPUT_DIR, "minmax_512", file_name)
    )

    contrast_image.save(
        os.path.join(OUTPUT_DIR, "contrast_512", file_name)
    )

    processed_images.append(
        (file_name, original, image_224, image_512,
         normalized_image, contrast_image)
    )


# Verify reproducible loader
if sample_files:

    sample_path = os.path.join(IMAGE_DIR, sample_files[0])

    loaded_image = load_xray(sample_path, SIZE_2)

    print("Loader Output Shape:", loaded_image.shape)
    print("Loader Minimum Value:", loaded_image.min())
    print("Loader Maximum Value:", loaded_image.max())


# Create comparison grid
rows = len(processed_images)
columns = 5

if rows > 0:

    fig, axes = plt.subplots(
        rows,
        columns,
        figsize=(15, 3 * rows),
        squeeze=False
    )

    titles = [
        "Original Image",
        "224 x 224",
        "512 x 512",
        "Min-Max Normalization",
        "Contrast 1.10"
    ]

    for row, item in enumerate(processed_images):

        file_name, original, image_224, image_512, normalized, contrast = item

        images = [
            original,
            image_224,
            image_512,
            normalized,
            contrast
        ]

        for column in range(columns):

            axes[row, column].imshow(
                images[column],
                cmap="gray",
                vmin=0,
                vmax=255
            )

            axes[row, column].axis("off")

            if row == 0:
                axes[row, column].set_title(titles[column])

        axes[row, 0].set_ylabel(file_name, fontsize=7)

    plt.tight_layout()

    grid_path = os.path.join(
        GRID_DIR,
        "week02_comparison_grid.png"
    )

    plt.savefig(grid_path, dpi=150)
    plt.close()

else:
    grid_path = "No comparison grid created."


# Save preprocessing parameters
parameter_path = os.path.join(
    BASE_DIR,
    "preprocessing_parameters.csv"
)

with open(parameter_path, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow(["Parameter", "Value"])

    writer.writerow(["Resolution 1", "224 x 224"])
    writer.writerow(["Resolution 2", "512 x 512"])
    writer.writerow(["Resizing Method", "LANCZOS"])
    writer.writerow(["Aspect Ratio", "Preserved"])
    writer.writerow(["Padding", "Black, centered"])
    writer.writerow(["Normalization", "Min-Max, 0 to 1"])
    writer.writerow(["Contrast Factor", CONTRAST_FACTOR])
    writer.writerow(["Sample Count", len(sample_files)])
    writer.writerow(["Rotation", "Not Applied"])
    writer.writerow(["Flipping", "Not Applied"])


# Generate Week 02 report
report_path = os.path.join(
    BASE_DIR,
    "week02_report.txt"
)

with open(report_path, "w") as file:

    file.write("WEEK 02 IMAGE PREPROCESSING REPORT\n\n")

    file.write("Total PNG Images Found: " + str(len(image_files)) + "\n")
    file.write("Sample Images Processed: " + str(len(sample_files)) + "\n")
    file.write("Resolution 1: 224 x 224\n")
    file.write("Resolution 2: 512 x 512\n")
    file.write("Normalization: Min-Max\n")
    file.write("Contrast Factor: 1.10\n")
    file.write("Resizing Method: LANCZOS\n")
    file.write("Aspect Ratio: Preserved\n")
    file.write("Padding: Black and centered\n")
    file.write("Rotation: Not Applied\n")
    file.write("Flipping: Not Applied\n")
    file.write("Loader: Implemented and tested\n")
    file.write("Original Images Were Not Modified.\n")
    file.write("Processed Images Were Saved Separately.\n")


# Final output
print("\nWEEK 02 PREPROCESSING COMPLETED")

print("Total Images:", len(image_files))
print("Sample Images Processed:", len(sample_files))
print("Comparison Grid:", grid_path)
print("Parameters Saved:", parameter_path)
print("Report Saved:", report_path)
