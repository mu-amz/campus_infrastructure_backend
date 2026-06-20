import datetime
import random

from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.db.models import Avg
from django.http import JsonResponse
from django.shortcuts import render
from flask import redirect
from django.contrib.auth import authenticate,login
from django.contrib.auth.models import User, Group

from campus_infrastructure import settings
from .models import *
# Create your views here.


def login_get(request):
    return render(request,'Login.html')

def login_post(request):
    username=request.POST['uname']
    password=request.POST['password']
    user = authenticate(request, username=username, password=password)
    if user is not None:
        if user.groups.filter(name="Admin").exists():
            login(request, user)
            return redirect('/myapp/homeget/')
        elif user.groups.filter(name="faculty").exists():
            messages.warning(request, "Login through App!!")
            return redirect('/myapp/login_get/')
        elif user.groups.filter(name="student").exists():
            messages.warning(request, "Login through App!!")
            return redirect('/myapp/login_get/')
        elif user.groups.filter(name="worker").exists():
            messages.warning(request, "Login through App!!")
            return redirect('/myapp/login_get/')

    else:
        messages.error(request, "Invalid username or password")
        return redirect('/myapp/login_get/')

    return render(request, "Login.html")


def homeget(request):
    personal=Faculty_table.objects.all().count()+Worker_table.objects.all().count()+Student_table.objects.all().count()
    complaints=Complaint_table.objects.filter(reply='pending').count()
    resolved = anonymous_Complaint_table.objects.exclude(reply='pending').count()
    avg_rating = Feedback_Rating_table.objects.aggregate(Avg('rating'))['rating__avg'] or 0
    avg_rating = round(avg_rating, 1)
    avg_rating = f"{avg_rating:.1f}"
    return render(request,'Base.html',{'personal':personal,'complaints':complaints,'resolved':resolved,'avg_rating':avg_rating})

from .models import *


def add_department(request):
    if request.method == 'POST':
        name = request.POST.get('dept_name')
        desc = request.POST.get('description')

        # Create and save the new department object
        obj = Department_table()
        obj.dept_name = name
        obj.description = desc
        obj.save()

        # Optional: Add a success message
        messages.success(request, "Department added successfully!")

        # Redirect back to the view page
        return redirect('/myapp/view_department/')

    # GET METHOD: Triggered when the user first visits the page
    return render(request, 'Add Department.html')

def view_department(request):
    departments = Department_table.objects.all()
    return render(request, 'view Department.html', {'departments': departments})

def view_faculty(request):
    faculties = Faculty_table.objects.all()
    return render(request, 'view Faculty.html', {'faculties': faculties})


def add_faculty(request):
    all_depts = Department_table.objects.all()
    if request.method == 'POST':
        # 1. Match names with HTML input 'name' attributes
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        photo = request.FILES.get('photo')
        dept_id = request.POST.get('department')  # From <select name="department">
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            data={
                'name':name,
                'phone':phone,
                'email':email,
                'department':dept_id,
            }
            return render(request, 'Add faculty.html', {'departments': all_depts,'data':data})
        if User.objects.filter(email=email).exists():
            messages.error(request, "An Account with this mail exists!")
            data = {
                'name': name,
                'phone': phone,
                'email': email,
                'department': dept_id,
            }
            return render(request, 'Add faculty.html', {'departments': all_depts, 'data': data})

        user = User.objects.create(username=username, password=make_password(password),email=email)

        group, created = Group.objects.get_or_create(name="faculty")
        user.groups.add(group)
        user.save()

        obj = Faculty_table()
        obj.name = name
        obj.phone = phone
        obj.email = email
        obj.photo = photo
        obj.DEPARTMENT_id = dept_id
        obj.LOGIN = user
        obj.save()

        messages.success(request, "Faculty added successfully!")
        return redirect('/myapp/view_faculty/')


    return render(request, 'Add faculty.html', {'departments': all_depts})

def view_worker(request):
    a=Worker_table.objects.all()
    return render(request, 'view Worker.html', {'workers': a})




