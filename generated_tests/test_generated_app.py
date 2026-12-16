
import pytest
from fastapi.testclient import TestClient

from generated.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client):
    # Register a test user
    register_response = client.post(
    "/users",
    json={
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "testpassword"
    }
)

    # If the user already exists, continue to login
    assert register_response.status_code in (201, 400, 409), (
        f"Registration failed: {register_response.text}"
    )

    # Login
    login_response = client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "testpassword"
        }
    )

    assert login_response.status_code == 200, (
        f"Login failed: {login_response.text}"
    )

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_user_registration(client):
    response = client.post(
    "/users",
    json={
        "username": "registration_test_user",
        "email": "registration_test_user@example.com",
        "password": "testpassword"
    }
)

    assert response.status_code in (201, 400, 409), response.text


def test_user_login(client, auth_headers):
    assert "Authorization" in auth_headers


def test_product_management(client, auth_headers):
    # Create a product
    product_response = client.post(
        "/products",
        json={
            "name": "Test Product",
            "description": "Product created during testing",
            "price": 100.0,
            "stock": 10
        },
        headers=auth_headers
    )

    # Accept successful creation or an existing product response
    assert product_response.status_code in (200, 201, 409), (
        f"Product creation failed: {product_response.text}"
    )

    # Retrieve products
    response = client.get("/products")

    assert response.status_code == 200, response.text


def test_shopping_cart(client, auth_headers):
    # Create a product first
    product_response = client.post(
        "/products",
        json={
            "name": "Cart Test Product",
            "description": "Product for cart testing",
            "price": 50.0,
            "stock": 10
        },
        headers=auth_headers
    )

    assert product_response.status_code in (200, 201, 409), (
        f"Product creation failed: {product_response.text}"
    )

    product_id = product_response.json()["id"]

    # Add product to cart
    response = client.post(
        "/cart",
        json={
            "product_id": product_id,
            "quantity": 1
        },
        headers=auth_headers
    )

    assert response.status_code in (200, 201), response.text


def test_order_creation_and_checkout(client, auth_headers):
    # Create a product
    product_response = client.post(
        "/products",
        json={
            "name": "Order Test Product",
            "description": "Product for order testing",
            "price": 75.0,
            "stock": 10
        },
        headers=auth_headers
    )

    assert product_response.status_code in (200, 201, 409), (
        f"Product creation failed: {product_response.text}"
    )

    product_id = product_response.json()["id"]

    # Add product to cart
    cart_response = client.post(
        "/cart",
        json={
            "product_id": product_id,
            "quantity": 1
        },
        headers=auth_headers
    )

    assert cart_response.status_code in (200, 201), cart_response.text

    # Create order
    order_response = client.post(
        "/orders",
        headers=auth_headers
    )

    assert order_response.status_code in (200, 201), (
        f"Order creation failed: {order_response.text}"
    )

    order_id = order_response.json()["id"]

    # Checkout
    checkout_response = client.post(
        "/orders/checkout",
        json={"order_id": order_id},
        headers=auth_headers
    )

    assert checkout_response.status_code in (200, 201), (
        f"Checkout failed: {checkout_response.text}"
    )
