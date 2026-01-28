"""cyber_camouflage URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based VIEWS
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from myapp import views

urlpatterns = [
   path('login_post/',views.login_post),
   path('login_get/',views.login_get),
   path('index_get/',views.index_get),
   path('index_get2/',views.index_get2),
   path('signup_get/',views.signup_get),
   path('signup_post/',views.signup_post),
   path('send_replay_get/<id>',views.send_replay_get),
   path('send_replay_post/',views.send_replay_post),
   path('logout_get/',views.logout_get),
   path('viewuser_get/', views.viewuser_get),
path('logs_get/', views.logs_get),
path('view_other_user_get/', views.view_other_user_get),
   path('admin_view_uploaded_file_get/',views. admin_view_uploaded_file_get),
   path('change_password_get/',views. change_password_get),
   path('change_password_post/',views.change_password_post),
   path('edit_user_get/',views.edit_user_get),
   path('edit_user_post/',views.edit_user_post),
   path('sent_complaint_get/',views.sent_complaint_get),
   path('sent_complaint_post/',views.sent_complaint_post),
   path('viewcomplaint_get/',views.viewcomplaint_get),
   # path('sighup_user_get/',views.sighup_user_get),
   path('viewprofile_get/',views.viewprofile_get),
   path('approve_user/<id>',views.approve_user),
   path('reject_user/<id>',views.reject_user),
   path('delete_user/<int:id>/', views.delete_user, name='delete_user'),
   path('user_change_password_post/',views.user_change_password_post),
   path('user_change_password_get/',views.user_change_password_get),
   path('view_reply_get/',views.view_reply_get),
   path('forgotpassword_post/',views.forgotpassword_post),
   path('forgotpassword_get/',views.forgot_password),
   path('file_upload_get/',views.file_upload_get),
   path('file_upload_post/',views.file_upload_post),
   path('admin_file_upload_get/', views.admin_file_upload_get),
   path('forward_file_post/', views.forward_file_post),
   path('forward_file_get/<id>', views.forward_file_get),
   path('admin_file_upload_post/', views.admin_file_upload_post),
   path('download_encrypted_file/<upload_id>',views.download_encrypted_file),
   path('download_stego_text/<id>',views.download_stego_text),
   path('user_view_uploaded_file_get/',views.user_view_uploaded_file_get),
   path('user_view_forward_file_get/',views.user_view_forward_file_get),
   path('user_view_forward_file_post/',views.user_view_forward_file_post),
   path('chat1/<id>',views.chat1),
   path('chat_view/',views.chat_view),
   path('chat_send/<msg>',views.chat_send),
   path('decoy_admin/', views.decoy_admin),
   path('decoy_user1/', views.decoy_user1),
   path('decoy_user2/', views.decoy_user2),
   path('decoy_user3/', views.decoy_user3),
   path('decoy_user4/', views.decoy_user4),



]
