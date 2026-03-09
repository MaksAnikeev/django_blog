import logging
from typing import Optional

from django.shortcuts import get_object_or_404
from ninja import Router, Body, Path
from ninja.errors import HttpError

from blog.models import Article, Category, Comments
from blog.schemas.article_schemas import ArticleGetSchemas, ArticleRequestSchemas, ArticleChangeSchemas
from blog.schemas.comments_schemas import CommentGetSchemas, CommentRequestSchemas, CommentChangeSchemas
from main.auth_service import jwt_auth


router = Router(tags=['Comments'])
logger = logging.getLogger(__name__)

@router.post('', response=CommentGetSchemas, auth=jwt_auth, description='Создание комментария')
def create_comment(request, comment_data: CommentRequestSchemas = Body(...)):
    author = request.user
    try:
        article = Article.objects.get(id=comment_data.article_id)
    except Article.DoesNotExist:
        logger.warning("Попытка оставить комментарий к несуществующей статье id=%s от пользователя %s",
                       comment_data.article_id, request.user.username)
        raise HttpError(404, "Статья не найдена")

    comment = Comments.objects.create(
        text_comment=comment_data.text_comment,
        author=author,
        article=article,
    )
    logger.info("Комментарий к статьи %s, автором %s создан", article.title, article.author.username)
    return CommentGetSchemas.from_orm(comment)


@router.get('', response=list[CommentGetSchemas], description='Получить все комментарии к статье')
def get_comments(request, article_id: Optional[int] = None, article_name: Optional[int] = None):
    if article_id:
        try:
            article = Article.objects.get(id=article_id)
        except Article.DoesNotExist:
            logger.warning("Попытка получить комментарии к несуществующей статье с ид: %s",
                           article_id)
            raise HttpError(404, "Статья не найдена")
    elif article_name:
        try:
            article = Article.objects.get(name=article_name)
        except Article.DoesNotExist:
            logger.warning("Попытка получить комментарии к несуществующей статье с названием: %s",
                           article_name)
            raise HttpError(404, "Статья не найдена")
    else:
        logger.warning("Ни название, ни ид статьи не заданы, невозможно показать комментарии")
        raise HttpError(404, "Не заданы ни название, ни ид статьи")
    comments = Comments.objects.filter(article=article)
    logger.info("Возвращено %d комментариев (фильтр по статье: %s)", len(comments), article.title)
    return [CommentGetSchemas.from_orm(comment) for comment in comments]


@router.get('me', response=list[CommentGetSchemas], auth=jwt_auth, description='Получить все мои статьи')
def get_my_comments(request, article_id: Optional[int] = None, article_name: Optional[int] = None):
    author = request.user
    if article_id:
        try:
            article = Article.objects.get(id=article_id)
            comments = Comments.objects.filter(article=article, author=author)
        except Article.DoesNotExist:
            logger.warning("Попытка получить комментарии к несуществующей статье с ид: %s",
                           article_id)
            raise HttpError(404, "Статья не найдена")
    elif article_name:
        try:
            article = Article.objects.get(name=article_name)
            comments = Comments.objects.filter(article=article, author=author)
        except Article.DoesNotExist:
            logger.warning("Попытка получить комментарии к несуществующей статье с названием: %s",
                           article_name)
            raise HttpError(404, "Статья не найдена")
    else:
        comments = Comments.objects.filter(author=author)
    logger.info("Возвращено %d комментариев (фильтр по статье: %s)", len(comments), article.title or "все")
    return [CommentGetSchemas.from_orm(comment) for comment in comments]


@router.patch('/{comment_id}', response=CommentGetSchemas,
              auth=jwt_auth, description='Изменить свой комментарий к статье')
def change_my_article(
        request,
        comment_id: int = Path(...),
        comment_data: CommentChangeSchemas = Body(...)):
    logger.info("Пользователь %s начал редактирование комментарий id=%s",
                request.user.username, comment_id)
    try:
        comment = Comments.objects.get(id=comment_id)
    except Comments.DoesNotExist:
        logger.warning("Попытка доступа к несуществующему комментарию id=%s от пользователя %s", comment_id,
                       request.user.username)
        raise HttpError(404, "Комментарий не найден")

    if comment.author != request.user:
        logger.warning('Автор %s пытается изменить не свой комментарий с ид: %s:',
                       request.user.username, comment_id)
        raise HttpError(403, 'Вы не можете редактировать чужие комментарии')

    update_fields = comment_data.dict(exclude_unset=True)

    for field, value in update_fields.items():
        setattr(comment, field, value)
    comment.save()
    logger.info("Комментарий id=%s успешно обновлен пользователем %s (изменены поля: %s)",
                comment_id, request.user.username, list(update_fields.keys()))
    return CommentGetSchemas.from_orm(comment)


@router.delete('/{comment_id}', response=dict, auth=jwt_auth,
               description='Удалить свой комментарий')
def delete_my_comment(
        request,
        comment_id: int = Path(...)
):
    try:
        comment = Comments.objects.get(id=comment_id)
    except Comments.DoesNotExist:
        logger.warning("Попытка доступа к несуществующему комментарию id=%s от пользователя %s", comment_id,
                       request.user.username)
        raise HttpError(404, "Комментарий не найден")

    if comment.author != request.user:
        logger.warning('Автор %s пытается удалить не свой комментарий с ид: %s',
                     request.user.username, comment_id)
        raise HttpError(403, 'Вы не можете удалять чужие комментарии')
    comment.delete()
    logger.info("Комментарий с ид %s успешно удален",  comment_id)
    return {
        'status': 'OK',
        'detail': 'Комментарий удален'
    }