def add_worker(request):
    if request.method == 'POST':
        # 1. Extract data from the POST request
        name = request.POST.get('name')
        w_type = request.POST.get('work_type')
        phone = request.POST.get('phone')
        place = request.POST.get('place')
        email = request.POST.get('email')
        photo = request.FILES.get('photo')
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            data = {
                'name': name,
                'phone': phone,
                'email': email,
                'place': place,
                'w_type': w_type,
            }
            return render(request, "Add Worker.html",{'data':data})
        if User.objects.filter(email=email).exists():
            messages.error(request, "An Account with this mail exists!")
            data = {
                'name': name,
                'phone': phone,
                'email': email,
                'place': place,
                'w_type': w_type,
            }
            return render(request, "Add Worker.html",{'data':data})

        try:
            # 3. Create the Auth User
            user = User.objects.create(username=username, password=make_password(password),email=email)

            # Optional: Assign to a 'Worker' group
            group, created = Group.objects.get_or_create(name="worker")
            user.groups.add(group)
            user.save()

            # 4. Create the Worker Profile
            worker = Worker_table()
            worker.LOGIN = user
            worker.name = name
            worker.work_type = w_type
            worker.phone = phone
            worker.place = place
            worker.email = email
            worker.photo = photo
            worker.save()

            messages.success(request, "Worker added successfully!")
            return redirect('/myapp/view_worker/')

        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            return redirect('/myapp/add_worker/')

    return render(request, "Add Worker.html")



def view_complaints(request):
    a=Complaint_table.objects.all()
    return render(request, 'complaint.html', {'complaints': a})

def ReplyComplaint(request,id):
    reply=request.POST['reply']
    ob=Complaint_table.objects.get(id=id)
    ob.reply = reply
    ob.status='Replied'
    ob.save()
    return redirect('/myapp/view_complaints/')

def view_feedback(request):
    a=Feedback_Rating_table.objects.all()
    return render(request, 'feedback.html', {'feedback': a})


def edit_worker(request, id):
    a = Worker_table.objects.get(id=id)
    return render(request, "Edit Worker.html", {"data": a})


def edit_worker_post(request, id):
    name = request.POST.get('name')
    w_type = request.POST.get('work_type')
    phone = request.POST.get('phone')
    place = request.POST.get('place')
    email = request.POST.get('email')

    obj = Worker_table.objects.get(id=id)

    # 2. Update fields
    obj.name = name
    obj.work_type = w_type
    obj.phone = phone
    obj.place = place
    obj.email = email

    if 'photo' in request.FILES:
        obj.photo = request.FILES['photo']

    obj.save()

    messages.success(request, "Worker updated successfully")
    return redirect('/myapp/view_worker/')

def delete_worker(request, id):
    obj = Worker_table.objects.get(id=id)
    User.objects.get(id=obj.LOGIN.id).delete()
    messages.success(request, "Worker deleted successfully")
    return redirect('/myapp/view_worker/')


def edit_faculty(request, id):
    faculty = Faculty_table.objects.get(id=id)
    departments = Department_table.objects.all()
    return render(request, "edit faculty.html", {
        "data": faculty,
        "departments": departments
    })


def edit_faculty_post(request, id):
    # 1. Get the data from form
    name = request.POST.get('name')
    dept_id = request.POST.get('department')
    email = request.POST.get('email')
    phone = request.POST.get('phone')
    username = request.POST.get('username')

    # 2. Update the Faculty Record
    obj = Faculty_table.objects.get(id=id)
    obj.name = name
    obj.DEPARTMENT = Department_table.objects.get(id=dept_id)
    obj.email = email
    obj.phone = phone

    # Update photo only if a new one is uploaded
    if 'photo' in request.FILES:
        obj.photo = request.FILES['photo']

    obj.save()

    # 3. Update the associated User (Username)
    if User.objects.get(id=obj.LOGIN.id).username == username:
        pass
    elif User.objects.filter(username=username).exists():
        messages.error(request, "Username already taken!")
        return redirect('/myapp/view_faculty/')
    user = obj.LOGIN
    user.username = username
    user.save()

    messages.success(request, "Faculty updated successfully!")
    return redirect('/myapp/view_faculty/')

