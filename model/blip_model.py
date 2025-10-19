from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image

def predict_food_name(image_path: str) -> str:
    # 👇 用本地路径，而不是仓库名
    local_model_path = r"D:\lili\graduate\snapeats\models\blip-image-captioning-base"

    processor = BlipProcessor.from_pretrained(local_model_path)
    model = BlipForConditionalGeneration.from_pretrained(local_model_path)

    image = Image.open(image_path).convert("RGB")
    inputs = processor(image, return_tensors="pt")
    out = model.generate(**inputs)
    return processor.decode(out[0], skip_special_tokens=True).strip()