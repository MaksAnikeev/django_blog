from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Article, Comments, ArticleImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    pass


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'category',
        'author',
        'is_published',
        'published_at',
        'created_at',
    ]

    def category(self, obj):
        return obj.category.title

    def author(self, obj):
        return obj.author.username

@admin.register(Comments)
class CommentsAdmin(admin.ModelAdmin):
    pass


@admin.register(ArticleImage)
class ArticleImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'article', 'preview']
    readonly_fields = ['preview']

    def preview(self, obj):
        return format_html('<img src="{url}" style="max-height: 100px;">',
                           url=obj.image.url)
    def article(self, obj):
        return obj.article.title