def delete_faculty(request, id):
    obj = Faculty_table.objects.get(id=id)
    User.objects.get(id=obj.LOGIN.id).delete()
    messages.success(request, "Faculty deleted successfully!")
    return redirect('/myapp/view_faculty/')


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Department_table


def edit_dept(request, id):
    dept = Department_table.objects.get(id=id)
    return render(request, "editdept.html", {"data": dept})


def edit_dept_post(request, id):
    if request.method == "POST":
        name = request.POST.get('dept_name')
        desc = request.POST.get('description')

        try:
            obj = Department_table.objects.get(id=id)

            obj.dept_name = name
            obj.description = desc
            obj.save()

            messages.success(request, "Department updated successfully!")
            return redirect('/myapp/view_department/')  # Redirect to your department list page

        except Exception as e:
            messages.error(request, f"Error updating department: {str(e)}")
            return redirect(f'/myapp/edit_dept/{id}')

    return redirect('/myapp/view_department/')

def delete_dept(request, id):
    obj = Department_table.objects.get(id=id)
    obj.delete()
    messages.success(request, "Department deleted successfully!")
    return redirect('/myapp/view_department/')



def DatasetView(request):
    ob=DataSetTable.objects.all()
    return render(request,'manage_dataset.html',{'data':ob})

def AddDataSet(request):
    question=request.POST['question']
    answer=request.POST['answer']
    ob=DataSetTable()
    ob.question=question
    ob.answer=answer
    ob.date=datetime.datetime.today()
    ob.save()
    return redirect('/myapp/DatasetView/')

def EditDataSet(request,id):
    question = request.POST['question']
    answer = request.POST['answer']
    ob = DataSetTable.objects.get(id=id)
    ob.question = question
    ob.answer = answer
    ob.date = datetime.datetime.today()
    ob.save()
    return redirect('/myapp/DatasetView/')

def DeletedataSet(request,id):
    DataSetTable.objects.get(id=id).delete()
    return redirect('/myapp/DatasetView/')

def AdminViewWorkStatus(request):
    data = Work_Allocation_table.objects.select_related(
        'WORKER',
        'WORK',
        'WORK__ACT'
    )

    print("WORK COUNT:", data.count())  # 👈 ADD THIS

    return render(request, 'view_work_status.html', {'data': data})

def AdminReplyAnonymousComplaint(request,id):
    reply=request.POST['reply']
    ob=anonymous_Complaint_table.objects.get(id=id)
    ob.reply = reply
    ob.save()
    return redirect('/myapp/AdminViewWorkStatus/')



########################Faculty########################

def and_login(request):
    username = request.POST['username']
    password = request.POST.get('password')
    if not username or not password:
        return JsonResponse({"status": "no"})
    user = authenticate(request, username=username, password=password)
    if user is not None:
        if user.groups.filter(name="faculty"):
            return JsonResponse({"status": "ok", "lid": user.id, "type": "Faculty"})
        elif user.groups.filter(name="student"):
            return JsonResponse({"status": "ok","lid":user.id, "type": "Student"})
        elif user.groups.filter(name="worker"):
            return JsonResponse({"status": "ok","lid":user.id, "type": "Worker"})
        else:
            return JsonResponse({"status": "no"})
    else:
        return JsonResponse({"status": "no"})



from django.http import JsonResponse
from .models import Faculty_table

def View_profile_faculty(request):
    try:
        lid = request.POST.get('lid')
        if not lid:
            return JsonResponse({"status": "error", "msg": "Session Expired. Please Login again."})

        # Fetch faculty record based on the Login ID
        faculty = Faculty_table.objects.get(LOGIN_id=lid)

        return JsonResponse({
            "status": "ok",
            "name": str(faculty.name),
            "phone": str(faculty.phone),
            "email": str(faculty.email),
            "department": faculty.DEPARTMENT.dept_name if faculty.DEPARTMENT else "N/A",
            "photo": faculty.photo.url if faculty.photo else ""
        })
    except Faculty_table.DoesNotExist:
        return JsonResponse({"status": "error", "msg": "Faculty record not found"})
    except Exception as e:
        return JsonResponse({"status": "error", "msg": str(e)})



