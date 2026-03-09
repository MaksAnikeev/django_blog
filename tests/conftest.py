import warnings

import pytest
from ninja.testing import TestClient

from blog.models import Category, Article, Comments
from main.api import api
from users.models import User


@pytest.fixture(scope="session")
def api_client():
    return TestClient(api)


@pytest.fixture()
def create_test_user(db):
    user, created = User.objects.get_or_create(
        username="test-user",
        email="test@example.com",
        phone_number="+79857415689",
        telegram_name="@testuser",
    )

    if created:
        user.set_password("qwerty")
        user.save()

    user_2, created = User.objects.get_or_create(
        username="test-user_2",
        email="test@example.com",
        phone_number="+79857415689",
        telegram_name="@testuser2",
    )

    if created:
        user_2.set_password("qwerty2")
        user_2.save()

    return user, user_2


@pytest.fixture()
def create_test_category(db):
    category = Category.objects.create(
        title="тестирование",
        descriptions="Просто категория обо всем",
    )
    category_2 = Category.objects.create(
        title="вторая категория",
        descriptions="Просто категория обо всем",
    )
    return category, category_2


@pytest.fixture()
def create_test_article(db, create_test_category, create_test_user):
    article = Article.objects.create(
        author=create_test_user[0],
        title="Такое название есть",
        content="Дубль статья",
        category=create_test_category[0],
    )
    article_2 = Article.objects.create(
        author=create_test_user[1],
        title="Еще статья",
        content="",
        category=create_test_category[1],
    )
    return article, article_2


@pytest.fixture()
def create_test_comment(db, create_test_article, create_test_user):
    comment = Comments.objects.create(
        author=create_test_user[0],
        text_comment="Крутая статья",
        article=create_test_article[0],
    )
    comment_2 = Comments.objects.create(
        author=create_test_user[1],
        text_comment="Статья недостойная",
        article=create_test_article[0],
    )
    return comment, comment_2


@pytest.fixture()
def auth_client(api_client, create_test_user):
    response = api_client.post(
        "auth/login",
        json={
            "username": create_test_user[0].username,
            "password": "qwerty",
        }
    )
    assert response.status_code == 200, "Не удалось залогиниться в фикстуре"
    tokens = response.json()
    access_token = tokens["access"]
    api_client.headers.update({"Authorization": f"Bearer {access_token}"})
    return api_client


