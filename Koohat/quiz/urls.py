from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('create/', views.create_quiz, name='create_quiz'),
    path('join/', views.join_room, name='join_room'),
    path('join/resolve/', views.resolve_room_code, name='resolve_room_code'),
    path("host/<int:quiz_id>/", views.host_room, name="host_room"),
    path("delete/<int:quiz_id>/", views.delete_quiz, name="delete_quiz"),

    path("play/<int:quiz_id>/", views.play_quiz, name="play_quiz"),
    path("play/<int:quiz_id>/results/", views.results, name="results"),
    path("play/<int:quiz_id>/submit_answer/", views.submit_answer, name="submit_answer"),
]