def add_student(request):
    if request.method == 'GET':
        try:
            departments = Department_table.objects.all()
            dept_list = [{
                'id': d.id,
                'dept_name': d.dept_name,
                'description': d.description
            } for d in departments]

            return JsonResponse({"status": "ok", "data": dept_list})
        except Exception as e:
            return JsonResponse({"status": "error", "msg": str(e)})

        # --- POST: Add New Student ---
    elif request.method == 'POST':
        try:
            name = request.POST.get('name')
            enroll_no = request.POST.get('enrollment_no')
            place = request.POST.get('place')
            phone = request.POST.get('phone')
            dept_id = request.POST.get('department_id')
            username = request.POST.get('username')
            password = request.POST.get('password')
            photo = request.FILES.get('photo')

            if User.objects.filter(username=username).exists():
                return JsonResponse({"status": "exists", "msg": "Username already taken"})

            # User & Group Creation
            user = User.objects.create(username=username, password=make_password(password))
            group, _ = Group.objects.get_or_create(name="Student")
            user.groups.add(group)
            user.save()

            # Student Record Saving
            obj = Student_table()
            obj.LOGIN = user
            obj.DEPARTMENT = Department_table.objects.get(id=dept_id)
            obj.name = name
            obj.enrollment_no = enroll_no
            obj.place = place
            obj.phone = phone
            obj.photo = photo
            obj.save()

            return JsonResponse({"status": "ok", "msg": "Student registered successfully"})

        except Exception as e:
            return JsonResponse({"status": "error", "msg": str(e)})

    return JsonResponse({"status": "invalid_method"}, status=405)



def view_students(request):
    try:
        # Fetch all students
        students = Student_table.objects.all()

        student_list = []
        for s in students:
            student_list.append({
                "id": s.id,
                "name": s.name,
                "enrollment_no": s.enrollment_no,
                "place": s.place,
                "phone": str(s.phone),  # Convert BigInt to string for JSON safety
                "dept_name": s.DEPARTMENT.dept_name,
                # Construct absolute URL for the photo
                "photo": request.build_absolute_uri(s.photo.url) if s.photo else ""
            })

        return JsonResponse({"status": "ok", "data": student_list})

    except Exception as e:
        return JsonResponse({"status": "error", "msg": str(e)})





def edit_student(request):
    if request.method == 'POST':
        try:
            # 1. Get the primary key of the student to be edited
            student_id = request.POST.get('student_id')

            # 2. Fetch the existing student record
            obj = Student_table.objects.get(id=student_id)
            user_obj = obj.LOGIN  # Associated Auth User

            # 3. Extract updated text data
            name = request.POST.get('name')
            enroll_no = request.POST.get('enrollment_no')
            place = request.POST.get('place')
            phone = request.POST.get('phone')
            dept_id = request.POST.get('department_id')
            username = request.POST.get('username')

            # 4. Check if new username is already taken by another user
            if User.objects.filter(username=username).exclude(id=user_obj.id).exists():
                return JsonResponse({"status": "exists", "msg": "Username already taken"})

            # 5. Update Auth User
            user_obj.username = username
            user_obj.save()

            # 6. Update Student Profile
            obj.name = name
            obj.enrollment_no = enroll_no
            obj.place = place
            obj.phone = phone
            obj.DEPARTMENT = Department_table.objects.get(id=dept_id)

            # 7. Update photo only if a new file is sent
            if 'photo' in request.FILES:
                obj.photo = request.FILES['photo']

            obj.save()

            return JsonResponse({"status": "ok", "msg": "Student updated successfully"})

        except Student_table.DoesNotExist:
            return JsonResponse({"status": "error", "msg": "Student record not found"})
        except Exception as e:
            return JsonResponse({"status": "error", "msg": str(e)})

    return JsonResponse({"status": "invalid_method"}, status=405)

