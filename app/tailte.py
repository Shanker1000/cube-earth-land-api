"""
OSi Cadastral Parcels API client
Data: Tailte Éireann / OSi via ArcGIS REST
Free, open, server-accessible
"""
import requests

CADASTRAL_URL = "https://services-eu1.arcgis.com/FH5XCsx8rYXqnjF5/arcgis/rest/services/Cadastral_Parcels_Leasehold/FeatureServer/13/query"

def get_parcel_by_location(lat: float, lng: float) -> dict:
    """Find cadastral parcel at a lat/lng point."""
    r = requests.get(CADASTRAL_URL, params={
        "geometry": f"{lng},{lat}",
        "geometryType": "esriGeometryPoint",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "*",
        "outSR": "4326",
        "f": "json",
        "resultRecordCount": 1
    }, timeout=15)
    r.raise_for_status()
    features = r.json().get('features', [])
    if not features:
        return None
    f = features[0]
    attrs = f['attributes']
    geom = f['geometry']
    ring = geom['rings'][0]
    centroid_lng = sum(c[0] for c in ring) / len(ring)
    centroid_lat = sum(c[1] for c in ring) / len(ring)
    return {
        'sp_id': attrs['SP_ID'],
        'county': attrs['COUNTY_NAM'],
        'area_ha': round((attrs['Shape__Area'] or 0) / 10000, 4),
        'perimeter_m': round(attrs['Shape__Length'] or 0, 1),
        'centroid': {'lat': round(centroid_lat, 6), 'lng': round(centroid_lng, 6)},
        'boundary': ring
    }

def get_parcels_by_county(county: str, limit: int = 100) -> list:
    """Get parcels for a county."""
    r = requests.get(CADASTRAL_URL, params={
        "where": f"COUNTY_NAM='{county}'",
        "outFields": "SP_ID,COUNTY_NAM,Shape__Area,Shape__Length",
        "outSR": "4326",
        "f": "json",
        "resultRecordCount": limit
    }, timeout=15)
    r.raise_for_status()
    return r.json().get('features', [])

if __name__ == '__main__':
    print("Testing OSi Cadastral API...\n")

    # Test 1: by location
    result = get_parcel_by_location(52.84088, -6.93941)
    if result:
        print(f"Parcel found:")
        print(f"  SP_ID:    {result['sp_id']}")
        print(f"  County:   {result['county']}")
        print(f"  Area:     {result['area_ha']} ha")
        print(f"  Perimeter:{result['perimeter_m']} m")
        print(f"  Centroid: {result['centroid']}")
    else:
        print("No parcel found")

    # Test 2: by county
    parcels = get_parcels_by_county('Carlow', limit=5)
    print(f"\nCarlow parcels sample: {len(parcels)}")
    for p in parcels:
        a = p['attributes']
        print(f"  SP_ID={a['SP_ID']} Area={round((a['Shape__Area'] or 0)/10000,2)}ha")
