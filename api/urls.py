from django.urls import path
from .views import incubator_analyze, audio_classify, full_assess, health

urlpatterns = [
    path("health/", health),
    path("incubator/analyze/", incubator_analyze),
    path("audio/classify/", audio_classify),
    path("full/assess/", full_assess),
]
