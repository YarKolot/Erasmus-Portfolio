from django.urls import re_path

from .consumers import QuizRoomConsumer


websocket_urlpatterns = [
    re_path(r"ws/quiz/(?P<quiz_id>\d+)/$", QuizRoomConsumer.as_asgi()),
]
