## SmartLoad Optimization API

Python FastAPI implementation of the **Optimal Truck Load Planner**

### Tech stack

- **Language**: Python 3.11
- **Framework**: FastAPI
- **Server**: Uvicorn
- **Container**: Docker, `docker-compose`

---
## How to run

### 1. Build and run with Docker Compose

From the project root (`smartload-optimization-api/`):

```bash
cd smartload-optimization-api
docker-compose up --build
```

This will:

- Build the Docker image
- Start the FastAPI service on port **8080**

Once started, the API will be available at:

- `http://localhost:8080`

---

## API

### Endpoint

- **POST** `/api/v1/load-optimizer/optimize`

### Request body

```json
{
  "truck": {
    "id": "truck-123",
    "max_weight_lbs": 44000,
    "max_volume_cuft": 3000
  },
  "orders": [
    {
      "id": "ord-001",
      "payout_cents": 250000,
      "weight_lbs": 18000,
      "volume_cuft": 1200,
      "origin": "Los Angeles, CA",
      "destination": "Dallas, TX",
      "pickup_date": "2025-12-05",
      "delivery_date": "2025-12-09",
      "is_hazmat": false
    }
  ]
}
```

### Response body (example)

```json
{
  "truck_id": "truck-123",
  "selected_order_ids": ["ord-001", "ord-002"],
  "total_payout_cents": 430000,
  "total_weight_lbs": 30000,
  "total_volume_cuft": 2100,
  "utilization_weight_percent": 68.18,
  "utilization_volume_percent": 70.0
}
```
