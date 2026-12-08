from pathlib import Path
import json

import cv2
import numpy as np
from PIL import Image

import tensorflow as tf
from tensorflow.keras.models import Model


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "mobilenetv3_finetuned.keras"
MAPPING_PATH = BASE_DIR / "class_mapping.json"
OOD_PROFILE_PATH = BASE_DIR / "ood_profiles.npz"
OOD_THRESHOLD_PATH = BASE_DIR / "ood_thresholds.json"


# ============================================================
# SETTINGS
# ============================================================

IMG_SIZE = 224
CONFIDENCE_THRESHOLD = 0.40


# ============================================================
# SIMPLE HINGLISH RECOMMENDATIONS
# ============================================================

RECOMMENDATIONS = {

    "Corn_Common_rust": {
        "condition": "Corn mein Common Rust ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Khet mein hawa ka flow achha rakhein.",
            "Zyada nami se bachein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Corn_Northern_Leaf_Blight": {
        "condition": "Corn mein Northern Leaf Blight ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Khet mein plants ke beech proper jagah rakhein.",
            "Purane infected leaves ko khet mein na chhodein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Corn_cercospora_gray_leaf_spot": {
        "condition": "Corn mein Gray Leaf Spot ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Khet mein zyada nami na hone dein.",
            "Purane infected plant parts ko hata dein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Corn_healthy": {
        "condition": "Corn leaf healthy hai.",
        "actions": [
            "Crop ko regularly check karte rahein.",
            "Pani ki sahi matra dein.",
            "Khaad ka sahi use karein.",
            "Keede aur disease ke lakshan check karte rahein."
        ]
    },

    "Potato_Early_blight": {
        "condition": "Potato mein Early Blight ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Patton par zyada pani jama na hone dein.",
            "Crop ko sahi khaad dein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Potato_Late_blight": {
        "condition": "Potato mein Late Blight ke lakshan mile hain.",
        "actions": [
            "Affected leaves aur plants ko hata dein.",
            "Khet mein pani jama na hone dein.",
            "Crop ko regularly check karein.",
            "Healthy planting material ka use karein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Potato_healthy": {
        "condition": "Potato leaf healthy hai.",
        "actions": [
            "Crop ko regularly check karte rahein.",
            "Pani ki sahi matra dein.",
            "Khet mein pani jama na hone dein.",
            "Khaad ka sahi use karein."
        ]
    },

    "Rice_Bacterial_Leaf_Blight": {
        "condition": "Rice mein Bacterial Leaf Blight ke lakshan mile hain.",
        "actions": [
            "Affected plants ko alag karke check karein.",
            "Khet mein bahut zyada pani na rakhein.",
            "Khaad ka sahi balance rakhein.",
            "Infected plant parts ko hata dein.",
            "Expert ki salah se treatment karein."
        ]
    },

    "Rice_Brown_Spot": {
        "condition": "Rice mein Brown Spot ke lakshan mile hain.",
        "actions": [
            "Crop ko regularly check karein.",
            "Crop ko proper nutrition dein.",
            "Khet ko saaf rakhein.",
            "Pani ka sahi management karein.",
            "Disease badhne par expert ki salah lein."
        ]
    },

    "Rice_Healthy": {
        "condition": "Rice leaf healthy hai.",
        "actions": [
            "Crop ko regularly check karte rahein.",
            "Pani ka sahi management karein.",
            "Khaad ka sahi use karein.",
            "Disease aur insects ke lakshan check karte rahein."
        ]
    },

    "Rice_Leaf_Blast": {
        "condition": "Rice mein Leaf Blast ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko regularly check karein.",
            "Bahut zyada nitrogen wali khaad na dein.",
            "Khet mein pani ka sahi level rakhein.",
            "Healthy aur resistant seeds ka use karein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Rice_Leaf_scald": {
        "condition": "Rice mein Leaf Scald ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Khet mein zyada nami na hone dein.",
            "Khaad ka sahi use karein.",
            "Disease badhne par expert ki salah lein."
        ]
    },

    "Rice_Sheath_Blight": {
        "condition": "Rice mein Sheath Blight ke lakshan mile hain.",
        "actions": [
            "Affected plants ko regularly check karein.",
            "Bahut zyada nitrogen wali khaad na dein.",
            "Plants ke beech proper jagah rakhein.",
            "Khet mein zyada nami na hone dein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Rice_Tungro": {
        "condition": "Rice mein Tungro disease ke lakshan mile hain.",
        "actions": [
            "Affected plants ko hata dein.",
            "Disease failane wale insects ko control karein.",
            "Healthy aur certified seeds ka use karein.",
            "Possible ho to resistant variety ka use karein.",
            "Crop ko regularly check karein."
        ]
    },

    "Soyabean_Frog_Leaf_Eye": {
        "condition": "Soyabean mein Frog Eye Leaf Spot ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Khet mein purane infected plant parts na chhodein.",
            "Healthy seeds ka use karein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Soyabean_Mosaic": {
        "condition": "Soyabean mein Mosaic disease ke lakshan mile hain.",
        "actions": [
            "Healthy aur certified seeds ka use karein.",
            "Bahut zyada affected plants ko hata dein.",
            "Disease failane wale insects ko control karein.",
            "Possible ho to resistant variety ka use karein.",
            "Crop ko regularly check karein."
        ]
    },

    "Soyabean_Spectoria_Brown_Spot": {
        "condition": "Soyabean mein Brown Spot ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Khet ko saaf rakhein.",
            "Healthy seeds ka use karein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Soyabean_healthy": {
        "condition": "Soyabean leaf healthy hai.",
        "actions": [
            "Crop ko regularly check karte rahein.",
            "Pani ki sahi matra dein.",
            "Khaad ka sahi use karein.",
            "Insects aur disease ke lakshan check karte rahein."
        ]
    },

    "Sugarcane_Healthy": {
        "condition": "Sugarcane leaf healthy hai.",
        "actions": [
            "Crop ko regularly check karte rahein.",
            "Pani ki sahi matra dein.",
            "Khaad ka sahi use karein.",
            "Disease aur insects ke lakshan check karte rahein."
        ]
    },

    "Sugarcane_RedRot": {
        "condition": "Sugarcane mein Red Rot ke lakshan mile hain.",
        "actions": [
            "Bahut zyada affected plants ko hata dein.",
            "Healthy planting material ka use karein.",
            "Khet ko saaf rakhein.",
            "Khet mein pani jama na hone dein.",
            "Possible ho to resistant variety ka use karein."
        ]
    },

    "Sugarcane_Rust": {
        "condition": "Sugarcane mein Rust disease ke lakshan mile hain.",
        "actions": [
            "Affected leaves ko hata dein.",
            "Crop ko regularly check karein.",
            "Khet ko saaf rakhein.",
            "Crop ko proper khaad dein.",
            "Dawai ka use expert ki salah se karein."
        ]
    },

    "Sugarcane_bacterial_blight": {
        "condition": "Sugarcane mein Bacterial Blight ke lakshan mile hain.",
        "actions": [
            "Affected plants ko hata dein.",
            "Healthy planting material ka use karein.",
            "Khet ko saaf rakhein.",
            "Zyada pani se bachein.",
            "Disease badhne par expert ki salah lein."
        ]
    }
}


# ============================================================
# LOAD MODEL
# ============================================================

print()
print("=" * 70)
print("Loading AgriAssist prediction system...")
print("=" * 70)

model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully.")


# ============================================================
# LOAD CLASS MAPPING
# ============================================================

with open(MAPPING_PATH, "r", encoding="utf-8") as f:
    mapping_data = json.load(f)

class_to_index = mapping_data["class_to_index"]

index_to_class = {
    int(index): class_name
    for class_name, index in class_to_index.items()
}

print(f"Number of classes: {len(index_to_class)}")


# ============================================================
# LOAD OOD DATA
# ============================================================

ood_profiles_data = np.load(OOD_PROFILE_PATH)

with open(OOD_THRESHOLD_PATH, "r", encoding="utf-8") as f:
    ood_thresholds_data = json.load(f)

ood_profiles = {
    int(key): np.asarray(value)
    for key, value in ood_profiles_data.items()
}

ood_thresholds = {
    int(key): float(value)
    for key, value in ood_thresholds_data.items()
}

print("OOD profiles loaded.")
print("OOD thresholds loaded.")


# ============================================================
# FEATURE EXTRACTOR
# ============================================================

feature_layer = None

for layer in reversed(model.layers):

    if layer.__class__.__name__ == "GlobalAveragePooling2D":
        feature_layer = layer
        break

if feature_layer is None:
    raise ValueError(
        "GlobalAveragePooling2D layer not found in model."
    )

feature_model = Model(
    inputs=model.input,
    outputs=feature_layer.output
)

print("Feature extractor ready.")
print("=" * 70)


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

def preprocess_image(image_path):

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(
            f"Image not found:\n{image_path}"
        )

    try:
        image = Image.open(image_path).convert("RGB")

    except Exception as e:
        raise ValueError(
            f"Image open nahi ho saki:\n{e}"
        )

    image = image.resize(
        (IMG_SIZE, IMG_SIZE),
        Image.Resampling.BILINEAR
    )

    image = np.array(
        image,
        dtype=np.float32
    )

    image = image / 255.0

    image = np.expand_dims(
        image,
        axis=0
    )

    return image


# ============================================================
# OOD DISTANCE
# ============================================================

def calculate_feature_distance(
    features,
    class_index
):

    if class_index not in ood_profiles:

        raise ValueError(
            f"OOD profile not found for class {class_index}."
        )

    centroid = ood_profiles[class_index]

    distance = np.linalg.norm(
        features[0] - centroid
    )

    return float(distance)


# ============================================================
# SEVERITY
# ============================================================

def estimate_severity(image_path):

    image = cv2.imread(
        str(image_path)
    )

    if image is None:
        return "MODERATE"

    hsv = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2HSV
    )

    # Green leaf area
    lower_green = np.array(
        [25, 30, 30]
    )

    upper_green = np.array(
        [100, 255, 255]
    )

    leaf_mask = cv2.inRange(
        hsv,
        lower_green,
        upper_green
    )

    # Damaged / non-green area
    lower_damage = np.array(
        [0, 20, 20]
    )

    upper_damage = np.array(
        [180, 255, 220]
    )

    damage_mask = cv2.inRange(
        hsv,
        lower_damage,
        upper_damage
    )

    leaf_pixels = np.count_nonzero(
        leaf_mask
    )

    if leaf_pixels == 0:
        return "MODERATE"

    damage_pixels = np.count_nonzero(
        damage_mask & (~leaf_mask.astype(bool))
    )

    severity_percentage = (
        damage_pixels / leaf_pixels
    ) * 100

    if severity_percentage < 10:
        return "LOW"

    elif severity_percentage < 30:
        return "MODERATE"

    else:
        return "HIGH"


# ============================================================
# GET RECOMMENDATION
# ============================================================

def get_recommendation(predicted_class):

    recommendation = RECOMMENDATIONS.get(
        predicted_class
    )

    if recommendation is None:

        return {
            "condition": "Is disease ke liye advice available nahi hai.",
            "actions": [
                "Crop ko regularly check karein.",
                "Agricultural expert se salah lein."
            ]
        }

    return recommendation


# ============================================================
# MAIN PREDICTION FUNCTION
# ============================================================

def predict_image(image_path):

    image_path = Path(image_path)

    # --------------------------------------------------------
    # IMAGE CHECK
    # --------------------------------------------------------

    if not image_path.exists():

        return {
            "status": "ERROR",
            "disease": None,
            "confidence": None,
            "severity": None,
            "recommendation": [],
            "condition": None,
            "reason": f"Image not found: {image_path}"
        }

    try:

        # ----------------------------------------------------
        # PREPROCESS IMAGE
        # ----------------------------------------------------

        processed_image = preprocess_image(
            image_path
        )

        # ----------------------------------------------------
        # MODEL PREDICTION
        # ----------------------------------------------------

        predictions = model.predict(
            processed_image,
            verbose=0
        )

        probabilities = predictions[0]

        predicted_index = int(
            np.argmax(probabilities)
        )

        confidence = float(
            probabilities[predicted_index]
        )

        predicted_class = index_to_class[
            predicted_index
        ]

        # ----------------------------------------------------
        # FEATURE EXTRACTION
        # ----------------------------------------------------

        features = feature_model.predict(
            processed_image,
            verbose=0
        )

        # ----------------------------------------------------
        # OOD DISTANCE
        # ----------------------------------------------------

        distance = calculate_feature_distance(
            features,
            predicted_index
        )

        allowed_distance = ood_thresholds[
            predicted_index
        ]

        # ----------------------------------------------------
        # CHECKS
        # ----------------------------------------------------

        confidence_pass = (
            confidence >= CONFIDENCE_THRESHOLD
        )

        distance_pass = (
            distance <= allowed_distance
        )

        # ----------------------------------------------------
        # SUPPORTED
        # ----------------------------------------------------

        if confidence_pass and distance_pass:

            severity = estimate_severity(
                image_path
            )

            recommendation = get_recommendation(
                predicted_class
            )

            return {
                "status": "SUPPORTED",
                "disease": predicted_class,
                "confidence": round(
                    confidence * 100,
                    2
                ),
                "severity": severity,
                "recommendation": recommendation["actions"],
                "condition": recommendation["condition"],
                "reason": None
            }

        # ----------------------------------------------------
        # UNKNOWN
        # ----------------------------------------------------

        reasons = []

        if not confidence_pass:

            reasons.append(
                "Confidence bahut kam hai."
            )

        if not distance_pass:

            reasons.append(
                "Image trained classes se match nahi karti."
            )

        return {
            "status": "UNKNOWN",
            "disease": None,
            "confidence": round(
                confidence * 100,
                2
            ),
            "severity": None,
            "recommendation": [],
            "condition": None,
            "reason": reasons
        }

    except Exception as e:

        return {
            "status": "ERROR",
            "disease": None,
            "confidence": None,
            "severity": None,
            "recommendation": [],
            "condition": None,
            "reason": str(e)
        }


# ============================================================
# TERMINAL OUTPUT
# ============================================================

def display_prediction(
    result,
    image_path
):

    print()
    print("=" * 70)
    print("FINAL IMAGE PREDICTION")
    print("=" * 70)

    print(
        f"Image path       : {image_path}"
    )

    print()

    # --------------------------------------------------------
    # ERROR
    # --------------------------------------------------------

    if result["status"] == "ERROR":

        print("STATUS           : ERROR")
        print()
        print("Reason:")
        print(result["reason"])

        print("=" * 70)

        return

    # --------------------------------------------------------
    # UNKNOWN
    # --------------------------------------------------------

    if result["status"] == "UNKNOWN":

        print(
            "FINAL RESULT     : UNKNOWN / NOT SUPPORTED"
        )

        print()

        print(
            f"Model confidence : "
            f"{result['confidence']}%"
        )

        print()
        print("Reason:")

        for reason in result["reason"]:

            print(f"- {reason}")

        print()

        print(
            "Disease          : Not shown"
        )

        print(
            "Severity         : Not shown"
        )

        print(
            "Recommendation   : Not shown"
        )

        print("=" * 70)

        return

    # --------------------------------------------------------
    # SUPPORTED
    # --------------------------------------------------------

    print(
        "FINAL RESULT     : SUPPORTED"
    )

    print()

    print(
        f"Predicted disease: "
        f"{result['disease']}"
    )

    print(
        f"Confidence       : "
        f"{result['confidence']}%"
    )

    print(
        f"Severity         : "
        f"{result['severity']}"
    )

    print()
    print("RECOMMENDATION")
    print("-" * 70)

    print(
        "Condition:"
    )

    print(
        result["condition"]
    )

    print()
    print(
        "Recommended actions:"
    )

    for i, action in enumerate(
        result["recommendation"],
        start=1
    ):

        print(
            f"{i}. {action}"
        )

    print("=" * 70)


# ============================================================
# MANUAL IMAGE INPUT
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("AGRIASSIST IMAGE PREDICTION")
    print("=" * 70)

    print()
    print(
        "Image ka path enter karein."
    )

    print(
        "Exit ke liye q type karein."
    )

    print()

    while True:

        image_path = input(
            "Enter image path (or q to quit): "
        ).strip()

        if image_path.lower() == "q":

            print()
            print(
                "Prediction system closed."
            )

            break

        # Agar path quotes ke andar paste ho
        image_path = (
            image_path
            .strip('"')
            .strip("'")
        )

        if not image_path:

            print(
                "Please image path enter karein."
            )

            continue

        result = predict_image(
            image_path
        )

        display_prediction(
            result,
            image_path
        )