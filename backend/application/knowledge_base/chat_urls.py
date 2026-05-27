from django.urls import path

from application.knowledge_base.views import ChatAskView

urlpatterns = [
    path("ask/", ChatAskView.as_view(), name="chat-ask"),
]
