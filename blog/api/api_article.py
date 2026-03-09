import logging
from typing import Optional

from django.shortcuts import get_object_or_404
from ninja import Router, Body, Path, Query
from ninja.errors import HttpError

from blog.models import Article, Category
from blog.schemas.article_schemas import ArticleGetSchemas, ArticleRequestSchemas, ArticleChangeSchemas
from main.auth_service import jwt_auth


router = Router(tags=['Article'])
logger = logging.getLogger(__name__)

@router.post('', response=ArticleGetSchemas, auth=jwt_auth, description='Создание статьи')
def create_article(request, article_data: ArticleRequestSchemas = Body(...)):
    author = request.user
    category_title = article_data.category
    logger.info("Попытка создания статьи в категории %s:", category_title)
    categories = Category.objects.filter(title=category_title)
    if not categories or len(categories) > 1:
        logger.warning('Указано неверное название категории %s:', category_title)
        raise HttpError(404, 'Указано неверное название категории')
    else:
        category = categories[0]

    if Article.objects.filter(title=article_data.title).exists():
        logger.warning('Статья с таким названием уже существует %s:', article_data.title)
        raise HttpError(400, 'Статья с таким названием уже существует')

    article = Article.objects.create(
        title= article_data.title,
        content= article_data.content,
        author=author,
        category=category,
        is_published= article_data.is_published,
        published_at= article_data.published_at,
    )
    logger.info("Создание статьи %s, автором %s", article.title, article.author.username)
    return ArticleGetSchemas.from_orm(article)


@router.get('', response=list[ArticleGetSchemas], description='Получить все статьи')
def get_articles(request, category: Optional[str] = Query(None)):
    if category:
        categories = Category.objects.filter(title=category)
        if not categories or len(categories) > 1:
            logger.warning('Указано неверное название категории %s:', category)
            raise HttpError(404, 'Указано неверное название категории')
        else:
            articles = Article.objects.filter(category=categories[0])
    else:
        articles = Article.objects.all()
    logger.info("Возвращено %d статей (фильтр по категории: %s)", len(articles), category or "все")
    return [ArticleGetSchemas.from_orm(article) for article in articles]


@router.get('me', response=list[ArticleGetSchemas], auth=jwt_auth, description='Получить все мои статьи')
def get_my_articles(request, category: Optional[str] = Query(None)):
    author = request.user
    logger.info("Автор %s запроил свои статьи", author.username)
    if category:
        categories = Category.objects.filter(title=category)
        if not categories or len(categories) > 1:
            logger.warning('Указано неверное название категории %s:', category)
            raise HttpError(400, 'Указано неверное название категории')
        else:
            articles = Article.objects.filter(category=categories[0], author=author)
    else:
        articles = Article.objects.filter(author=author)
    logger.info("Все статьи предоставлены %s", author.username)
    return [ArticleGetSchemas.from_orm(article) for article in articles]


@router.patch('/{article_id}', response=ArticleGetSchemas, auth=jwt_auth, description='Изменить свою статью')
def change_my_article(
        request,
        article_id: int = Path(...),
        article_data: ArticleChangeSchemas = Body(...)):
    logger.info("Пользователь %s начал редактирование статьи id=%s", request.user.username, article_id)
    try:
        article = Article.objects.get(id=article_id)
    except Article.DoesNotExist:
        logger.warning("Попытка доступа к несуществующей статье id=%s от пользователя %s", article_id,
                       request.user.username)
        raise HttpError(404, "Статья не найдена")

    if article.author != request.user:
        logger.warning('Автор %s пытается изменить не свою статью с ид: %s:', request.user.username, article_id)
        raise HttpError(403, 'Вы не можете редактировать чужие статьи')

    update_fields = article_data.dict(exclude_unset=True)

    for field, value in update_fields.items():
        setattr(article, field, value)
    article.save()
    logger.info("Статья id=%s успешно обновлена пользователем %s (изменены поля: %s)",
                article_id, request.user.username, list(update_fields.keys()))
    return ArticleGetSchemas.from_orm(article)


@router.delete('/{article_id}', response=dict, auth=jwt_auth, description='Удалить свою статью')
def delete_my_article(
        request,
        article_id: int = Path(...)):
    try:
        article = Article.objects.get(id=article_id)
    except Article.DoesNotExist:
        logger.warning("Попытка доступа к несуществующей статье id=%s от пользователя %s", article_id,
                       request.user.username)
        raise HttpError(404, "Статья не найдена")

    if article.author != request.user:
        logger.warning('Автор %s пытается удалить не свою статью с ид: %s и названием %s',
                     request.user.username, article_id, article.title)
        raise HttpError(403, 'Вы не можете удалять чужие статьи')

    article.delete()
    logger.info("Статья с названием %s успешно удалена", article.title)
    return {
        'status': 'OK',
        'detail': 'Статья удалена'
    }
