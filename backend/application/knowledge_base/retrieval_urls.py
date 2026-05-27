from django.urls import path

from application.knowledge_base.views import RetrievalSearchView

urlpatterns = [
    path("search/", RetrievalSearchView.as_view(), name="retrieval-search"),
]