def delete_student(request):
    id=request.POST.get('id')
    ob=Student_table.objects.get(id=id)
    User.objects.get(id=ob.LOGIN.id).delete()
    return JsonResponse({"status": "ok", "msg": "Student deleted successfully"})



def view_student_feedback(request):
    lid=request.POST['lid']
    feedbacks = Feedback_Rating_table.objects.filter(FACULTY_id=lid).order_by('-date')

    data_list = []
    for f in feedbacks:
        data_list.append({
            "id": f.id,
            "faculty_name": f.FACULTY.name,
            "faculty_dept": f.FACULTY.DEPARTMENT.dept_name,
            "student_name": f.STUDENT.name,
            "feedback": f.feedback,
            "rating": f.rating,
            "date": f.date.strftime("%Y-%m-%d")
        })
 
    return JsonResponse({"status": "ok", "data": data_list})


def send_complaint(request):
    complaint = request.POST['complaint']
    lid = request.POST['lid']
    a =Complaint_table()
    a.LOGIN = User.objects.get(id=lid)
    a.complaint = complaint
    a.reply='pending'
    a.date = datetime.datetime.now().today()
    a.type='faculty'
    a.status='pending'
    a.save()
    return JsonResponse({"status": "ok", "msg": "Complaint sent successfully"})

def view_reply(request):
    lid = request.POST['lid']
    a=Complaint_table.objects.filter(LOGIN__id=lid)
    l=[]
    for i in a:
        l.append({"id":str(i.id),
                  "complaint":str(i.complaint),
                  "reply":str(i.reply),
                  "date":str(i.date),
                  "type":str(i.type),
                  "status":str(i.status),
                  })
    return JsonResponse({"status": "ok", "data": l})



def FacultyUpdateProfile(request):
    lid=request.POST['lid']
    name = request.POST.get('name')
    email = request.POST.get('email')
    phone = request.POST.get('phone')

    obj = Faculty_table.objects.get(LOGIN__id=lid)
    obj.name = name
    obj.email = email
    obj.phone = phone

    if 'photo' in request.FILES:
        obj.photo = request.FILES['photo']

    obj.save()
    return JsonResponse({'status': 'ok', 'msg': 'Profile updated successfully'})

def ViewMyFeedback(request):
    lid=request.POST['lid']
    ob=Feedback_Rating_table.objects.filter(FACULTY__LOGIN__id=lid)
    mdata = []
    for i in ob:
        data={
            "student": str(i.STUDENT.name),
            "feedback": str(i.feedback),
            "date": str(i.date),
            "rating": str(i.rating),
        }
        mdata.append(data)
    return JsonResponse({"status": "ok", "data": mdata})


def FacultyViewAnonymousComplaint(request):
    lid = request.POST['lid']
    ob=anonymous_Complaint_table.objects.filter(FACULTY__LOGIN__id=lid).order_by('-id')
    mdata=[]
    for i in ob:
        data={
            'id':i.id,
            'complaint':i.complaint,
            'reply':i.reply,
            'date':i.date,
            'status':i.status,
            'image':i.image.url,
        }
        mdata.append(data)
    return JsonResponse({"status": "ok", "data": mdata})

from datetime import date
from django.http import JsonResponse
from myapp.models import (
    Work_Allocation_table,
    Worker_table,
    Work_table,
    anonymous_Complaint_table
)
from .worker_allocation import analyze_complaint


def UpdateStatus(request):
    aid = request.POST['aid']
    status = request.POST['status']

    complaint = anonymous_Complaint_table.objects.get(id=aid)
    complaint.status = status
    complaint.save()

    if status.lower() == "accepted":

        if not Work_table.objects.filter(ACT=complaint).exists():

            work_type, work_place, description = analyze_complaint(
                complaint.complaint,
                complaint.image
            )

            work = Work_table.objects.create(
                ACT=complaint,
                work_description=description[:100],
                work_type=work_type,
                work_place=work_place
            )

            worker = Worker_table.objects.filter(
                work_type__iexact=work_type
            ).first()

            if worker:
                Work_Allocation_table.objects.create(
                    WORKER=worker,
                    WORK=work,
                    assigned_date=date.today(),
                    completion_date=None,
                    status="Assigned"
                )

    return JsonResponse({"status": "ok"})



