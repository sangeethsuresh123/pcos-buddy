from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from typing import Union

from backend.auth.deps import get_current_user
from backend.ml.predictor import get_predictor
from backend.ml.home_predictor import get_home_predictor

router = APIRouter(prefix="/api/ml", tags=["ml"])

BLOOD_GROUP_MAP = {
    "A+": 11, "A-": 12, "B+": 13, "B-": 14,
    "O+": 15, "O-": 16, "AB+": 17, "AB-": 18,
    "a+": 11, "a-": 12, "b+": 13, "b-": 14,
    "o+": 15, "o-": 16, "ab+": 17, "ab-": 18,
}

CYCLE_RI_MAP = {
    "Regular": 2, "Irregular": 4, "Unknown": 5,
    "regular": 2, "irregular": 4, "unknown": 5,
}


def _convert_blood_group(value: Union[str, int, float]) -> int:
    if isinstance(value, str):
        key = value.strip()
        if key in BLOOD_GROUP_MAP:
            return BLOOD_GROUP_MAP[key]
        # Try numeric string
        try:
            return int(key)
        except ValueError:
            raise ValueError(f"Invalid blood group: '{key}'. Valid options: {list(BLOOD_GROUP_MAP.keys())[:8]} or numeric code 11-18")
    return int(value)


def _convert_cycle_ri(value: Union[str, int, float]) -> int:
    if isinstance(value, str):
        key = value.strip()
        if key in CYCLE_RI_MAP:
            return CYCLE_RI_MAP[key]
        # Try numeric string
        try:
            return int(key)
        except ValueError:
            raise ValueError(f"Invalid cycle regularity: '{key}'. Valid options: {list(CYCLE_RI_MAP.keys())[:3]} or numeric code 2/4/5")
    return int(value)


_PREDICTION_RANGES = {
    "Age (yrs)": (10, 60),
    "Blood Group": (1, 20),
    "Pulse rate(bpm)": (40, 150),
    "Hb(g/dl)": (5, 20),
    "Cycle(R/I)": (0, 5),
    "Cycle length(days)": (1, 120),
    "Marraige Status (Yrs)": (0, 40),
    "I   beta-HCG(mIU/mL)": (0, 1000),
    "II    beta-HCG(mIU/mL)": (0, 1000),
    "FSH(mIU/mL)": (0, 50),
    "Waist:Hip Ratio": (0.5, 1.5),
    "TSH (mIU/L)": (0, 50),
    "PRL(ng/mL)": (0, 150),
    "Vit D3 (ng/mL)": (0, 100),
    "PRG(ng/mL)": (0, 60),
    "RBS(mg/dl)": (30, 400),
    "Weight gain(Y/N)": (0, 1),
    "hair growth(Y/N)": (0, 1),
    "Skin darkening (Y/N)": (0, 1),
    "Hair loss(Y/N)": (0, 1),
    "Reg.Exercise(Y/N)": (0, 1),
    "Follicle No. (L)": (0, 50),
    "Follicle No. (R)": (0, 50),
}


def _feature_field(*, alias: str, ge: float, le: float, required: bool = True):
    if required:
        return Field(..., alias=alias, ge=ge, le=le)
    return Field(0, alias=alias, ge=ge, le=le)


class PredictionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    age: float = _feature_field(alias="Age (yrs)", ge=10, le=60)
    blood_group: Union[str, float] = Field(..., alias="Blood Group")
    pulse_rate: float = _feature_field(alias="Pulse rate(bpm)", ge=40, le=150)
    hb: float = _feature_field(alias="Hb(g/dl)", ge=5, le=20)
    cycle_ri: Union[str, float] = Field(..., alias="Cycle(R/I)")
    cycle_length: float = _feature_field(alias="Cycle length(days)", ge=1, le=120)
    marriage_status: float = _feature_field(alias="Marraige Status (Yrs)", ge=0, le=40)
    i_beta_hcg: float = _feature_field(alias="I   beta-HCG(mIU/mL)", ge=0, le=1000)
    ii_beta_hcg: float = _feature_field(alias="II    beta-HCG(mIU/mL)", ge=0, le=1000)
    fsh: float = _feature_field(alias="FSH(mIU/mL)", ge=0, le=50)
    waist_hip_ratio: float = _feature_field(alias="Waist:Hip Ratio", ge=0.5, le=1.5)
    tsh: float = _feature_field(alias="TSH (mIU/L)", ge=0, le=50)
    prl: float = _feature_field(alias="PRL(ng/mL)", ge=0, le=150)
    vit_d3: float = _feature_field(alias="Vit D3 (ng/mL)", ge=0, le=100)
    prg: float = _feature_field(alias="PRG(ng/mL)", ge=0, le=60)
    rbs: float = _feature_field(alias="RBS(mg/dl)", ge=30, le=400)
    weight_gain: float = _feature_field(alias="Weight gain(Y/N)", ge=0, le=1, required=False)
    hair_growth: float = _feature_field(alias="hair growth(Y/N)", ge=0, le=1, required=False)
    skin_darkening: float = _feature_field(alias="Skin darkening (Y/N)", ge=0, le=1, required=False)
    hair_loss: float = _feature_field(alias="Hair loss(Y/N)", ge=0, le=1, required=False)
    reg_exercise: float = _feature_field(alias="Reg.Exercise(Y/N)", ge=0, le=1, required=False)
    follicle_no_l: float = _feature_field(alias="Follicle No. (L)", ge=0, le=50)
    follicle_no_r: float = _feature_field(alias="Follicle No. (R)", ge=0, le=50)


