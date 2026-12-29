import json
from pathlib import Path
from dataclasses import dataclass, asdict

import torch
from PIL import Image, ImageDraw
from transformers import DetrImageProcessor, DetrForObjectDetection


# 1. Project paths
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"
OUTPUT_DIR = BASE_DIR / "outputs"
ANNOTATED_DIR = BASE_DIR / "annotated_images"

OUTPUT_DIR.mkdir(exist_ok=True)
ANNOTATED_DIR.mkdir(exist_ok=True)


# 2. Load DETR model
MODEL_NAME = "facebook/detr-resnet-50"

print("Loading DETR model...")

processor = DetrImageProcessor.from_pretrained(MODEL_NAME)
model = DetrForObjectDetection.from_pretrained(MODEL_NAME)
model.eval()

print("Model loaded successfully!")


# 3. Base Python class
@dataclass
class DetectedObject:
    label: str
    confidence: float
    bbox: tuple
    color: str
    size: str
    position: str

    def to_dict(self):
        return asdict(self)

    def __repr__(self):
        return (
            f"{self.label}("
            f"confidence={self.confidence:.2f}, "
            f"color={self.color}, "
            f"size={self.size}, "
            f"position={self.position})"
        )


# 4. Create subclasses dynamically
object_classes = {}

def make_class(label):
    class_name = label.replace(" ", "").capitalize()

    if class_name not in object_classes:
        object_classes[class_name] = type(
            class_name,
            (DetectedObject,),
            {}
        )

    return object_classes[class_name]


# 5. Calculate object color
def get_dominant_color(image, box):
    crop = image.crop(box).convert("RGB")
    crop = crop.resize((1, 1))

    r, g, b = crop.getpixel((0, 0))

    if max(r, g, b) - min(r, g, b) < 25:
        if r > 210:
            return "white"
        if r < 60:
            return "black"
        return "gray"

    if r >= g and r >= b:
        return "red"
    if g >= r and g >= b:
        return "green"
    return "blue"


# 6. Calculate relative size
def get_size(box, image_width, image_height):
    x1, y1, x2, y2 = box

    area = ((x2 - x1) * (y2 - y1)) / (
        image_width * image_height
    )

    if area < 0.10:
        return "small"
    elif area < 0.35:
        return "medium"
    return "large"


# 7. Calculate position
def get_position(box, image_width):
    center_x = (box[0] + box[2]) / 2

    if center_x < image_width / 3:
        return "left"
    elif center_x < 2 * image_width / 3:
        return "center"
    return "right"


# 8. Process all images
results = []
image_files = []

for extension in ["*.jpg", "*.jpeg", "*.png", "*.webp"]:
    image_files.extend(IMAGE_DIR.glob(extension))

print(f"Found {len(image_files)} images.")

for image_path in image_files:

    print(f"\nProcessing: {image_path.name}")

    image = Image.open(image_path).convert("RGB")
    width, height = image.size

    inputs = processor(images=image, return_tensors="pt")

    with torch.no_grad():
        outputs = model(**inputs)

    target_sizes = torch.tensor([[height, width]])

    detections = processor.post_process_object_detection(
        outputs,
        target_sizes=target_sizes,
        threshold=0.5
    )[0]

    detected_objects = []
    draw = ImageDraw.Draw(image)

    # Sort by confidence and keep the top 3
    scores = detections["scores"]
    sorted_indices = torch.argsort(scores, descending=True)[:3]

    for index in sorted_indices:

        score = detections["scores"][index].item()
        label_id = detections["labels"][index].item()
        label = model.config.id2label[label_id]

        box = detections["boxes"][index].tolist()
        box = [int(value) for value in box]

        color = get_dominant_color(image, box)
        size = get_size(box, width, height)
        position = get_position(box, width)

        ObjectClass = make_class(label)

        obj = ObjectClass(
            label=label,
            confidence=round(score, 4),
            bbox=tuple(box),
            color=color,
            size=size,
            position=position
        )

        detected_objects.append(obj)

        draw.rectangle(box, outline="red", width=3)
        draw.text(
            (box[0], max(0, box[1] - 15)),
            f"{label} {score:.2f}",
            fill="red"
        )

        print(obj)

    results.append({
        "image": image_path.name,
        "objects": [obj.to_dict() for obj in detected_objects]
    })

    image.save(ANNOTATED_DIR / image_path.name)


# 9. Save JSON results
json_path = OUTPUT_DIR / "image_objects.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(results, file, ensure_ascii=False, indent=4)

total_objects = sum(
    len(item["objects"]) for item in results
)

print("\nImage detection completed!")
print(f"Images processed: {len(results)}")
print(f"Total detected objects: {total_objects}")
print(f"Results saved to: {json_path}")
print(f"Annotated images saved to: {ANNOTATED_DIR}")