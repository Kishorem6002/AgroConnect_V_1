from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from nlp_pipeline import translate_to_english
import pandas as pd
import joblib
import uvicorn
from typing import Optional, List, Dict
from database import save_prediction_to_db

app = FastAPI(title="Crop Yield Prediction API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

try:
    model = joblib.load('multi_output_crop_model.pkl')
    print("✅ Model loaded successfully")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    model = None

class PredictionRequest(BaseModel):
    crop: str
    soil_type: str
    season: str
    irrigation_type: str
    field_size: float
    investment: Optional[float] = 0.0

def calculate_risk_level(profit, cost):
    if profit > cost * 0.3:
        return "Low"
    elif profit > 0:
        return "Medium"
    return "High"

@app.get("/")
async def serve_frontend():
    """Serve the main HTML page"""
    return FileResponse("crop_page.html")

@app.post("/predict")
async def predict_yield(request: PredictionRequest):
    try:
        if model is None:
            raise HTTPException(status_code=500, detail="Model not loaded")

        crop = translate_to_english(request.crop).lower().strip()
        soil = translate_to_english(request.soil_type).lower().strip()
        season = translate_to_english(request.season).lower().strip()
        irrigation = translate_to_english(request.irrigation_type).lower().strip()

        input_df = pd.DataFrame([{
            'Crop': crop,
            'SoilType': soil,
            'Season': season,
            'IrrigationType': irrigation,
            'FieldSize': request.field_size
        }])

        prediction = model.predict(input_df)[0]
        expected_yield, market_price, estimated_revenue = prediction

        total_quintals = expected_yield * 10
        yield_per_acre = expected_yield / request.field_size if request.field_size > 0 else 0
        
        cost_per_acre = 30000
        total_cost = cost_per_acre * request.field_size
        profit = estimated_revenue - total_cost
        profit_margin = (profit / estimated_revenue * 100) if estimated_revenue > 0 else 0
        
        risk_level = calculate_risk_level(profit, total_cost)

        result = {
            "success": True,
            "crop": crop.title(),
            "field_size_acres": request.field_size,
            "season": season.title(),
            "soil_type": soil.title(),
            "irrigation_type": irrigation.title(),
            "predictions": {
                "expected_yield_tons": round(expected_yield, 2),
                "yield_per_acre_tons": round(yield_per_acre, 2),
                "total_quintals": round(total_quintals, 1)
            },
            "market_analysis": {
                "current_price_per_quintal": round(market_price, 0),
                "estimated_revenue": round(estimated_revenue, 0),
                "estimated_cost": round(total_cost, 0),
                "estimated_profit": round(profit, 0),
                "profit_margin_percent": round(profit_margin, 1)
            },
            "risk_assessment": {
                "risk_level": risk_level,
                "factors": {
                    "soil_suitability": "100%",
                    "irrigation_efficiency": "100%",
                    "seasonal_factor": "Good"
                }
            },
            "recommendations": [
                f"Optimal planting time for {crop} in {season} season",
                f"Monitor market prices - current rate: ₹{market_price:.0f}/quintal"
            ],
            "confidence_score": 85.0
        }

        try:
            save_prediction_to_db(result)
        except:
            pass

        return result

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

if __name__ == '__main__':
    uvicorn.run("app:app", host="0.0.0.0", port=8002, reload=True)
