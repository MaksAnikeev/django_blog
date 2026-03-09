from django.db import models

from users.models import User


class CreatingBase(models.Model):
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    class Meta:
        abstract = True



class Category(models.Model):
    title = models.CharField(
        max_length=30,
        verbose_name='Название категории постов',
         unique=True,
    )
    descriptions = models.TextField(
        verbose_name='Описание категории',
        blank=True,
        default='',
    )

    class Meta:
        db_table = 'category'
        verbose_name = 'категория'
        verbose_name_plural = 'категории'

    def __str__(self):
        return self.title


class Article(CreatingBase):
    title = models.CharField(
        max_length=30,
        verbose_name='Название статьи'
    )
    content = models.TextField(
        verbose_name='Текст статьи',
        blank=True,
        default='',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор статьи',
        related_name='articles'
    )

    category = models.ForeignKey(
        Category,
        verbose_name='Категория',
        related_name='articles',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    published_at = models.DateTimeField(
        verbose_name='Дата публикации',
        null=True,
        blank=True,
    )
    is_published = models.BooleanField(
        verbose_name='Опубликована ли статья',
        default=False,
    )

    class Meta:
        db_table = 'articles'
        verbose_name = 'статья'
        verbose_name_plural = 'статьи'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Comments(CreatingBase):
    text_comment = models.TextField(
        verbose_name='Текст комментария',
        blank=True,
        default='',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор статьи',
        related_name='comments'
    )
    article = models.ForeignKey(
        Article,
        verbose_name='Комментарии к статье',
        related_name='comments',
        on_delete=models.CASCADE,
    )
    class Meta:
        db_table = 'comments'
        verbose_name = 'комментарий'
        verbose_name_plural = 'комментарии'
        ordering = ['-created_at']

    def __str__(self):
        return self.text_comment


class ArticleImage(models.Model):
    title = models.CharField(
        max_length=30,
        verbose_name='Название картинки'
    )
    image = models.ImageField(
        upload_to='articles_images',
        verbose_name='Картинка для статьи'
    )
    article = models.ForeignKey(
        Article,
        verbose_name='Статья',
        related_name='images',
        on_delete=models.CASCADE,
    )

    class Meta:
        db_table = 'images'
        verbose_name = 'картинка'
        verbose_name_plural = 'картинки'

    def __str__(self):
        return self.title