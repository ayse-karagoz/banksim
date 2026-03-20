from django.urls import path

from .views import (
    ProfileDetailView,
    ProfileUpdateView,
    UserDeleteView,
    UserDetailView,
    UserListView,
    UserUpdateView,
)

app_name = "accounts"

urlpatterns = [
    path("profile/", ProfileDetailView.as_view(), name="profile"),
    path("profile/edit/", ProfileUpdateView.as_view(), name="profile_edit"),
    path("accounts/", UserListView.as_view(), name="user_list"),
    path("accounts/<int:pk>/", UserDetailView.as_view(), name="user_detail"),
    path("accounts/<int:pk>/edit/", UserUpdateView.as_view(), name="user_edit"),
    path("accounts/<int:pk>/delete/", UserDeleteView.as_view(), name="user_delete"),
]
