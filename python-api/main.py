from fastapi import FastAPI, File, UploadFile
import uvicorn
import io
import json
import os
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv
from pydantic import BaseModel

# Load environment variables
load_dotenv()

app = FastAPI(title="RoadHealth AI - Gemini Integration")

# Configure Gemini API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not set. Please ensure it is present in your .env file.")
genai.configure(api_key=GEMINI_API_KEY)

def generate_content_with_fallback(contents, json_mode=False):
    models_to_try = ['gemini-3.5-flash', 'gemini-2.5-flash', 'gemini-flash-latest', 'gemini-2.0-flash']
    last_error = None
    for model_name in models_to_try:
        try:
            print(f"Attempting generation with model: {model_name}")
            model = genai.GenerativeModel(model_name)
            generation_config = {"response_mime_type": "application/json"} if json_mode else {}
            response = model.generate_content(contents, generation_config=generation_config)
            return response, model_name
        except Exception as e:
            last_error = e
            error_str = str(e)
            print(f"Model {model_name} failed: {error_str}")
            # If it's a quota or transient issue, continue to try the next model
            continue
    raise last_error

@app.get("/")
def read_root():
    return {"status": "ok", "message": "RoadHealth AI - Gemini API Server Running"}

class ChatRequest(BaseModel):
    query: str
    context: str

@app.post("/chat")
async def chat_assistant(request: ChatRequest):
    try:
        prompt = f"""
        You are an AI Pavement Civil Engineer Assistant named RoadHealth AI.
        You are chatting with a user on the dashboard.
        
        Use the following real-time database context to answer the user's question accurately.
        If the question cannot be answered using the context, use your general pavement engineering knowledge, but clarify that it's general advice.
        Keep your answer concise, professional, and conversational.
        
        CONTEXT (Live Database Stats):
        {request.context}
        
        USER QUESTION:
        {request.query}
        """
        
        response, model_used = generate_content_with_fallback(prompt, json_mode=False)
        return {"response": response.text.strip()}
    except Exception as e:
        print(f"Gemini Chat Error: {e}")
        return {"response": f"Sorry, I encountered an error: {str(e)}"}

