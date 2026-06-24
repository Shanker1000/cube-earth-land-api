"""
Cube Earth Land Intelligence API
Combines OSi Cadastral parcels with satellite land use data
"""
from fastapi import FastAPI, HTTPException, Query
from app.tailte import get_parcel_by_location, get_parcels_by_county

app = FastAPI(
    title="Cube Earth Land Intelligence API",
    description="Irish land parcel data combined with satellite land use verification",
    version="1.0.0"
)

@app.get("/")
def root():
    return {
        "name": "Cube Earth Land Intelligence API",
        "version": "1.0.0",
        "endpoints": [
            "/land/parcel?lat=&lng=",
            "/land/county?county=",
            "/health"
        ]
    }

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/land/parcel")
def get_parcel(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude")
):
    """
    Get land parcel information for a lat/lng location.
    Returns cadastral boundary, area, and county.
    """
    if not (51.0 < lat < 55.5 and -10.5 < lng < -5.5):
        raise HTTPException(status_code=400, detail="Coordinates must be within Ireland")

    parcel = get_parcel_by_location(lat, lng)
    if not parcel:
        raise HTTPException(status_code=404, detail="No cadastral parcel found at this location")

    return {
        "status": "success",
        "location": {"lat": lat, "lng": lng},
        "parcel": parcel
    }

@app.get("/land/county")
def get_county_parcels(
    county: str = Query(..., description="County name e.g. Carlow"),
    limit: int = Query(10, le=100)
):
    """Get cadastral parcels for a county."""
    parcels = get_parcels_by_county(county.title(), limit=limit)
    if not parcels:
        raise HTTPException(status_code=404, detail=f"No parcels found for county: {county}")

    return {
        "status": "success",
        "county": county.title(),
        "count": len(parcels),
        "parcels": [
            {
                "sp_id": p['attributes']['SP_ID'],
                "area_ha": round((p['attributes']['Shape__Area'] or 0)/10000, 4)
            }
            for p in parcels
        ]
    }
