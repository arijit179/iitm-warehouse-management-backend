from django.urls import path

from services.accounts.views import (
    LoginView,
    MeView,
    RefreshView,
    ResetPasswordView,
    UserDetailView,
    UserListCreateView,
)

urlpatterns = [
    path("token/", LoginView.as_view(), name="token_obtain_pair"),
    path("refresh/", RefreshView.as_view(), name="token_refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("users/", UserListCreateView.as_view(), name="users"),
    path("users/<int:user_id>/", UserDetailView.as_view(), name="user-detail"),
    path("users/<int:user_id>/reset-password/", ResetPasswordView.as_view(), name="user-reset-password"),
]
