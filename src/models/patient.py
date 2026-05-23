from datetime import date
from typing import List
from pydantic import BaseModel, field_validator


class PatientRecord(BaseModel):
    """患者出院记录数据模型"""
    patient_id: str
    admission_date: date
    discharge_date: date
    diagnosis_codes: List[str]
    total_amount: float
    drg_code: str

    @field_validator("total_amount")
    @classmethod
    def amount_must_be_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("金额必须非负")
        return v

    @field_validator("diagnosis_codes")
    @classmethod
    def diagnosis_codes_not_empty(cls, v: List[str]) -> List[str]:
        if not v:
            raise ValueError("诊断代码列表不能为空")
        return v

    @field_validator("discharge_date")
    @classmethod
    def discharge_after_admission(cls, v: date, info) -> date:
        admission = info.data.get("admission_date")
        if admission and v < admission:
            raise ValueError("出院日期不能早于入院日期")
        return v