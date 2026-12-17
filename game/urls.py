from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('lobby/<int:stage_num>/', views.stage_lobby, name='stage_lobby'),  # 新增：各關卡入口大廳
    path('stage/<int:stage_num>/', views.stage_play, name='stage_play'),
    path('api/check-answer/', views.check_answer_api, name='check_answer_api'),
    path('result/', views.result_page, name='result_page'),
    path('session/<int:session_id>/update/', views.update_nickname, name='update_nickname'),
    path('session/<int:session_id>/delete/', views.delete_session, name='delete_session'),
    path('recipes/', views.recipe_list, name='recipe_list'),
    path('api/submit-wish/', views.submit_wish_api, name='submit_wish_api'),
    path('references/', views.references, name='references'),
]