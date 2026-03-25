from django.urls import path

from .views import (
    send_signup_otp_view, upload_avatar_view, verify_signup_otp_view,
    UserAddressListView, UserAddressDetailView
)
from . import views

urlpatterns = [
    path("signup/send-otp/", send_signup_otp_view, name="send-signup-otp"),
    path("signup/verify-otp/", verify_signup_otp_view, name="verify-signup-otp"),
    path("profile/upload-avatar/", upload_avatar_view, name="upload-avatar"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),
    # Address management APIs
    path("addresses/", UserAddressListView.as_view(), name="address-list"),
    path("addresses/<int:address_id>/", UserAddressDetailView.as_view(), name="address-detail"),
]
