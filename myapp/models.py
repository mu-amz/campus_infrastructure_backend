from django.db import models
from django.contrib.auth.models import User


class Department_table(models.Model):
    dept_name = models.CharField(max_length=100)
    description = models.CharField(max_length=100)

class Faculty_table(models.Model):
    LOGIN = models.ForeignKey(User, on_delete=models.CASCADE)
    DEPARTMENT = models.ForeignKey(Department_table, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    phone = models.BigIntegerField()
    email = models.EmailField()
    photo = models.FileField()

class Student_table(models.Model):
    LOGIN = models.ForeignKey(User, on_delete=models.CASCADE)
    DEPARTMENT = models.ForeignKey(Department_table, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    enrollment_no = models.CharField(max_length=50)
    place = models.CharField(max_length=50)
    phone = models.BigIntegerField()
    photo = models.FileField()

class Worker_table(models.Model):
    LOGIN = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    work_type = models.CharField(max_length=100)
    phone = models.BigIntegerField()
    photo = models.FileField()
    place = models.CharField(max_length=100)
    email = models.EmailField()

class anonymous_Complaint_table(models.Model):
    FACULTY = models.ForeignKey(Faculty_table, on_delete=models.CASCADE)
    STUDENT = models.TextField()
    complaint = models.TextField()
    image = models.FileField()
    reply = models.TextField(default="pending")
    status = models.CharField(max_length=100, default="pending")
    date = models.DateField(auto_now_add=True)
    is_anonymous = models.BooleanField(default=True)

class Work_table(models.Model):
    ACT=models.ForeignKey(anonymous_Complaint_table, on_delete=models.CASCADE)
    work_description=models.CharField(max_length=100)
    work_type = models.CharField(max_length=100)
    work_place = models.CharField(max_length=100)

class Work_Allocation_table(models.Model):
    WORKER = models.ForeignKey(Worker_table, on_delete=models.CASCADE)
    WORK = models.ForeignKey(Work_table, on_delete=models.CASCADE)
    assigned_date = models.DateField()
    completion_date = models.DateField(null=True, blank=True)  # ✅ FIX
    status = models.CharField(max_length=100)
    
class Feedback_Rating_table(models.Model):
    FACULTY = models.ForeignKey(Faculty_table, on_delete=models.CASCADE)
    STUDENT = models.ForeignKey(Student_table, on_delete=models.CASCADE)
    feedback = models.TextField()
    rating = models.IntegerField()
    date = models.DateField()

class DataSetTable(models.Model):
    question=models.CharField(max_length=400)
    answer=models.CharField(max_length=400)
    date=models.DateField()


class Complaint_table(models.Model):
    LOGIN = models.ForeignKey(User, on_delete=models.CASCADE)
    complaint=models.CharField(max_length=100)
    reply=models.CharField(max_length=100,default="pending")
    status = models.CharField(max_length=100)
    date = models.DateField()
    type = models.CharField(max_length=100)

class ChatHistory(models.Model):
    student = models.ForeignKey('Student_table', on_delete=models.CASCADE)
    message = models.TextField()
    response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=100)


    class Meta:
        ordering = ['-timestamp']

class PasswordResetOTP(models.Model):
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)