###################Student#######################

def stud_view_profile(request):
    lid = request.POST['lid']
    a=Student_table.objects.get(LOGIN_id=lid)
    return JsonResponse({"status": "ok",
                         "name":a.name,
                         "enrollment_no":a.enrollment_no,
                         "place":a.place,
                         "phone":a.phone,
                         "department":a.DEPARTMENT.dept_name,
                         "photo":a.photo.url
                         })

def StudentUpdateProfile(request):
    lid = request.POST['lid']
    name = request.POST.get('name')
    place = request.POST.get('place')
    phone = request.POST.get('phone')

    obj = Student_table.objects.get(LOGIN__id=lid)
    obj.name = name
    obj.place = place
    obj.phone = phone

    if 'photo' in request.FILES:
        obj.photo = request.FILES['photo']

    obj.save()
    return JsonResponse({'status': 'ok', 'msg': 'Profile updated successfully'})

def student_send_complaint(request):
    complaint = request.POST['complaint']
    lid = request.POST['lid']
    a =Complaint_table()
    a.LOGIN = User.objects.get(id=lid)
    a.complaint = complaint
    a.reply='pending'
    a.date = datetime.datetime.now().today()
    a.type='student'
    a.status='pending'
    a.save()
    return JsonResponse({"status": "ok", "msg": "Complaint sent successfully"})

def student_view_reply(request):
    lid = request.POST['lid']
    a=Complaint_table.objects.filter(LOGIN__id=lid)
    l=[]
    for i in a:
        l.append({"id":str(i.id),
                  "complaint":str(i.complaint),
                  "reply":str(i.reply),
                  "date":str(i.date),
                  "status":str(i.status),
                  })
    return JsonResponse({"status": "ok", "data": l})

def ViewFaculties(request):
    lid = request.POST['lid']
    student=Student_table.objects.get(LOGIN__id=lid)
    faculties = Faculty_table.objects.filter(DEPARTMENT__id=student.DEPARTMENT.id)
    mdata = []
    for i in faculties:
        data={
            'id':i.id,
            'name':i.name,
            'phone':i.phone,
            'email':i.email,
            'photo':i.photo.url,
        }
        mdata.append(data)
    return JsonResponse({"status": "ok", "data": mdata})


def ViewFacultyFeedback(request):
    fid = request.POST['fid']
    feedback = Feedback_Rating_table.objects.filter(FACULTY__id=fid)
    mdata = []
    for i in feedback:
        data={
            'id':i.id,
            'student':i.STUDENT.name,
            'feedback':i.feedback,
            'rating':i.rating,
            'date':i.date,
            'photo':i.STUDENT.photo.url,
        }
        mdata.append(data)
    return JsonResponse({"status": "ok", "data": mdata})

def SendFacultyFeedback(request):
    fid = request.POST['fid']
    lid = request.POST['lid']
    feedback = request.POST['feedback']
    rating = request.POST['rating']
    ob=Feedback_Rating_table()
    ob.STUDENT=Student_table.objects.get(LOGIN__id=lid)
    ob.FACULTY=Faculty_table.objects.get(id=fid)
    ob.feedback=feedback
    ob.rating=rating
    ob.date=datetime.datetime.today()
    ob.save()
    return JsonResponse({"status": "ok"})

import hashlib
def hash_lid(lid):
    return hashlib.sha256(lid.encode()).hexdigest()

def SendAnonymousComplaint(request):
    lid = request.POST['lid']
    fid = request.POST['fid']
    complaint = request.POST['complaint']
    image = request.FILES['image']
    ob=anonymous_Complaint_table()
    ob.STUDENT=hash_lid(lid)
    ob.FACULTY=Faculty_table.objects.get(id=fid)
    ob.complaint=complaint
    ob.image=image
    ob.save()
    return JsonResponse({"status": "ok"})

