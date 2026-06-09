from pydantic import BaseModel, field_validator
from datetime import date
from typing import Optional

class ScrapeRequest(BaseModel):
    komoditas: str
    jenis_pasar: str
    provinsi: str
    kabupaten_kota: str
    kabupaten_kota_index: Optional[int] = None
    periode: str
    jenis_info: str
    tanggal: date  # Otomatis divalidasi sebagai format tanggal yang valid

    @field_validator('tanggal')
    @classmethod
    def tanggal_tidak_boleh_masa_depan(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Tanggal tidak boleh di masa depan.")
        return v

