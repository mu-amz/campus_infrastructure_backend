"""campus_infrastructure URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myapp import views, chatbot, worker_allocation

urlpatterns = [
    path('homeget/',views.homeget),
    path('login_get/',views.login_get),
    path('login_post/',views.login_post),
    path('add_department/',views.add_department),
    path('view_department/',views.view_department),
    path('view_faculty/',views.view_faculty),
    path('add_faculty/',views.add_faculty),
    path('view_worker/',views.view_worker),
    path('add_worker/',views.add_worker),
    path('view_complaints/',views.view_complaints),
    path('view_feedback/',views.view_feedback),
    path('edit_worker/<id>',views.edit_worker),
    path('edit_worker_post/<id>',views.edit_worker_post),
    path('delete_worker/<id>',views.delete_worker),
    path('edit_faculty/<id>',views.edit_faculty),
    path('edit_faculty_post/<id>',views.edit_faculty_post),
    path('delete_faculty/<id>',views.delete_faculty),
    path('edit_dept/<id>',views.edit_dept),
    path('edit_dept_post/<id>',views.edit_dept_post),
    path('delete_dept/<id>',views.delete_dept),
    path('ReplyComplaint/<id>/',views.ReplyComplaint),
    path('DatasetView/',views.DatasetView),
    path('add_dataset/',views.AddDataSet),
    path('edit_dataset/<id>/',views.EditDataSet),
    path('delete_dataset/<id>/',views.DeletedataSet),
    path('AdminReplyAnonymousComplaint/<id>/',views.AdminReplyAnonymousComplaint),
    path('AdminViewWorkStatus/',views.AdminViewWorkStatus),

    path('and_login/',views.and_login),
    path('View_profile_faculty/',views.View_profile_faculty),
    path('add_student/',views.add_student),
    path('view_students/',views.view_students),
    path('edit_student/',views.edit_student),
    path('view_student_feedback/',views.view_student_feedback),
    path('send_complaint/',views.send_complaint),
    path('view_reply/',views.view_reply),
    path('delete_student/',views.delete_student),
    path('FacultyUpdateProfile/',views.FacultyUpdateProfile),
    path('ViewMyFeedback/',views.ViewMyFeedback),
    path('FacultyViewAnonymousComplaint/',views.FacultyViewAnonymousComplaint),
    path('UpdateStatus/',views.UpdateStatus),
    path('SendAnonymousComplaintFaculty/',views.SendAnonymousComplaintFaculty),



    path('stud_view_profile/',views.stud_view_profile),
    path('StudentUpdateProfile/',views.StudentUpdateProfile),
    path('student_send_complaint/',views.student_send_complaint),
    path('student_view_reply/',views.student_view_reply),
    path('ViewFaculties/',views.ViewFaculties),
    path('ViewFacultyFeedback/',views.ViewFacultyFeedback),
    path('SendFacultyFeedback/',views.SendFacultyFeedback),
    path('SendAnonymousComplaint/',views.SendAnonymousComplaint),
    path('ViewAnonymousComplaint/',views.ViewAnonymousComplaint),

    path('TextDetails/', chatbot.text_details),
    path('GetChatSessions/', chatbot.get_chat_sessions),
    path('GetSessionHistory/', chatbot.get_session_history),


    path('WorkerViewAssignedWork/', views.WorkerViewAssignedWork),
    path('UpdateWorkStatus/', views.UpdateWorkStatus),
    path('WorkerProfile/', views.WorkerProfile),


    path('forgotpasswordflutter/', views.forgotpasswordflutter),
    path('verifyOtpflutterPost/', views.verifyOtpflutterPost),
    path('changePasswordflutter/', views.changePasswordflutter),

]