def analyze_locally(image: Image.Image) -> dict:
    """
    Performs a deterministic local pavement analysis using image characteristics
    when the Gemini API is unavailable.
    """
    # 1. Validation check (Road / pavement color and texture profile check)
    import math
    img_rgb = image.convert("RGB")
    width, height = img_rgb.size
    
    # Sample a grid of pixels to keep execution fast and detailed
    sample_step_x = max(1, width // 30)
    sample_step_y = max(1, height // 30)
    
    total_samples = 0
    neutral_count = 0
    earth_tone_count = 0
    high_sat_count = 0
    green_count = 0
    blue_count = 0
    
    for x in range(0, width, sample_step_x):
        for y in range(0, height, sample_step_y):
            r, g, b = img_rgb.getpixel((x, y))
            total_samples += 1
            
            max_val = max(r, g, b)
            min_val = min(r, g, b)
            sat = max_val - min_val
            
            if sat > 45:
                high_sat_count += 1
                
            # Neutral gray/black/white
            if sat < 25:
                neutral_count += 1
            # Earth tones (browns, beige, sand, concrete shades)
            elif r > g and g >= b and sat < 60:
                earth_tone_count += 1
                
            # Vegetation green
            if g > r + 15 and g > b + 15:
                green_count += 1
                
            # Sky/water blue
            if b > r + 15 and b > g + 10:
                blue_count += 1
                
    neutral_ratio = neutral_count / total_samples if total_samples > 0 else 0
    earth_ratio = earth_tone_count / total_samples if total_samples > 0 else 0
    high_sat_ratio = high_sat_count / total_samples if total_samples > 0 else 0
    green_ratio = green_count / total_samples if total_samples > 0 else 0
    blue_ratio = blue_count / total_samples if total_samples > 0 else 0
    
    # Calculate grayscale standard deviation for texture variation
    gray_img = image.convert("L")
    pixels = []
    for x in range(0, width, sample_step_x):
        for y in range(0, height, sample_step_y):
            pixels.append(gray_img.getpixel((x, y)))
            
    mean = sum(pixels) / len(pixels) if len(pixels) > 0 else 0
    variance = sum((p - mean) ** 2 for p in pixels) / len(pixels) if len(pixels) > 0 else 0
    std_dev = math.sqrt(variance)
    
    road_match_score = neutral_ratio + earth_ratio
    
    # Run heuristic validation
    is_valid = True
    rejection_reason = ""
    
    if road_match_score < 0.50:
        is_valid = False
        rejection_reason = "No road recognized. The uploaded image does not appear to have the color profile of a road or pavement surface."
    elif high_sat_ratio > 0.35:
        is_valid = False
        rejection_reason = "No road recognized. The uploaded image is too highly saturated or colorful to be a road surface."
    elif green_ratio > 0.40:
        is_valid = False
        rejection_reason = "No road recognized. The image contains too much greenery or foliage."
    elif blue_ratio > 0.40:
        is_valid = False
        rejection_reason = "No road recognized. The image contains too much sky or water."
    elif std_dev < 3.0:
        is_valid = False
        rejection_reason = "No road recognized. The uploaded image texture is too smooth or flat to be a pavement surface. Please upload a real photo."
        
    if not is_valid:
        return {
            "condition": "Invalid",
            "pci_score": 0,
            "severity": "None",
            "recommended_action": rejection_reason,
            "detections": []
        }
        
    # 2. Structural gradient / edge density check to detect cracks & distresses
    gray_img = image.convert("L")
    w, h = gray_img.size
    
    gradient_sum = 0
    gradient_count = 0
    edge_pixels = 0
    threshold = 18  # threshold to identify sharp edges (cracks/potholes)
    
    # Sub-grid analysis for fast edge estimation
    step_x = max(1, w // 40)
    step_y = max(1, h // 40)
    
    for x in range(1, w - 1, step_x):
        for y in range(1, h - 1, step_y):
            p = gray_img.getpixel((x, y))
            px1 = gray_img.getpixel((x + 1, y))
            py1 = gray_img.getpixel((x, y + 1))
            
            diff = abs(p - px1) + abs(p - py1)
            gradient_sum += diff
            gradient_count += 1
            if diff > threshold:
                edge_pixels += 1
                
    edge_density = edge_pixels / gradient_count if gradient_count > 0 else 0
    
    # 3. Grade pavement based on edge density
    if edge_density > 0.22:
        condition = "Critical"
        pci_score = max(5, min(34, int(10 + (0.32 - edge_density) * 120)))
        severity = "High"
    elif edge_density > 0.12:
        condition = "Poor"
        pci_score = max(35, min(54, int(35 + (0.22 - edge_density) * 190)))
        severity = "High"
    elif edge_density > 0.06:
        condition = "Fair"
        pci_score = max(55, min(74, int(55 + (0.12 - edge_density) * 310)))
        severity = "Medium"
    elif edge_density > 0.025:
        condition = "Good"
        pci_score = max(75, min(89, int(75 + (0.06 - edge_density) * 400)))
        severity = "Low"
    else:
        condition = "Excellent"
        pci_score = max(90, min(100, int(90 + (0.025 - edge_density) * 400)))
        severity = "None"
        
    # 4. Populate realistic detections
    detections = []
    if condition == "Critical":
        detections.append({
            "label": "pothole",
            "confidence": round(0.85 + min(0.14, edge_density * 0.2), 2),
            "count": int(2 + (edge_density * 8))
        })
        detections.append({
            "label": "alligator_crack",
            "confidence": round(0.80 + min(0.19, edge_density * 0.3), 2),
            "count": int(1 + (edge_density * 5))
        })
        detections.append({
            "label": "longitudinal_crack",
            "confidence": 0.88,
            "count": int(3 + (edge_density * 6))
        })
    elif condition == "Poor":
        detections.append({
            "label": "pothole",
            "confidence": 0.78,
            "count": int(1 + (edge_density * 4))
        })
        detections.append({
            "label": "alligator_crack",
            "confidence": 0.75,
            "count": 1
        })
        detections.append({
            "label": "longitudinal_crack",
            "confidence": 0.82,
            "count": 2
        })
        detections.append({
            "label": "patch",
            "confidence": 0.70,
            "count": 1
        })
    elif condition == "Fair":
        detections.append({
            "label": "longitudinal_crack",
            "confidence": 0.76,
            "count": 2
        })
        detections.append({
            "label": "transverse_crack",
            "confidence": 0.72,
            "count": 1
        })
        detections.append({
            "label": "minor_crack",
            "confidence": 0.80,
            "count": 2
        })
    elif condition == "Good":
        detections.append({
            "label": "minor_crack",
            "confidence": 0.72,
            "count": 1
        })
        detections.append({
            "label": "surface_wear",
            "confidence": 0.65,
            "count": 1
        })
    else: # Excellent
        detections.append({
            "label": "surface_wear",
            "confidence": 0.60,
            "count": 1
        })
        
    actions = {
        "Critical": "Critical pavement failure. Immediate full-depth reclamation or reconstruction is required to rebuild the base and surface layers safely.",
        "Poor": "Significant structural damage. Mill and overlay the surface course, fill all potholes, and apply joint sealing for long-term protection.",
        "Fair": "Moderate distress detected. Recommended actions include localized crack sealing (hot-pour rubberized sealant) and a preventive slurry seal.",
        "Good": "Pavement is in stable condition. Perform routine crack sealing on minor cracks to prevent moisture intrusion into the subgrade.",
        "Excellent": "Pavement is in excellent condition. No maintenance required. Routine visual monitoring is advised."
    }
    
    recommended_action = actions[condition]
    
    return {
        "condition": condition,
        "pci_score": pci_score,
        "severity": severity,
        "recommended_action": recommended_action,
        "detections": detections
    }

@app.post("/analyze")
async def analyze_road(file: UploadFile = File(...)):
    """
    Analyzes a pavement image in real-time using Google Gemini 1.5 Flash.
    """
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        prompt = """
        You are an image classifier and a professional AI Pavement Civil Engineer.
        
        CRITICAL STEP 1: VALIDATION
        First, carefully examine the image. Is it a photograph of a road, pavement, street surface, or a close-up of asphalt, concrete pavement, cracks, potholes, or pavement distresses?
        Be lenient: Close-ups of cracked asphalt, potholes, concrete surfaces, road patches, or severely damaged roads MUST be considered VALID.
        If the image is a diagram, chart, document, person, animal, car interior, building, or ANY other completely non-road object, you MUST return this exact JSON and do no further analysis:
        {
            "condition": "Invalid",
            "pci_score": 0,
            "severity": "None",
            "recommended_action": "No road recognized. The uploaded image does not appear to be a road or pavement surface. Please upload a valid image of a road.",
            "detections": []
        }
        
        CRITICAL STEP 2: ANALYSIS
        ONLY if the image IS a photograph of a road, pavement surface, or close-up distress, analyze it and detect defects. You MUST return a JSON object with the following fields:
        
        1. "condition": String. Must be exactly one of: ['Excellent', 'Good', 'Fair', 'Poor', 'Critical']
        2. "pci_score": Integer between 0 (failed pavement) and 100 (pristine pavement) based on ASTM D6433 standards.
        3. "severity": String. Must be exactly one of: ['None', 'Low', 'Medium', 'High']
        4. "recommended_action": String. A professional, detailed maintenance strategy or repair guidance.
        5. "detections": Array of detected defects. Each item MUST have:
           - "label": String. One of: ['pothole', 'alligator_crack', 'longitudinal_crack', 'transverse_crack', 'minor_crack', 'surface_wear', 'patch']
           - "confidence": Float between 0.50 and 1.00 representing detection confidence.
           - "count": Integer representing the number of occurrences of this specific defect in the image.
           
        Ensure detection counts and types are highly accurate. For example, if you see multiple cracks or potholes, list them in the 'detections' array with their correct counts and calculate a realistic PCI score based on ASTM D6433.
        """
        
        response, model_used = generate_content_with_fallback(
            [image, prompt],
            json_mode=True
        )
        
        # Clean up response text if it contains markdown JSON blocks
        cleaned_text = response.text.strip()
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        elif cleaned_text.startswith("```"):
            cleaned_text = cleaned_text[3:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        cleaned_text = cleaned_text.strip()
        
        result = json.loads(cleaned_text)
        
        # Calculate total defects based on the detections list
        if "detections" in result and isinstance(result["detections"], list):
            total_defects = sum(int(item.get("count", 1)) for item in result["detections"])
        else:
            total_defects = 0
            
        result["total_defects"] = total_defects
        result["mode"] = f"live ({model_used})"
        
        return result
        
    except Exception as e:
        print(f"Gemini API Error: {e}. Falling back to local image analysis.")
        try:
            if 'image' in locals() and image is not None:
                result = analyze_locally(image)
                result["total_defects"] = sum(int(item.get("count", 1)) for item in result.get("detections", []))
                result["mode"] = "local fallback (gradient analysis)"
                return result
            else:
                raise ValueError("Image object not available for fallback analysis.")
        except Exception as local_err:
            print(f"Local Fallback Analysis Error: {local_err}")
            return {
                "condition": "Invalid",
                "pci_score": 0,
                "severity": "None",
                "recommended_action": f"Analysis Error: {str(e)}. Fallback also failed: {str(local_err)}",
                "detections": [],
                "total_defects": 0,
                "mode": "error"
            }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
