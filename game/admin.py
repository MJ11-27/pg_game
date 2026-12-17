from django.contrib import admin
from .models import MythQuestion, PlayerSession, AnswerRecord, Recipe, FoodWish, FoodGuide

@admin.register(FoodWish)
class FoodWishAdmin(admin.ModelAdmin):
    list_display = ('keyword', 'source', 'wish_count', 'is_resolved', 'updated_at')
    list_filter = ('is_resolved', 'source')
    search_fields = ('keyword',)
    ordering = ('-wish_count', '-updated_at')
    list_editable = ('is_resolved',)  # 讓管理員在列表頁就能直接勾選「已新增至資料庫」

@admin.register(MythQuestion)
class MythQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'stage', 'title', 'is_correct_choice', 'trimester')
    list_filter = ('stage', 'trimester')
    search_fields = ('title', 'content')

@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'trimester', 'title', 'cook_time')
    list_filter = ('trimester',)
    search_fields = ('title', 'ingredients', 'description')

@admin.register(FoodGuide)
class FoodGuideAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'reference_source')
    list_filter = ('category',)
    search_fields = ('name', 'explanation', 'how_to_pick')

admin.site.register(PlayerSession)
admin.site.register(AnswerRecord)