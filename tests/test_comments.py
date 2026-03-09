import pytest


@pytest.mark.parametrize('text_comment, article_id, status_code, datail', [
    ("Интересная статья", 1, 200, ''),
    ("Интересная статья", 5, 404, 'Статья не найдена'),
    ],
     ids=[
         "create comment",
         "not exist article",
     ]
)
def test_create_comments(text_comment, article_id, status_code, datail,
                        auth_client, create_test_article):

    comment_data = {
        "text_comment": text_comment,
        "article_id": article_id,
    }
    response = auth_client.post("/comment", json=comment_data)
    assert response.status_code == status_code
    resp = response.json()
    if response.status_code == 200:
        assert resp['text_comment'] == comment_data['text_comment']
        assert "created_at" in resp
        assert "updated_at" in resp
    else:
        assert resp['detail'] == datail


@pytest.mark.parametrize('comment_id, status_code, detail', [
    (1, 200, ''),
    (5,  404, 'Комментарий не найден'),
    (2,  403, 'Вы не можете редактировать чужие комментарии'),
    ],
    ids = [
        "change comment",
        "change not exist comment",
        "change not my comment",
    ]
)
def test_patch_comments(comment_id, status_code, detail, auth_client, create_test_comment):
    comment_data = {
        'text_comment': 'измененный комментарий'
    }
    assert create_test_comment[0].text_comment == "Крутая статья"
    response = auth_client.patch(f"/comment/{comment_id}", json=comment_data)
    assert response.status_code == status_code
    resp = response.json()
    if response.status_code == 200:
        assert resp['text_comment'] == comment_data['text_comment']
    else:
        assert resp['detail'] == detail