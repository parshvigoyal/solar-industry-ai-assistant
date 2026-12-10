import requests

PVGIS_URL = "https://re.jrc.ec.europa.eu/api/v5_2/PVcalc"


def get_pvgis_yield(lat, lon, system_loss=14.0, timeout=20):
    """
    Annual PV output for 1 kWp at this location, from PVGIS (EU JRC).

    PVGIS picks the best radiation database for the location and the optimal
    tilt and azimuth, and accounts for temperature, angle-of-incidence and
    system losses. Returns None if the service cannot be reached.

    Returns:
        dict with
            specific_yield  kWh per kWp per year
            monthly_kwh     list of 12 monthly kWh values for 1 kWp
            tilt, azimuth   optimal angles in degrees (azimuth 0 = south)
            database        radiation database PVGIS used
    """
    params = {
        "lat": lat,
        "lon": lon,
        "peakpower": 1,
        "loss": system_loss,
        "optimalangles": 1,
        "outputformat": "json",
    }
    try:
        r = requests.get(PVGIS_URL, params=params, timeout=timeout)
        r.raise_for_status()
        data = r.json()
        fixed = data["outputs"]["totals"]["fixed"]
        monthly = [m["E_m"] for m in data["outputs"]["monthly"]["fixed"]]
        mount = data["inputs"]["mounting_system"]["fixed"]
        return {
            "specific_yield": float(fixed["E_y"]),
            "monthly_kwh": monthly,
            "tilt": mount["slope"]["value"],
            "azimuth": mount["azimuth"]["value"],
            "database": data["inputs"]["meteo_data"]["radiation_db"],
        }
    except (requests.RequestException, KeyError, ValueError) as e:
        print(f"PVGIS error: {e}")
        return None


def get_pvgis_irradiance(lat, lon):
    """Backward-compatible: annual kWh per kWp, or None."""
    result = get_pvgis_yield(lat, lon)
    return result["specific_yield"] if result else None
