from django.contrib import admin
from .models import PlayerAnswer, Quiz, QuizRoom, RoomParticipant


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
	list_display = ('title', 'code', 'question_count')
	search_fields = ('title', 'code')


@admin.register(QuizRoom)
class QuizRoomAdmin(admin.ModelAdmin):
	list_display = ("quiz", "code", "status", "current_question_index", "question_duration")
	list_filter = ("status",)
	search_fields = ("code", "quiz__title")


@admin.register(RoomParticipant)
class RoomParticipantAdmin(admin.ModelAdmin):
	list_display = ("username", "room", "score", "is_host", "connected", "last_seen")
	list_filter = ("is_host", "connected")
	search_fields = ("username", "room__code", "room__quiz__title")


@admin.register(PlayerAnswer)
class PlayerAnswerAdmin(admin.ModelAdmin):
	list_display = ("participant", "question_index", "answer", "is_correct", "points", "answered_at")
	list_filter = ("is_correct",)
