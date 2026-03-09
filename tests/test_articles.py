import pytest


@pytest.mark.parametrize('url, status_code, quantity_obj', [
    ("/article", 200, 2),
    (f"/article?category",  200, 1),
    ("/article/me", 401, 1),
    ],
     ids=[
         "get all articles",
         "get articles in category",
         "get all my articles",
     ]
)
def test_get_article(url, status_code, quantity_obj, api_client, create_test_category, create_test_article):
    if 'category' not in url:
        response = api_client.get(url)
    else:
        response = api_client.get(f"{url}={create_test_category[0].title}")
    assert response.status_code == status_code
    resp = response.json()
    assert len(resp) == quantity_obj


def test_patch_article_no_auth(api_client, create_test_article):
    article_data = {
        'content': 'новое описание'
    }
    response = api_client.patch("/article/1", json=article_data)
    assert response.status_code == 401


def test_create_article_no_auth(api_client, create_test_category):
    article_data = {
        "title": "Статья про тесты",
        "content": "Описание тестов и как они запускаются",
        'category': 'тестирование'
    }
    response = api_client.post("/article", json=article_data)
    assert response.status_code == 401


@pytest.mark.parametrize('title, content, category, status_code, datail', [
    ("Статья про тесты", "Описание тестов и как они запускаются", 'тестирование', 200, ''),
    ("Такое название есть", "Описание тестов и как они запускаются", 'тестирование', 400, 'Статья с таким названием уже существует'),
    ("Новая статья", 'просто информация', "нет категории", 404, 'Указано неверное название категории'),
    ],
     ids=[
         "create article",
         "duplicate article title",
         "wrong category",
     ]
)
def test_create_article(title, content, category, status_code, datail,
                        auth_client, create_test_category, create_test_article):

    article_data = {
        "title": title,
        "content": content,
        'category': category
    }
    response = auth_client.post("/article", json=article_data)
    assert response.status_code == status_code
    if response.status_code == 200:
        article = response.json()
        assert category == create_test_category[0].title
        assert article['title'] == article_data['title']
        assert "created_at" in article
        assert "updated_at" in article
        assert "is_published" in article
        assert "published_at" in article
    else:
        resp = response.json()
        assert resp['detail'] == datail


@pytest.mark.parametrize('article_id, status_code', [
    (1, 200),
    (5,  404),
    (2,  403),
    ],
    ids = [
        "change article",
        "change not exist article",
        "change not my article",
    ]
)
def test_patch_article(article_id, status_code, auth_client, create_test_article):
    article_data = {
        'content': 'новое описание'
    }
    assert create_test_article[0].content == "Дубль статья"
    response = auth_client.patch(f"/article/{article_id}", json=article_data)
    assert response.status_code == status_code
    if response.status_code == 200:
        changed_article = response.json()
        assert changed_article['content'] == article_data['content']


@pytest.mark.parametrize('article_id, status_code, datail', [
    (1, 200, 'Статья удалена'),
    (5,  404, 'Статья не найдена'),
    (2, 403, 'Вы не можете удалять чужие статьи'),
    ],
     ids=[
         "delete article",
         "delete not exist article",
         "delete not my article"
     ]
)
def test_delete_article(article_id, status_code, datail, auth_client, create_test_article):
    assert len(create_test_article) == 2
    response = auth_client.delete(f"/article/{article_id}")
    assert response.status_code == status_code
    resp = response.json()
    assert resp['detail'] == datail