"""ROI a 3 años de convertir la flota de DistriRápido de diésel a GNV (RES-01).

Uso (desde backend/):  python -m scripts.roi_gnv

Datos del caso: 15 camionetas, 3,5 t de CO₂ al mes, diésel a S/ 17,50 el galón, GNV a S/ 12,50 el m³ y conversión de
S/ 5 000 por vehículo. Los kilómetros recorridos se deducen del CO₂ mensual con el factor del diésel que usa el motor.
Los rendimientos (km/L y km/m³) son supuestos que se deben validar con el taller de conversión.
"""

import json

from app.optimization.emisiones import FACTOR_KG_CO2_POR_UNIDAD, LITROS_POR_GALON

VEHICULOS = 15
CO2_MENSUAL_KG = 3500
PRECIO_DIESEL_GALON = 17.50
PRECIO_GNV_M3 = 12.50
COSTO_CONVERSION = 5000
ANIOS = 3
RENDIMIENTO_DIESEL_KM_L = 9.0  # el mismo que la camioneta diésel del seed
RENDIMIENTOS_GNV_KM_M3 = (7.5, 12.0)  # escenario conservador y escenario favorable


def escenario(km_anio: float, rendimiento_gnv: float, precio_gnv: float) -> dict:
    costo_km_diesel = PRECIO_DIESEL_GALON / LITROS_POR_GALON / RENDIMIENTO_DIESEL_KM_L
    costo_km_gnv = precio_gnv / rendimiento_gnv
    ahorro_anual = (costo_km_diesel - costo_km_gnv) * km_anio
    inversion = COSTO_CONVERSION * VEHICULOS
    beneficio = ahorro_anual * ANIOS
    co2_diesel = km_anio * FACTOR_KG_CO2_POR_UNIDAD["DIESEL"] / RENDIMIENTO_DIESEL_KM_L
    co2_gnv = km_anio * FACTOR_KG_CO2_POR_UNIDAD["GNV"] / rendimiento_gnv
    return {
        "rendimiento_gnv_km_m3": rendimiento_gnv,
        "precio_gnv_m3": precio_gnv,
        "costo_km_diesel": round(costo_km_diesel, 4),
        "costo_km_gnv": round(costo_km_gnv, 4),
        "ahorro_anual_flota": round(ahorro_anual, 2),
        "inversion": inversion,
        "beneficio_neto_3_anios": round(beneficio - inversion, 2),
        "roi_3_anios_pct": round((beneficio - inversion) / inversion * 100, 1),
        "recuperacion_anios": round(inversion / ahorro_anual, 2) if ahorro_anual > 0 else None,
        "precio_equilibrio_m3": round(costo_km_diesel * rendimiento_gnv - COSTO_CONVERSION * VEHICULOS
                                      / ANIOS / km_anio * rendimiento_gnv, 2),
        "co2_evitado_t_anio": round((co2_diesel - co2_gnv) / 1000, 2),
    }


def main() -> None:
    km_mes = CO2_MENSUAL_KG / (FACTOR_KG_CO2_POR_UNIDAD["DIESEL"] / RENDIMIENTO_DIESEL_KM_L)
    km_anio = km_mes * 12
    resultado = {
        "km_mes_flota": round(km_mes, 1),
        "km_mes_por_vehiculo": round(km_mes / VEHICULOS, 1),
        "escenarios": [escenario(km_anio, r, p) for r in RENDIMIENTOS_GNV_KM_M3 for p in (PRECIO_GNV_M3, 4.0, 2.0)],
    }
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