def SendAnonymousComplaintFaculty(request):
    lid = request.POST['lid']
    fid = request.POST['fid']
    complaint = request.POST['complaint']
    image = request.FILES['image']
    ob=anonymous_Complaint_table()
    ob.STUDENT=hash_lid(lid)
    ob.FACULTY=Faculty_table.objects.get(LOGIN__id=fid)
    ob.complaint=complaint
    ob.image=image
    ob.save()
    return JsonResponse({"status": "ok"})

def ViewAnonymousComplaint(request):
    lid = request.POST['lid']
    ob=anonymous_Complaint_table.objects.filter(STUDENT=hash_lid(lid))
    mdata=[]
    for i in ob:
        data={
            'id':i.id,
            'complaint':i.complaint,
            'reply':i.reply,
            'date':i.date,
            'status':i.status,
            'image':i.image.url,
        }
        mdata.append(data)
    return JsonResponse({"status": "ok", "data": mdata})


from django.http import JsonResponse

def WorkerViewAssignedWork(request):
    lid = request.POST['lid']

    allocations = Work_Allocation_table.objects.select_related(
        'WORK',
        'WORK__ACT',
        'WORKER'
    ).filter(WORKER__LOGIN__id=lid).order_by('-id')

    data = []

    for i in allocations:
        data.append({
            "allocation_id": i.id,
            "status": i.status,
            "assigned_date": i.assigned_date,
            "completion_date": i.completion_date,

            # Worker
            "worker_name": i.WORKER.name,
            "worker_phone": i.WORKER.phone,

            # Work
            "work_type": i.WORK.work_type,
            "work_place": i.WORK.work_place,
            "work_description": i.WORK.work_description,

            # Complaint
            "complaint": i.WORK.ACT.complaint,
            "complaint_date": i.WORK.ACT.date,
            "is_anonymous": i.WORK.ACT.is_anonymous,

            # Image
            "image": i.WORK.ACT.image.url if i.WORK.ACT.image else ""
        })

    return JsonResponse({
        "status": "ok",
        "data": data
    })

def UpdateWorkStatus(request):
    aid=request.POST['allocation_id']
    ob=Work_Allocation_table.objects.get(id=aid)
    if 'completion_date' in request.POST:
        completion_date = request.POST['completion_date']
        ob.completion_date=completion_date
    if 'status' in request.POST:
        status = request.POST['status']
        ob.status = status
    ob.save()
    return JsonResponse({"status": "ok"})

def WorkerProfile(request):
    lid = request.POST['lid']
    ob=Worker_table.objects.get(LOGIN__id=lid)
    data={
        'name':ob.name,
        'email':ob.email,
        'photo':ob.photo.url,
    }
    return JsonResponse({"status": "ok", "data": data})




#######################forgotpassword###########################


def forgotpasswordflutter(request):
    email = request.POST['email']
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Email not found'})

    otp = random.randint(100000, 999999)
    PasswordResetOTP.objects.create(email=email, otp=otp)

    send_mail('Your Verification Code',
              f'Your verification code is {otp}',
              settings.EMAIL_HOST_USER,
              [email],
              fail_silently=False)
    return JsonResponse({'status': 'ok', 'message': 'OTP sent'})


def verifyOtpflutterPost(request):
    email = request.POST['email']
    entered_otp = request.POST['entered_otp']
    otp_obj = PasswordResetOTP.objects.filter(email=email).latest('created_at')
    if otp_obj.otp == entered_otp:
        return JsonResponse({'status': 'ok'})
    else:
        return JsonResponse({'status': 'error'})


def changePasswordflutter(request):
    email = request.POST['email']
    newpassword = request.POST['newPassword']
    confirmPassword = request.POST['confirmPassword']
    if newpassword == confirmPassword:
        try:
            user = User.objects.get(email=email)
            user.set_password(confirmPassword)
            user.save()
            return JsonResponse({'status': 'ok'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'User not found'})
    else:
        return JsonResponse({'status': 'error', 'message': 'Passwords do not match'})

