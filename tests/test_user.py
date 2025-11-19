from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

# Существующие пользователи (как в fake_db)
users = [
    {
        "id": 1,
        "name": "Ivan Ivanov",
        "email": "i.i.ivanov@mail.com",
    },
    {
        "id": 2,
        "name": "Petr Petrov",
        "email": "p.p.petrov@mail.com",
    },
]


def test_get_existed_user():
    """Получение существующего пользователя"""
    response = client.get("/api/v1/user", params={"email": users[0]["email"]})
    assert response.status_code == 200
    assert response.json() == users[0]


def test_get_unexisted_user():
    """Получение несуществующего пользователя"""
    response = client.get("/api/v1/user", params={"email": "nonexistent@mail.com"})
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_create_user_with_valid_email():
    """Создание пользователя с уникальной почтой"""
    new_user_data = {
        "name": "Sergey Sergeev",
        "email": "s.s.sergeev@mail.com",
    }

    # ВАЖНО: передаём данные в json, а не в params
    response = client.post("/api/v1/user", json=new_user_data)

    # Эндпоинт возвращает 201 и целочисленный id
    assert response.status_code == 201
    user_id = response.json()
    assert isinstance(user_id, int)

    # Дополнительно проверим, что пользователь действительно создался
    get_response = client.get("/api/v1/user", params={"email": new_user_data["email"]})
    assert get_response.status_code == 200
    user = get_response.json()
    assert user["id"] == user_id
    assert user["name"] == new_user_data["name"]
    assert user["email"] == new_user_data["email"]


def test_create_user_with_invalid_email():
    """Создание пользователя с почтой, которую использует другой пользователь"""
    existing_email = users[0]["email"]

    response = client.post(
        "/api/v1/user",
        json={
            "name": "New Ivan",
            "email": existing_email,
        },
    )

    # Согласно роутеру — 409 Conflict
    assert response.status_code == 409
    assert response.json() == {"detail": "User with this email already exists"}


def test_delete_user():
    """Удаление пользователя"""

    # Сначала создаём пользователя, которого будем удалять
    user_to_delete = {
        "name": "User To Delete",
        "email": "delete.me@mail.com",
    }
    create_resp = client.post("/api/v1/user", json=user_to_delete)
    assert create_resp.status_code == 201

    # Теперь удаляем
    delete_resp = client.delete("/api/v1/user", params={"email": user_to_delete["email"]})
    assert delete_resp.status_code == 204
    # У 204 обычно нет тела
    assert delete_resp.content in (b"", None)

    # Проверяем, что больше его не найти
    get_resp = client.get("/api/v1/user", params={"email": user_to_delete["email"]})
    assert get_resp.status_code == 404
