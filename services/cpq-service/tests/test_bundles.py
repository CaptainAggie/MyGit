from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_and_get_bundle():
    payload = {
        "sku": "BUNDLE-001",
        "name": "Starter Bundle",
        "description": "Contains product A and B",
        "base_price": 150.0,
        "owner_isv_id": 1,
        "visibility": "all",
        "composition": [
            {"product_id": 1, "quantity": 1},
            {"product_id": 2, "quantity": 2}
        ]
    }
    # create bundle (no real auth in scaffold)
    r = client.post("/api/v1/product-bundles", json=payload)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["sku"] == "BUNDLE-001"
    bundle_id = data["id"]

    # Attempt to patch composition should be rejected
    r2 = client.patch(f"/api/v1/product-bundles/{bundle_id}", json={"composition": []})
    assert r2.status_code == 400

    # Update metadata should succeed
    r3 = client.patch(f"/api/v1/product-bundles/{bundle_id}", json={"name": "Starter Bundle V2"})
    assert r3.status_code == 200
    assert r3.json()["name"] == "Starter Bundle V2"