class PredictionResponse(BaseModel):
    prediction: int
    diagnosis: str
    probability_pcos: float
    probability_no_pcos: float
    risk_level: str
    recommendations: list[str]
    model_type: str


class TrainResponse(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    n_training_samples: int
    n_test_samples: int


class HomePredictionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    age: float = Field(..., alias="age", ge=10, le=60)
    weight_kg: float = Field(..., alias="weight_kg", ge=30, le=150)
    height_cm: float = Field(..., alias="height_cm", ge=120, le=200)
    blood_group: Union[str, float] = Field(..., alias="blood_group")
    period_freq_months: float = Field(..., alias="period_freq_months", ge=1, le=6)
    weight_gain: float = Field(..., alias="weight_gain", ge=0, le=1)
    hair_growth: float = Field(..., alias="hair_growth", ge=0, le=1)
    skin_darkening: float = Field(..., alias="skin_darkening", ge=0, le=1)
    hair_loss: float = Field(..., alias="hair_loss", ge=0, le=1)
    acne: float = Field(..., alias="acne", ge=0, le=1)
    fast_food: float = Field(..., alias="fast_food", ge=0, le=1)
    exercise: float = Field(..., alias="exercise", ge=0, le=1)
    mood_swings: float = Field(..., alias="mood_swings", ge=0, le=1)
    periods_regular: float = Field(..., alias="periods_regular", ge=0, le=1)
    period_length_days: float = Field(..., alias="period_length_days", ge=1, le=30)


@router.post("/predict-home", response_model=PredictionResponse)
async def predict_home_pcos(
    request: HomePredictionRequest,
    user: dict = Depends(get_current_user),
):
    """Predict PCOS using home-based questionnaire model.
    
    This model uses patient-reported symptoms and basic demographics
    (15 features) instead of clinical lab values.
    """
    predictor = get_home_predictor()
    if not predictor.is_loaded:
        raise HTTPException(
            status_code=400,
            detail="Home model not trained. Run 'python train_home_model.py' first.",
        )

    features = request.model_dump(by_alias=True)
    # Convert blood_group if string
    if isinstance(features.get("blood_group"), str):
        features["blood_group"] = _convert_blood_group(features["blood_group"])
    result = predictor.predict(features)
    return PredictionResponse(**result)


@router.post("/predict", response_model=PredictionResponse)
async def predict_pcos(
    request: PredictionRequest,
    user: dict = Depends(get_current_user),
    use_symptoms: bool = True,
):
    predictor = get_predictor()
    if not predictor.is_loaded:
        raise HTTPException(
            status_code=400,
            detail="Model not trained. Run 'python train_model.py' first.",
        )

    features = request.model_dump(by_alias=True)
    features["Blood Group"] = _convert_blood_group(features["Blood Group"])
    features["Cycle(R/I)"] = _convert_cycle_ri(features["Cycle(R/I)"])
    if use_symptoms:
        features = predictor.enrich_from_symptoms(user["id"], features)
    result = predictor.predict(features)
    return PredictionResponse(**result)


@router.post("/train", response_model=TrainResponse)
async def train_model():
    predictor = get_predictor()
    try:
        results = predictor.train()
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return TrainResponse(
        accuracy=results["accuracy"],
        precision=results["precision"],
        recall=results["recall"],
        f1_score=results["f1_score"],
        roc_auc=results["roc_auc"],
        n_training_samples=results["n_training_samples"],
        n_test_samples=results["n_test_samples"],
    )