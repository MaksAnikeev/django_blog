from users.models import User
import pytest


def test_auth_client_works(auth_client, create_test_user):
    user_in_db = User.objects.get(username=create_test_user[0].username)
    assert user_in_db is not None
    assert user_in_db.is_authenticated
    assert "Authorization" in auth_client.headers
    assert auth_client.headers["Authorization"].startswith("Bearer ")


def test_login(auth_client, create_test_user):
    me_response = auth_client.get("/auth/me")
    assert me_response.status_code == 200
    data = me_response.json()
    assert data["username"] == create_test_user[0].username


@pytest.mark.parametrize('username, password, password_confirm, status_code, datail',
                         [
    ("test-user", '1234', '1234', 400, 'Пользователь с таким именем уже существует'),
    ("new-user", '1234', '12345', 400, 'Пароли не совпадают'),
    ("new-user", '1234', '1234', 200, ''),
    ],
    ids = [
    "duplicate username",
    "passwords different",
    "create new user",
    ]
)
def test_register(
        username, password, password_confirm, status_code, datail, api_client, create_test_user):
    register_data = {
        'username': username,
        'password': password,
        'password_confirm': password_confirm,
    }
    response = api_client.post('/auth/register', json=register_data)
    assert response.status_code == status_code
    if response.status_code == 200:
        tokens = response.json()
        access_token = tokens["access"]
        api_client.headers.update({"Authorization": f"Bearer {access_token}"})
    else:
        resp=response.json()
        assert resp['detail'] == datail


@pytest.mark.parametrize('username, password, status_code, datail', [
    ("other-user", '1234', 400, 'Пользователь с таким именем не найден'),
    ("test-user", 'wrong', 401, 'Неверный пароль'),
    ("test-user", 'qwerty', 200, ''),
    ],
    ids = [
    "not username",
    "wrong password",
    "create test-user",
    ]
)
def test_new_login(
        username, password, status_code, datail, auth_client):
    response = auth_client.post(
        "auth/login",
        json={
            "username": username,
            "password": password,
        }
    )
    assert response.status_code == status_code
    if response.status_code == 200:
        tokens = response.json()
        access_token = tokens["access"]
        auth_client.headers.update({"Authorization": f"Bearer {access_token}"})
    else:
        resp = response.json()
        assert resp['detail'] == datail