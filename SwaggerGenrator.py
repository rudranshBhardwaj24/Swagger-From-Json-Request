import json
import yaml
import re
from typing import Any, Dict

def infer_type(value: Any) -> Dict[str, Any]:
    """Infer OpenAPI type from a Python value."""
    if isinstance(value, bool):
        return {"type": "boolean"}
    elif isinstance(value, int):
        return {"type": "integer"}
    elif isinstance(value, float):
        return {"type": "number"}
    elif isinstance(value, str):
        return {"type": "string"}
    elif isinstance(value, list):
        if len(value) > 0:
            return {
                "type": "array",
                "items": infer_type(value[0])
            }
        return {"type": "array", "items": {}}
    elif isinstance(value, dict):
        return {
            "type": "object",
            "properties": {k: infer_type(v) for k, v in value.items()}
        }
    elif value is None:
        return {"type": "string", "nullable": True}
    return {"type": "string"}

def extract_parameters(endpoint: str) -> list:
    """Extract path parameters like /api/{userId}/orders"""
    params = re.findall(r"{(.*?)}", endpoint)
    return [
        {
            "name": p,
            "in": "path",
            "required": True,
            "schema": {"type": "string"},
            "description": f"Path parameter: {p}"
        }
        for p in params
    ]

def json_to_swagger(
    json_data: str,
    endpoint: str = "/api/resource",
    method: str = "post",
    title: str = "API Documentation",
    version: str = "1.0.0",
    description: str = "Auto-generated API documentation",
    output_file: str = "swagger.yaml",
    include_response_schema: bool = True
) -> str:
    """Generate enhanced Swagger/OpenAPI YAML from JSON request data."""
    try:
        request_body = json.loads(json_data)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {e}")

    schema = infer_type(request_body)

    tag = endpoint.strip("/").split("/")[1] if "/" in endpoint else "General"
    operation_id = f"{method.lower()}_{endpoint.strip('/').replace('/', '_')}"

    parameters = extract_parameters(endpoint)

    responses = {
        "200": {
            "description": "Successful operation",
            "content": {
                "application/json": {
                    "schema": schema if include_response_schema else {"type": "object"},
                    "example": request_body
                }
            }
        },
        "400": {"description": "Bad request"},
        "401": {"description": "Unauthorized"},
        "404": {"description": "Not found"},
        "500": {"description": "Internal server error"}
    }

    swagger = {
        "openapi": "3.0.3",
        "info": {
            "title": title,
            "version": version,
            "description": description,
            "contact": {
                "name": "API Support",
                "email": "support@example.com"
            },
            "license": {
                "name": "Apache 2.0",
                "url": "https://www.apache.org/licenses/LICENSE-2.0.html"
            }
        },
        "servers": [
            {"url": "https://api.example.com", "description": "Production server"},
            {"url": "https://staging-api.example.com", "description": "Staging server"}
        ],
        "paths": {
            endpoint: {
                method.lower(): {
                    "tags": [tag.capitalize()],
                    "summary": f"{method.upper()} {endpoint}",
                    "operationId": operation_id,
                    "parameters": parameters,
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": schema,
                                "example": request_body
                            }
                        }
                    },
                    "responses": responses
                }
            }
        },
        "components": {
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT"
                }
            }
        },
        "security": [{"bearerAuth": []}]
    }

    yaml_content = yaml.dump(swagger, sort_keys=False, default_flow_style=False)

    with open(output_file, "w") as f:
        f.write(yaml_content)
    print(f"✅ Swagger YAML saved to: {output_file}")

    return yaml_content


# Example usage
if __name__ == "__main__":
    sample_json = '''{
  "orderId": "ORD-2025-000987",
  "customer": {
    "customerId": 98231,
    "name": "Rudransh Bhardwaj",
    "email": "rudransh.b@example.com",
    "phone": "+91-9876543210",
    "isPrimeMember": true,
    "loyaltyPoints": 1200,
    "addresses": [
      {
        "type": "billing",
        "street": "14, 2nd Main Road",
        "city": "Bangalore",
        "state": "Karnataka",
        "postalCode": "560103",
        "country": "India",
        "landmark": null
      },
      {
        "type": "shipping",
        "street": "Plot 9, Sector 62",
        "city": "Noida",
        "state": "Uttar Pradesh",
        "postalCode": "201301",
        "country": "India"
      }
    ]
  },
  "items": [
    {
      "productId": "PROD-XL-HEADPHONES",
      "productName": "Noise Cancelling Headphones",
      "quantity": 1,
      "price": 7999.99,
      "categories": ["electronics", "audio"],
      "dimensions": {
        "weight": "250g",
        "width": "15cm",
        "height": "20cm"
      },
      "specifications": {
        "color": "Black",
        "warrantyMonths": 24,
        "features": ["Bluetooth 5.3", "ANC", "Foldable"]
      }
    },
    {
      "productId": "PROD-USB-CABLE",
      "productName": "USB Type-C Cable",
      "quantity": 3,
      "price": 299.5,
      "categories": ["electronics", "accessories"],
      "specifications": {
        "color": "White",
        "length": "1.5m"
      }
    }
  ],
  "shipping": {
    "method": "Express",
    "carrier": "BlueDart",
    "trackingNumber": "BDX987654321",
    "estimatedDeliveryDate": "2025-11-06T10:30:00Z",
    "insured": false
  },
  "payment": {
    "method": "credit_card",
    "transactionId": "TXN-778899",
    "lastFourDigits": "4242",
    "paymentGateway": "Razorpay"
  },
  "discounts": [
    {
      "code": "NEWYEAR2025",
      "amount": 500,
      "type": "flat"
    },
    {
      "code": "LOYALTY15",
      "amount": 15,
      "type": "percent"
    }
  ],
  "metadata": {
    "createdBy": "system",
    "createdAt": "2025-11-02T12:00:00Z",
    "channel": "MOBILE_APP",
    "notes": "Gift wrap requested"
  },
  "totalAmount": 7898.45,
  "currency": "INR",
  "status": "PENDING"
}
'''

    swagger_yaml = json_to_swagger(
        json_data=sample_json,
        endpoint="/api/orders/{orderId}",
        method="POST",
        title="Order Management API",
        version="1.0.0",
        description="API for managing customer orders",
        output_file="swagger.yaml"
    )

    print("\n" + "="*50)
    print("Generated Swagger YAML:")
    print("="*50)
    print(swagger_yaml)
