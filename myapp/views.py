import smtplib
from datetime import datetime

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import check_password
from django.contrib.auth.models import User, Group
# User.objects.create_superuser(username="admin", password="admin123", email="admin@example.com")
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render, redirect, get_object_or_404

# Create your views here.
from myapp.models import Users, Uploads, Complaint, Forward, Log, Chat, Decoy

from django.http import HttpResponse
import logging

logger = logging.getLogger()
# logger = logging.getLogger(_name_)


def login_get(request):
    # return render(request,"login.html")
    return render(request,"new_login.html")

def login_post(request):
    username=request.POST['username']
    password=request.POST['password']
    user=authenticate(request,username=username,password=password)
    if user is not None:
        login(request,user)
        if user.is_superuser:
            return redirect('/myapp/index_get/')
        elif user.groups.filter(name='User').exists() and Users.objects.get(USER=user).status=='approved':
            return redirect('/myapp/index_get2/')
        else:
            return redirect('/myapp/login_get/')
    else:
        return redirect('/myapp/login_get/')



def index_get(request):
    return render(request,"adminpages/aindex.html")


def index_get2(request):
    # return render(request,'userpages/userindex.html')
    return render(request,'userpages/uindex.html')


def signup_get(request):
    return render(request,"adminpages/signup.html")

def signup_post(request):
    name=request.POST['name']
    gender=request.POST['gender']
    dob=request.POST['dob']
    email=request.POST['email']
    phone=request.POST['phone']
    photo=request.FILES['photo']
    place=request.POST['place']
    pin=request.POST['pincode']
    district=request.POST['district']
    state=request.POST['state']
    password=request.POST['password']
    confirmpassword=request.POST['confirmPassword']

    if password==confirmpassword:
        user =User.objects.create_user(username=email,password=password)
        user.groups.add(Group.objects.get(name='User'))

        fs=FileSystemStorage()
        date=datetime.now().strftime('%Y%m%d%H%M%S')+'.jpg'
        fs.save(date,photo)
        path=fs.url(date)



        obj=Users()
        obj.name=name
        obj.gender=gender
        obj.dob=dob
        obj.email=email
        obj.phone=phone
        obj.photo=path
        obj.place=place
        obj.pin=pin
        obj.district=district
        obj.state=state
        obj.USER=user
        obj.status="pending"
        obj.save()
        return redirect('/myapp/login_get')




def approve_user(request,id):
    Users.objects.filter(id=id).update(status='approved')
    messages.success(request,'Approved Successfully')
    return redirect('/myapp/viewuser_get/')


def reject_user(request,id):
    Users.objects.filter(id=id).update(status='rejected')
    messages.success(request,'Approval Rejected')
    return redirect('/myapp/viewuser_get/#abc')


def logs_get(request):
    a=Log.objects.all()
    return render(request, 'adminpages/logs.html',{"data":a})

def viewuser_get(request):
    a=Users.objects.all()
    return render(request, 'adminpages/viewuser.html',{"data":a})


def view_other_user_get(request):
    a=Users.objects.exclude(USER_id=request.user.id)
    return render(request, 'userpages/view_other_user.html',{"data":a})
def admin_view_uploaded_file_get(request):
    a=Uploads.objects.all()
    l=[]
    for i in a:
        if Users.objects.filter(USER=i.USERS.id).exists():
            name=Users.objects.get(USER=i.USERS.id).name
            l.append({
                'date':i.date,
                'name':name,
                'file':i.file,
                'result':i.result,


            })
        else:
            name="Admin"
            l.append({
                'date': i.date,
                'name': name,
                'file':i.file,
                'result': i.result,

            })
    return render(request,'adminpages/admin_view_uploaded_file.html',{"data":l})


def change_password_get(request):
    return render(request,'adminpages/change_password.html')

def change_password_post(request):
    password= request.POST['password']
    newpassword= request.POST['newpassword']
    confirmpassword= request.POST['confirmpassword']
    if check_password(password,request.user.password):
        if newpassword==confirmpassword:
            user=request.user
            user.set_password(newpassword)
            user.save()
            logout(request)
            messages.success(request,'password changed succsessfully')
            return redirect('/myapp/login_get')
        else:
            messages.error(request,'password do not match')
            return redirect('/myapp/change_password_get/#abc')
    else:
        messages.error(request,'current password do not match')
        return redirect('/myapp/change_password_get/#abc')

def logout_get(request):
    logout(request)
    return redirect('/myapp/login_get/')


def delete_user(request, id):
    user = get_object_or_404(Users, id=id)  # Use Users model, not User
    user.delete()
    messages.success(request, "User deleted successfully")
    return redirect('/myapp/viewuser_get/#abc')  # redirect to the view that shows all users



def viewcomplaint_get(request):
    a=Complaint.objects.all()
    return render(request, 'adminpages/viewcomplaint.html', {"data":a})


def send_replay_get(request,id):
    data=Complaint.objects.get(id=id)
    return render(request,'adminpages/sent_replay.html',{'data':data})
def send_replay_post(request):
    reply=request.POST['reply']
    id=request.POST['id']
    a=Complaint.objects.get(id=id)
    a.replay=reply
    a.status='replied'
    a.save()
    return redirect('/myapp/viewcomplaint_get/#abc')


def viewprofile_get(request):
    a=request.user
    data=Users.objects.get(USER_id=a)
    print(data,'-------------------------------------------------')
    print(a,"------------------------------------------------")
    return render(request,'viewprofile.html',{"data":data})


def edit_user_get(request):
    data=Users.objects.get(USER_id=request.user)
    print(data)
    return render(request,'userpages/edit_user.html',{"data":data})

def edit_user_post(request):
    name = request.POST['name']
    gender = request.POST['gender']
    dob = request.POST['dob']
    email = request.POST['email']
    phone = request.POST['phone']
    place = request.POST['place']
    pin = request.POST['pincode']
    district = request.POST['district']
    state = request.POST['state']
    id=request.POST['id']

    obj = Users.objects.get(id=id)


    if "photo" in request.FILES:
        photo = request.FILES['photo']
        fs = FileSystemStorage()
        date = datetime.now().strftime('%Y%m%d%H%M%S') + '.jpg'
        fs.save(date, photo)
        path = fs.url(date)
        obj.photo = path
        obj.save()

    obj.name = name
    obj.gender = gender
    obj.dob = dob
    obj.email = email
    obj.phone = phone
    obj.place = place
    obj.pin = pin
    obj.district = district
    obj.state = state
    obj.save()
    return redirect('/myapp/index_get2')



def user_change_password_get(request):
    return render(request,'userpages/change_password_user.html')

def user_change_password_post(request):
    password= request.POST['password']
    newpassword= request.POST['newpassword']
    confirmpassword= request.POST['confirmpassword']
    if check_password(password,request.user.password):
        if newpassword==confirmpassword:
            user=request.user
            user.set_password(newpassword)
            user.save()
            logout(request)
            messages.success(request,'password changed succsessfully')
            return redirect('/myapp/login_get')
        else:
            messages.error(request,'password do not match')
            return redirect('/myapp/user_change_password_get/#abc')
    else:
        messages.error(request,'current password do not match')
        return redirect('/myapp/user_change_password_get/#abc')





def sent_complaint_get(request):
    return render(request, 'userpages/sendcomplaint.html')
def sent_complaint_post(request):
    complaint= request.POST['complaint']
    a=Complaint()
    a.complaint=complaint
    a.date=datetime.now().today()
    a.replay='pending'
    a.status='pending'
    a.USERS=Users.objects.get(USER_id=request.user)
    a.save()
    messages.success(request,'complaint send succesfully')
    return redirect('/myapp/index_get2/')


def view_reply_get(request):
    a=Complaint.objects.filter(USERS__USER_id=request.user)
    return render(request,'userpages/viewreply.html',{'data':a})




def forgot_password(request):
    return render(request,'forgetpassword.html')

def forgotpassword_post(request):


    email=request.POST['email']

    if User.objects.filter(username=email).exists():

        import random
        new_pass = random.randint(00000, 99999)
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login("adaptivecybercamouflage@gmail.com", "jmed czna pzvg mrfx")  # App Password
        to = email
        subject = "Test Email"
        body = "Your new password is " + str(new_pass)
        msg = f"Subject: {subject}\n\n{body}"
        server.sendmail("s@gmail.com", to, msg)  # Disconnect from the server
        server.quit()

        user = User.objects.get(username=email)
        user.set_password(str(new_pass))
        user.save()

        return redirect('/myapp/login_get/')
    else:
        messages.warning(request, 'email not  exists')
        return redirect('/myapp/forgot_password/')


def viewreport_get(request):
    return



def file_upload_get(request):
    return render(request,'userpages/file_upload.html')
def admin_file_upload_get(request):
    return render(request,'admin_file_upload.html')

def forward_file_get(request,id):
    request.session['uid']=id
    return render(request,'userpages/forward_file.html')
# import pyAesCrypt
# def file_upload_post(request):
#     a=request.FILES['file']
#     from datetime  import datetime
#     # date=datetime.now().strftime("%Y%m%d-%H%M%S")+""
#     # fs=FileSystemStorage()
#     # fs.save(date,a)
#     # path=fs.url(date)
#     timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
#     # Step 1: Save original file temporarily in default media location
#     fs = FileSystemStorage()
#     original_filename = f"{timestamp}_{a.name}"
#     fs.save(timestamp,a)
#     path=fs.url(original_filename)
#     saved_path = fs.save(timestamp, a)
#     file_path = fs.path(saved_path)
#     # path=fs.url(timestamp)
#
#     # Step 2: Define encrypted save location
#     encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
#     os.makedirs(encrypted_dir, exist_ok=True)  # Create folder if not exists
#
#     encrypted_filename = f"{timestamp}.aes"
#     # encrypted_filename = f"{timestamp}_{a.name}.aes"
#     encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)
#
#     # Step 3: Encrypt the file
#     password = "encryptosphere-2025"
#     buffer_size = 64 * 1024
#
#     try:
#         pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
#         os.remove(file_path)  # Remove original unencrypted file
#     except Exception as e:
#         print(e)
#
#     # Step 4: Save encrypted file info to DB
#     relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"
#
#
#     u=Uploads()
#     u.date=datetime.now().today()
#     u.file=path
#     u.result='encrypted'
#     u.USERS=Users.objects.get(USER=request.user.id)
#     u.save()
#     messages.success(request,'uploaded succesfully')
#     return redirect('/myapp/file_upload_get/')

import os

# def file_upload_post(request):
#     if request.method == 'POST' and 'file' in request.FILES:
#         uploaded_file = request.FILES['file']
#         timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
#
#         # Get the original file extension (including the dot)
#         _, ext = os.path.splitext(uploaded_file.name)  # e.g. ".pdf", ".png"
#
#         # Step 1: Save original file temporarily
#         fs = FileSystemStorage()
#         original_filename = f"{timestamp}_{uploaded_file.name}"
#         saved_path = fs.save(original_filename, uploaded_file)
#         file_path = fs.path(saved_path)
#
#         # Step 2: Encrypt the file
#         encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
#         os.makedirs(encrypted_dir, exist_ok=True)
#
#         encrypted_filename = f"{timestamp}.aes"
#         encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)
#
#         password = "encryptosphere-2025"
#         buffer_size = 64 * 1024
#
#         try:
#             pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
#             os.remove(file_path)
#         except Exception as e:
#             print(e)
#             messages.error(request, 'Encryption failed.')
#             return redirect('/myapp/file_upload_get/')
#
#         relative_encrypted_path = f"/media/{original_filename}"
#
#         # Step 3: Save to DB, including original file extension
#         u = Uploads()
#         u.date = datetime.now().date()
#         u.file = relative_encrypted_path
#         u.result = 'encrypted'
#         u.file_type = ext.lower()  # save extension like '.pdf'
#         u.USERS = Users.objects.get(USER=request.user.id)
#         u.save()
#
#         messages.success(request, 'Uploaded and encrypted successfully.')
#         return redirect('/myapp/file_upload_get/')
#
#     messages.error(request, 'No file uploaded.')
#     return redirect('/myapp/file_upload_get/')


import os
from datetime import datetime
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect
from django.contrib import messages
import pyAesCrypt

from stegano import lsb
from datetime import datetime
from django.core.files.storage import FileSystemStorage
from django.contrib import messages
import pyAesCrypt
import os


def file_upload_post(request):
    if request.method == 'POST' and 'file' in request.FILES:

        uploaded_file = request.FILES['file']
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

        # Extract extension
        _, ext = os.path.splitext(uploaded_file.name)
        ext = ext.lower()

        fs = FileSystemStorage()
        original_filename = f"{timestamp}_{uploaded_file.name}"
        saved_path = fs.save(original_filename, uploaded_file)
        file_path = fs.path(saved_path)

        # -----------------------------------------
        # 1️⃣   APPLY STEGANOGRAPHY IF TXT FILE
        # -----------------------------------------
        if ext == ".txt":
            try:
                # Read content of uploaded text file
                print("hjhjhj")
                uploaded_file.seek(0)
                secret_message = uploaded_file.read().decode("utf-8")

                # Directory containing cover images
                cover_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno"

                # Load only existing valid images
                cover_images = [
                    os.path.join(cover_dir, f)
                    for f in os.listdir(cover_dir)
                    if f.lower().endswith(('.bmp'))
                ]

                if not cover_images:
                    messages.error(request, "No cover images found for steganography.")
                    return redirect('/myapp/file_upload_get/#abc')

                # Pick random cover image
                import random
                cover_image_path = random.choice(cover_images)

                # Output stego image name
                stego_filename = f"{timestamp}_stego.png"
                stego_path = os.path.join(cover_dir, stego_filename)

                # Hide secret message inside image
                from stegano import lsb
                stego_image = lsb.hide(cover_image_path, secret_message)
                stego_image.save("C:\\Users\\admin\\PycharmProjects\\cyber_camouflage\\media\\stegno\\"+stego_filename)


                # Remove original uploaded text file
                # os.remove(file_path)

                # Stego image will be encrypted
                # file_path = stego_path
                u = Uploads()
                u.date = datetime.now().date()
                u.file = fs.url(saved_path)
                u.result = 'encrypted'
                u.USERS = User.objects.get(id=request.user.id)

                # Save stego image path (relative path)
                # if ext == ".txt":
                #     u.file_type = "image-stego"
                #     u.stegimg = f"/media/stegno/{stego_filename}"
                # else:
                u.file_type = "image-stego"
                u.stegimg = f"/media/stegno/{stego_filename}"

                u.save()
                messages.success(request, "Steganography success.")
                return redirect('/myapp/file_upload_get/#abc')
            except Exception as e:
                print("Steganography Error:", e)
                messages.error(request, "Steganography failed.")
                return redirect('/myapp/file_upload_get/#abc')

        else:
            # -----------------------------------------
            # 2️⃣   AES ENCRYPTION
            # -----------------------------------------
            encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
            os.makedirs(encrypted_dir, exist_ok=True)

            encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
            encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)

            password = "encryptosphere-2025"
            buffer_size = 64 * 1024

            try:
                pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)

                # Delete original (or stego) file
                os.remove(file_path)

            except Exception as e:
                print("Encryption Error:", e)
                messages.error(request, 'Encryption failed.')
                return redirect('/myapp/file_upload_get/#abc')

            # -----------------------------------------
            # 3️⃣   SAVE TO DATABASE
            # -----------------------------------------
            relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"

            u = Uploads()
            u.date = datetime.now().date()
            u.file = relative_encrypted_path
            u.result = 'encrypted'
            u.USERS = User.objects.get(id=request.user.id)

            # Save stego image path (relative path)
            # if ext == ".txt":
            #     u.file_type = "image-stego"
            #     u.stegimg = f"/media/stegno/{stego_filename}"
            # else:
            u.file_type = ext
            u.stegimg = "empty"

            u.save()

            messages.success(request, 'Uploaded, processed and encrypted successfully.')
            return redirect('/myapp/file_upload_get/#abc')

        # messages.error(request, 'No file uploaded.')
        # return redirect('/myapp/file_upload_get/#abc')

# def file_upload_post(request):
#     if request.method == 'POST' and 'file' in request.FILES:
#
#         uploaded_file = request.FILES['file']
#         timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
#
#         # Extract extension
#         _, ext = os.path.splitext(uploaded_file.name)
#         ext = ext.lower()
#
#         fs = FileSystemStorage()
#         original_filename = f"{timestamp}_{uploaded_file.name}"
#         saved_path = fs.save(original_filename, uploaded_file)
#         file_path = fs.path(saved_path)
#
#         # -----------------------------------------
#         # 1️⃣   APPLY STEGANOGRAPHY IF TXT FILE
#         # -----------------------------------------
#         if ext == ".txt":
#             try:
#                 # Read contents of uploaded text file
#                 uploaded_file.seek(0)
#                 secret_message = uploaded_file.read().decode("utf-8")
#
#                 # Directory with cover images
#                 cover_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno"
#
#                 # Load ONLY files that actually exist
#                 cover_images = [
#                     os.path.join(cover_dir, f)
#                     for f in os.listdir(cover_dir)
#                     if f.lower().endswith(('.jpg', '.jpeg', '.png'))
#                 ]
#
#                 # If no cover images found
#                 if not cover_images:
#                     messages.error(request, "No cover images found for steganography.")
#                     return redirect('/myapp/file_upload_get/#abc')
#
#                 # Pick random cover image
#                 import random
#                 cover_image_path = random.choice(cover_images)
#
#                 # Output stego image path
#                 stego_filename = f"{timestamp}_stego.png"
#                 stego_path = os.path.join(cover_dir, stego_filename)
#
#                 # Hide message inside cover image
#                 from stegano import lsb
#                 stego_image = lsb.hide(cover_image_path, secret_message)
#                 stego_image.save(stego_path)
#
#                 # Remove original uploaded TXT file
#                 os.remove(file_path)
#
#                 # File to be encrypted is now the stego image
#                 file_path = stego_path
#
#             except Exception as e:
#                 print("Steganography Error:", e)
#                 messages.error(request, "Steganography failed.")
#                 return redirect('/myapp/file_upload_get/#abc')
#
#         # -----------------------------------------
#         # 2️⃣   ENCRYPT FILE (stego or normal)
#         # -----------------------------------------
#         encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
#         os.makedirs(encrypted_dir, exist_ok=True)
#
#         encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
#         encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)
#
#         password = "encryptosphere-2025"
#         buffer_size = 64 * 1024
#
#         try:
#             pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
#
#             # Delete source file (stego or normal)
#             os.remove(file_path)
#
#         except Exception as e:
#             print("Encryption Error:", e)
#             messages.error(request, 'Encryption failed.')
#             return redirect('/myapp/file_upload_get/#abc')
#
#         # -----------------------------------------
#         # 3️⃣   SAVE IN DATABASE
#         # -----------------------------------------
#         relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"
#
#         u = Uploads()
#         u.date = datetime.now().date()
#         u.file = relative_encrypted_path
#         u.result = 'encrypted'
#         u.USERS = User.objects.get(id=request.user.id)
#
#         # Save info about stego image
#         if ext == ".txt":
#             u.file_type = "image-stego"
#             u.stegimg = stego_path
#         else:
#             u.file_type = ext
#             u.stegimg = "empty"
#
#         u.save()
#
#         messages.success(request, 'Uploaded, processed and encrypted successfully.')
#         return redirect('/myapp/file_upload_get/#abc')
#
#     messages.error(request, 'No file uploaded.')
#     return redirect('/myapp/file_upload_get/#abc')


# def file_upload_post(request):
#     if request.method == 'POST' and 'file' in request.FILES:
#         uploaded_file = request.FILES['file']
#         timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
#
#         # Extract extension in lowercase
#         _, ext = os.path.splitext(uploaded_file.name)
#         ext = ext.lower()
#
#         fs = FileSystemStorage()
#         original_filename = f"{timestamp}_{uploaded_file.name}"
#         saved_path = fs.save(original_filename, uploaded_file)
#         file_path = fs.path(saved_path)
#
#         # ----------------------------
#         # STEP 1: IF IMAGE → APPLY STEGANOGRAPHY
#         # ----------------------------
#         # image_extensions = ['.txt']
#
#         # STEP 1: IF TXT → APPLY STEGANOGRAPHY
#         image_extensions = ['.txt']  # files to hide in images
#
#         if ext in image_extensions:
#             try:
#                 # 1️⃣ Read uploaded text file content
#                 uploaded_file.seek(0)  # Ensure file pointer is at start
#                 secret_message = uploaded_file.read().decode('utf-8')  # decode bytes to str
#
#                 # 2️⃣ Randomly select a cover image
#                 cvrimage = [
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image8.bmp",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image9.bmp",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image10.jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image12.jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image(1).jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image(2).jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image11.jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image(3).jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image(4).jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image(5).jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image(6).jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image(7).jpg",
#                     r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno\image.jpg",
#                 ]
#                 import random
#                 a = random.randint(0, len(cvrimage) - 1)
#                 file_path = cvrimage[a]  # pick random cover image
#
#                 # 3️⃣ Create stegno folder if not exists
#                 stegno_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\stegno"
#                 os.makedirs(stegno_dir, exist_ok=True)
#
#                 # 4️⃣ Output stego file path
#                 stego_filename = f"{timestamp}_stego.png"
#                 stego_path = os.path.join(stegno_dir, stego_filename)
#
#                 # 5️⃣ Hide the secret message inside the image
#                 from stegano import lsb
#                 stego_image = lsb.hide(file_path, secret_message)  # hides message
#                 stego_image.save(stego_path)  # save the stego image
#
#                 # 6️⃣ Delete cover image if needed (optional)
#                 # os.remove(file_path)
#
#                 # 7️⃣ Replace file_path for encryption
#                 file_path = stego_path
#
#             except Exception as e:
#                 print("Steganography Error:", e)
#                 messages.error(request, "Steganography failed.")
#                 return redirect('/myapp/file_upload_get/#abc')
#
#         encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
#         os.makedirs(encrypted_dir, exist_ok=True)
#
#         encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
#         encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)
#
#         password = "encryptosphere-2025"
#         buffer_size = 64 * 1024
#
#         try:
#             pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
#             os.remove(file_path)
#         except Exception as e:
#             print("Encryption Error:", e)
#             messages.error(request, 'Encryption failed.')
#             return redirect('/myapp/file_upload_get/#abc')
#
#         # ----------------------------
#         # STEP 3: SAVE TO DATABASE
#         # ----------------------------
#         relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"
#
#         u = Uploads()
#         u.date = datetime.now().date()
#         u.file = relative_encrypted_path
#         u.result = 'encrypted'
#         u.USERS = User.objects.get(id=request.user.id)
#
#         # If image → mark as stego + encrypted
#         if ext in image_extensions:
#             u.file_type = "image-stego"
#             u.stegimg=file_path
#
#             # from stegano import lsb
#             # secret_message = f"Encrypted@{timestamp}"
#             #
#             # # Output stego file path
#             # stego_path = fs.path(f"{timestamp}_stego{ext}")
#             #
#             # # Save secret message INSIDE image using LSB
#             # lsb.hide(file_path, stego_path, secret_message)
#
#
#         else:
#             u.file_type = ext
#             u.stegimg="empty"
#
#         u.save()
#
#         messages.success(request, 'Uploaded, processed and encrypted successfully.')
#         return redirect('/myapp/file_upload_get/#abc')
#
#     messages.error(request, 'No file uploaded.')
#     return redirect('/myapp/file_upload_get/#abc')


# def file_upload_post(request):
#     if request.method == 'POST' and 'file' in request.FILES:
#         uploaded_file = request.FILES['file']
#         timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
#
#         # Get the original file extension (including the dot)
#         _, ext = os.path.splitext(uploaded_file.name)  # e.g. ".pdf", ".png"
#
#         # Step 1: Save original file temporarily
#         fs = FileSystemStorage()
#         original_filename = f"{timestamp}_{uploaded_file.name}"
#         saved_path = fs.save(original_filename, uploaded_file)
#         file_path = fs.path(saved_path)
#
#         # Step 2: Encrypt the file
#         encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
#         os.makedirs(encrypted_dir, exist_ok=True)
#
#         # You can keep original filename with .aes extension for easier tracking
#         encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
#         encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)
#
#         password = "encryptosphere-2025"
#         buffer_size = 64 * 1024
#
#         try:
#             pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
#             os.remove(file_path)  # Remove original unencrypted file
#         except Exception as e:
#             print(e)
#             messages.error(request, 'Encryption failed.')
#             return redirect('/myapp/file_upload_get/#abc')
#
#         # Step 3: Save encrypted file info to DB (relative path from MEDIA_ROOT)
#         relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"
#
#         u = Uploads()
#         u.date = datetime.now().date()
#         u.file = relative_encrypted_path   # Save encrypted file path here!
#         u.result = 'encrypted'
#         # u.file_type = ext.lower()           # Save extension like '.pdf'
#         u.USERS = User.objects.get(id=request.user.id)
#         u.save()
#
#         messages.success(request, 'Uploaded and encrypted successfully.')
#         return redirect('/myapp/file_upload_get/#abc')
#
#     messages.error(request, 'No file uploaded.')
#     return redirect('/myapp/file_upload_get/#abc')
def admin_file_upload_post(request):
    if request.method == 'POST' and 'file' in request.FILES:
        uploaded_file = request.FILES['file']
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

        # Get the original file extension (including the dot)
        _, ext = os.path.splitext(uploaded_file.name)  # e.g. ".pdf", ".png"

        # Step 1: Save original file temporarily
        fs = FileSystemStorage()
        original_filename = f"{timestamp}_{uploaded_file.name}"
        saved_path = fs.save(original_filename, uploaded_file)
        file_path = fs.path(saved_path)

        # Step 2: Encrypt the file
        encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
        os.makedirs(encrypted_dir, exist_ok=True)

        # You can keep original filename with .aes extension for easier tracking
        encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
        encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)

        password = "encryptosphere-2025"
        buffer_size = 64 * 1024

        try:
            pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
            os.remove(file_path)  # Remove original unencrypted file
        except Exception as e:
            print(e)
            messages.error(request, 'Encryption failed.')
            return redirect('/myapp/admin_file_upload_get/#abc')

        # Step 3: Save encrypted file info to DB (relative path from MEDIA_ROOT)
        relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"

        u = Uploads()
        u.date = datetime.now().date()
        u.file = relative_encrypted_path   # Save encrypted file path here!
        u.result = 'encrypted'
        # u.file_type = ext.lower()           # Save extension like '.pdf'
        u.USERS = User.objects.get(id=request.user.id)
        u.save()

        messages.success(request, 'Uploaded and encrypted successfully.')
        return redirect('/myapp/admin_file_upload_get/#abc')

    messages.error(request, 'No file uploaded.')
    return redirect('/myapp/admin_file_upload_get/#abc')
from django.core.mail import send_mail

from django.conf import settings

# def forward_file_post(request):
#     if request.method == 'POST' and 'file' in request.FILES:
#         uploaded_file = request.FILES['file']
#         title = request.POST['title']
#         timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
#
#         # Get the original file extension (including the dot)
#         _, ext = os.path.splitext(uploaded_file.name)  # e.g. ".pdf", ".png"
#
#         # Step 1: Save original file temporarily
#         fs = FileSystemStorage()
#         original_filename = f"{timestamp}_{uploaded_file.name}"
#         saved_path = fs.save(original_filename, uploaded_file)
#         file_path = fs.path(saved_path)
#
#         # Step 2: Encrypt the file
#         encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
#         os.makedirs(encrypted_dir, exist_ok=True)
#
#         # You can keep original filename with .aes extension for easier tracking
#         encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
#         encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)
#
#         import bcrypt
#         import random
#         p = random.randint(00000000, 99999999)
#
#         # example password
#         password = str(p)
#
#         # converting password to array of bytes
#         bytes = password.encode('utf-8')
#
#         # generating the salt
#         salt = bcrypt.gensalt()
#
#         # Hashing the password
#         hs = bcrypt.hashpw(bytes, salt)
#
#         print(hs)
#
#         password = str(hs)
#         buffer_size = 64 * 1024
#
#         try:
#             pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
#             os.remove(file_path)  # Remove original unencrypted file
#         except Exception as e:
#             print(e)
#             messages.error(request, 'Encryption failed.')
#             return redirect(f"/myapp/forward_file_get/{request.session['uid']}#abc")
#
#         # Step 3: Save encrypted file info to DB (relative path from MEDIA_ROOT)
#         relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"
#         em = Users.objects.get(id=request.session['uid']).email
#         send_mail("secr", password, settings.EMAIL_HOST_USER, [em])
#         u = Forward()
#         u.date = datetime.now().date()
#         u.file = relative_encrypted_path  # Save encrypted file path here!
#         u.status = 'pending'
#         u.title = title  # Save extension like '.pdf'
#         u.USERS = request.user
#         u.save()
#
#         messages.success(request, 'Uploaded and encrypted successfully.')
#         return redirect(f"/myapp/forward_file_get/{request.session['uid']}#abc")
#
#     messages.error(request, 'No file uploaded.')
#     return redirect(f"/myapp/forward_file_get/{request.session['uid']}#abc")
import os
import rsa
import random
from datetime import datetime
import pyAesCrypt
from django.core.files.storage import FileSystemStorage
from django.core.mail import send_mail
from django.contrib import messages
from django.shortcuts import redirect
from .models import Forward, Users  # adjust as needed


def forward_file_post(request):
    if request.method == 'POST' and 'file' in request.FILES:
        uploaded_file = request.FILES['file']
        title = request.POST['title']
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

        # Save original uploaded file
        fs = FileSystemStorage()
        original_filename = f"{timestamp}_{uploaded_file.name}"
        saved_path = fs.save(original_filename, uploaded_file)
        file_path = fs.path(saved_path)

        # Directory for encrypted files
        encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
        os.makedirs(encrypted_dir, exist_ok=True)

        encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
        encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)

        # ------------------------------
        # 🔐 Step 1: Generate plaintext password
        # ------------------------------
        password = str(random.randint(10000000, 99999999))

        # ------------------------------
        # 🔐 Step 2: RSA Key Generation
        # ------------------------------
        public_key, private_key = rsa.newkeys(512)  # 512 or 1024

        # Encrypt password using RSA Public Key
        encrypted_password = rsa.encrypt(password.encode(), public_key)

        # OPTIONAL: Save keys for later decryption
        key_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\rsa_keys"
        os.makedirs(key_dir, exist_ok=True)

        with open(os.path.join(key_dir, f"{timestamp}_public.pem"), "wb") as f:
            f.write(public_key.save_pkcs1())

        with open(os.path.join(key_dir, f"{timestamp}_private.pem"), "wb") as f:
            f.write(private_key.save_pkcs1())

        # ------------------------------
        # 🔐 Step 3: Encrypt file using AES
        # ------------------------------
        buffer_size = 64 * 1024

        try:
            pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
            os.remove(file_path)  # delete original
        except Exception as e:
            print(e)
            messages.error(request, "Encryption failed.")
            return redirect(f"/myapp/forward_file_get/{request.session['uid']}#abc")

        # ------------------------------
        # 📧 Step 4: Send plaintext password to email
        # ------------------------------
        user_email = Users.objects.get(id=request.session['uid']).email
        u_id=Users.objects.get(id=request.session['uid']).USER.id
        send_mail(
            "File Encryption Password",
            f"Your password is: {password}",
            settings.EMAIL_HOST_USER,
            [user_email]
        )

        # ------------------------------
        # 🗄️ Step 5: Save encrypted file info
        # ------------------------------
        relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"

        forward_obj = Forward()
        forward_obj.date = datetime.now().date()
        forward_obj.file = relative_encrypted_path
        forward_obj.status = 'pending'
        forward_obj.title = title
        forward_obj.FUSERS = request.user
        forward_obj.TUSERS_id = u_id

        # forward_obj.encrypted_password = encrypted_password  # store RSA encrypted password
        forward_obj.save()

        messages.success(request, "Uploaded and encrypted successfully.")
        return redirect(f"/myapp/forward_file_get/{request.session['uid']}#abc")

    messages.error(request, "No file uploaded.")
    return redirect(f"/myapp/forward_file_get/{request.session['uid']}#abc")

from django.http import HttpResponse, FileResponse, JsonResponse
from stegano import lsb
import os

# def download_stego_text(request, id):
#     try:
#         # 1️⃣ Get the database record
#         record = Uploads.objects.get(id=id)
#
#         # 2️⃣ Ensure this entry actually contains a stego image
#         if record.stegimg == "empty" or record.file_type != "image-stego":
#             return HttpResponse("No steganography data available for this file.")
#
#         # 3️⃣ Convert relative media path to absolute file path
#         stego_image_path = os.path.join(settings.BASE_DIR, record.stegimg.lstrip('/'))
#
#         # 4️⃣ Extract hidden text
#         hidden_text = lsb.reveal(stego_image_path)
#
#         if hidden_text is None:
#             return HttpResponse("No hidden text found in the stego image.")
#
#         # 5️⃣ Prepare downloadable TXT file
#         response = HttpResponse(hidden_text, content_type='text/plain')
#         response['Content-Disposition'] = f'attachment; filename="stego_message_{id}.txt"'
#         return response
#
#     except Uploads.DoesNotExist:
#         return HttpResponse("Record not found.")
#     except Exception as e:
#         return HttpResponse(f"Error extracting hidden message: {e}")

# def download_stego_text(request, id):
#     try:
#         # Get record
#         record = Uploads.objects.get(id=id)
#
#         # Check if steg image exists
#         if record.stegimg == "empty" or record.stegimg is None:
#             return HttpResponse("No steganography data available for this file.")
#
#         # absolute path for stego image
#         stego_image_path = os.path.join(settings.BASE_DIR, record.stegimg.lstrip("/"))
#
#         # Extract hidden text
#         hidden_text = lsb.reveal(stego_image_path)
#
#         if not hidden_text:
#             return HttpResponse("No hidden text found inside the stego image.")
#
#         # Send text file as download
#         response = HttpResponse(hidden_text, content_type='text/plain')
#         response['Content-Disposition'] = f'attachment; filename="hidden_message_{id}.txt"'
#         return response
#
#     except Uploads.DoesNotExist:
#         return HttpResponse("Upload record not found.")
#     except Exception as e:
#         return HttpResponse(f"Error extracting hidden message: {e}")


def user_view_uploaded_file_get(request):
    data=Uploads.objects.filter(USERS_id=request.user.id)

    return render(request,'userpages/user_view_uploaded_file.html',{'data':data})
def user_view_forward_file_get(request):
    data=Forward.objects.filter(TUSERS_id=request.user.id)
    print(request.user.id,"uuuuuuuuuuuuuu")
    print(data)
    return render(request,'userpages/user_view_forward_file.html',{'data':data})


import os
import pyAesCrypt
from django.http import FileResponse, Http404
from django.shortcuts import render
from django.contrib import messages
from .models import Forward
from django.conf import settings


def user_view_forward_file_post(request):
    password = request.POST['pass']
    fid = request.POST['id']   # forward object ID

    try:
        data = Forward.objects.get(id=fid)
    except Forward.DoesNotExist:
        messages.error(request, "Invalid file ID.")
        return render(request, 'userpages/user_view_forward_file.html')

    # ------------------------------
    # Paths
    # ------------------------------
    encrypted_path = os.path.join(settings.BASE_DIR, data.file.strip("/"))
    # data.file contains "/media/encrypted/xxxx.aes"

    # Temporary output file
    decrypted_filename = f"decrypted_{os.path.basename(encrypted_path).replace('.aes', '')}"
    decrypted_path = os.path.join(settings.MEDIA_ROOT, "temp", decrypted_filename)

    os.makedirs(os.path.dirname(decrypted_path), exist_ok=True)

    buffer_size = 64 * 1024

    # ------------------------------
    # Attempt Decryption
    # ------------------------------
    try:
        pyAesCrypt.decryptFile(encrypted_path, decrypted_path, password, buffer_size)
    except Exception as e:
        print(e)
        messages.error(request, "Wrong password! File decryption failed.")
        return render(request, 'userpages/user_view_forward_file.html', {"data": data})

    # ------------------------------
    # Return File to User
    # ------------------------------
    try:
        file_handle = open(decrypted_path, 'rb')
        response = FileResponse(file_handle, as_attachment=True, filename=decrypted_filename)

        # Optionally delete decrypted file after sending
        # (file will be deleted automatically when FileResponse finishes)
        return response

    except Exception:
        raise Http404("Could not download file.")


# def user_view_forward_file_post(request):
#     password=request.POST['pass']
#     id=request.POST['id']
#
#     return render(request,'userpages/user_view_forward_file.html',{'data':data})

# import os
# import io
# import pyAesCrypt
# from django.http import FileResponse, Http404
# from django.conf import settings
# from .models import Uploads
#
# # Buffer size for decryption
# BUFFER_SIZE = 64 * 1024  # 64 KB
# ENCRYPTION_PASSWORD = 'encryptoshpere-2025'  # Replace with a secure method to fetch password
#
# def download_encrypted_log(request, log_id):
#     try:
#         log = Uploads.objects.get(id=log_id)
#         encrypted_path = os.path.join(settings.MEDIA_ROOT, log.file + ".aes")
#
#         print()
#
#         if not os.path.exists(encrypted_path):
#             raise Http404("Encrypted file not found.")
#
#         # In-memory file-like object to store decrypted data
#         decrypted_file = io.BytesIO()
#
#         # Decrypt into memory
#         with open(encrypted_path, 'rb') as encrypted_file:
#             try:
#                 pyAesCrypt.decryptStream(encrypted_file, decrypted_file, ENCRYPTION_PASSWORD, BUFFER_SIZE, os.path.getsize(encrypted_path))
#             except Exception as e:
#                 raise Http404("Decryption failed: " + str(e))
#
#         # Reset buffer to start
#         decrypted_file.seek(0)
#
#         # Prepare response with original file name (without .aes)
#         response = FileResponse(decrypted_file, as_attachment=True)
#         response['Content-Disposition'] = f'attachment; filename="{os.path.basename(log.file)}"'
#
#         return response
#
#     except Uploads.DoesNotExist:
#         raise Http404("Log not found")
# from django.shortcuts import redirect
# from django.core.files.storage import FileSystemStorage
# from django.contrib.auth.decorators import login_required
# from django.utils.timezone import now
# from django.http import JsonResponse
# import os
#
#
# @login_required
# def file_upload_post(request):
#     if request.method == 'POST' and 'file' in request.FILES:
#         uploaded_file = request.FILES['file']
#         timestamp = now().strftime("%Y%m%d-%H%M%S")
#
        # # Step 1: Save original file temporarily in default media location
        # fs = FileSystemStorage()
        # original_filename = f"{timestamp}_{uploaded_file.name}"
        # saved_path = fs.save(original_filename, uploaded_file)
        # file_path = fs.path(saved_path)
#
        # # Step 2: Define encrypted save location
        # encrypted_dir = r"C:\Users\admin\PycharmProjects\cyber_camouflage\media\encrypted"
        # os.makedirs(encrypted_dir, exist_ok=True)  # Create folder if not exists
        #
        # encrypted_filename = f"{timestamp}_{uploaded_file.name}.aes"
        # encrypted_file_path = os.path.join(encrypted_dir, encrypted_filename)

#         # Step 3: Encrypt the file
#         password = "encryptosphere-2025"
#         buffer_size = 64 * 1024
#
#         try:
#             pyAesCrypt.encryptFile(file_path, encrypted_file_path, password, buffer_size)
#             os.remove(file_path)  # Remove original unencrypted file
#         except Exception as e:
#             return JsonResponse({'status': 'error', 'message': f'Encryption failed: {str(e)}'}, status=500)
#
#         # Step 4: Save encrypted file info to DB
#         relative_encrypted_path = f"/media/encrypted/{encrypted_filename}"
#
#         u = Uploads()
#         u.date = now().date()
#         u.file = relative_encrypted_path
#         u.result = 'Encrypted'
#         u.USERS = Users.objects.get(USER=request.user.id)
#         u.save()
#
#         return redirect('/')  # Redirect to home or another page
#
#     return JsonResponse({'status': 'error', 'message': 'No file uploaded'}, status=400)
#
#


import os
import io
from django.conf import settings
from django.http import FileResponse, Http404
import pyAesCrypt

ENCRYPTION_PASSWORD = "encryptosphere-2025"
BUFFER_SIZE = 64 * 1024  # Must match encryption buffer size

def download_encrypted_file(request, upload_id):
    try:
        upload = Uploads.objects.get(id=upload_id)

        # upload.file contains something like "/media/encrypted/20250925_filename.pdf.aes"
        encrypted_path = os.path.join(settings.BASE_DIR, upload.file.lstrip('/').replace('/', os.sep))
        # This turns "/media/encrypted/..." into an absolute file path

        if not os.path.exists(encrypted_path):
            raise Http404("Encrypted file not found.")

        file_size = os.path.getsize(encrypted_path)
        decrypt_length = file_size - 16  # subtract AES MAC size

        decrypted_file = io.BytesIO()
        with open(encrypted_path, 'rb') as encrypted_file:
            try:
                pyAesCrypt.decryptStream(encrypted_file, decrypted_file, ENCRYPTION_PASSWORD, BUFFER_SIZE, decrypt_length)
            except Exception as e:
                raise Http404(f"Decryption failed: {e}")

        decrypted_file.seek(0)

        # Get original filename by removing ".aes" extension from encrypted file
        encrypted_filename = os.path.basename(encrypted_path)  # e.g. "20250925_filename.pdf.aes"
        original_filename = encrypted_filename[:-4]  # Remove last 4 chars ".aes"

        response = FileResponse(decrypted_file, as_attachment=True)
        response['Content-Disposition'] = f'attachment; filename="{original_filename}"'
        return response

    except Uploads.DoesNotExist:
        raise Http404("File not found")

from django.http import HttpResponse
from stegano import lsb
import os
from django.conf import settings

# def download_stego_text(request, id):
#     try:
#         record = Uploads.objects.get(id=id)
#
#         # Case 1: No stego image
#         if record.stegimg == "empty" or record.stegimg is None:
#             return HttpResponse("No hidden data available for this file.")
#
#         # Case 2: Convert relative URL '/media/stegno/xx.png' to REAL path
#         relative_path = record.stegimg.lstrip("/")
#         stego_image_path = os.path.join(settings.BASE_DIR, relative_path)
#
#         if not os.path.exists(stego_image_path):
#             return HttpResponse(f"Stego image not found on server: {stego_image_path}")
#
#         # Extract hidden text
#         hidden_text = lsb.reveal(stego_image_path)
#
#         if not hidden_text:
#             return HttpResponse("No hidden message found inside this stego image.")
#
#         # Return extracted content as a .txt file download
#         response = HttpResponse(hidden_text, content_type='text/plain')
#         response['Content-Disposition'] = f'attachment; filename="hidden_message_{id}.txt"'
#         return response
#
#     except Exception as e:
#         return HttpResponse(f"Error extracting hidden message: {e}")
def download_stego_text(request, id):
    try:
        record = Uploads.objects.get(id=id)

        if record.stegimg == "empty" or record.stegimg is None:
            return HttpResponse("No hidden data available for this file.")

        # Convert relative media path to absolute OS path
        # Remove leading slash and normalize
        relative_path = record.stegimg.lstrip("/")
        stego_image_path = os.path.normpath(os.path.join(settings.BASE_DIR, relative_path))

        # Check if file exists
        if not os.path.exists(stego_image_path):
            return HttpResponse(f"Stego image not found on server: {stego_image_path}")

        # Extract hidden text
        hidden_text = lsb.reveal(stego_image_path)
        if not hidden_text:
            return HttpResponse("No hidden message found inside this stego image.")

        # Serve as downloadable TXT
        response = HttpResponse(hidden_text, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="hidden_message_{id}.txt"'
        return response

    except Exception as e:
        return HttpResponse(f"Error extracting hidden message: {e}")



import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import base64

AES_KEY = os.environ.get("AES_KEY", "mysecretkey123456").encode()[:32]  # 32 bytes

# def encrypt_message(plain_text: str) -> str:
#     aesgcm = AESGCM(AES_KEY)
#     nonce = os.urandom(12)
#     ciphertext = aesgcm.encrypt(nonce, plain_text.encode(), None)
#     return base64.b64encode(nonce + ciphertext).decode()

def encrypt_message(plain_text: str) -> str:
    aesgcm = AESGCM(AES_KEY)
    nonce = os.urandom(12)  # required length
    ciphertext = aesgcm.encrypt(nonce, plain_text.encode(), None)
    return base64.b64encode(nonce + ciphertext).decode()


# def decrypt_message(enc_text: str) -> str:
#     raw = base64.b64decode(enc_text)
#     nonce, ciphertext = raw[:12], raw[12:]
#     aesgcm = AESGCM(AES_KEY)
#     return aesgcm.decrypt(nonce, ciphertext, None).decode()

def decrypt_message(enc_text: str) -> str:
    raw = base64.b64decode(enc_text)
    nonce = raw[:12]
    ciphertext = raw[12:]
    aesgcm = AESGCM(AES_KEY)
    return aesgcm.decrypt(nonce, ciphertext, None).decode()




def chat1(request,id):
    request.session["userid"] = id
    cid = str(request.session["userid"])
    request.session["new"] = cid
    qry = User.objects.get(id=cid)

    return render(request, "userpages/Chat.html", { 'name': qry.username, 'toid': cid})

def chat_view(request):
    fromid = request.user
    toid = request.session["userid"]
    qry = Users.objects.get(USER=request.session["userid"])

    from django.db.models import Q

    res = Chat.objects.filter(
        Q(FROMID_id=fromid.id, TOID_id=toid) |
        Q(FROMID_id=toid, TOID_id=fromid.id)
    ).order_by('id')

    l = []

    for i in res:
        try:
            decrypted_msg = decrypt_message(i.message)
        except Exception:
            decrypted_msg = "[Unable to decrypt]"

        l.append({
            "id": i.id,
            "message": decrypted_msg,   # 🔓 decrypted message
            "to": i.TOID_id,
            "date": i.date,
            "from": i.FROMID_id
        })

    return JsonResponse({
        'photo': qry.photo,
        "data": l,
        'name': qry.name,
        'toid': request.session["userid"]
    })


# def chat_view(request):
#     fromid = request.user
#     toid = request.session["userid"]
#     qry = Users.objects.get(USER=request.session["userid"])
#     from django.db.models import Q
#
#     res = Chat.objects.filter(Q(FROMID_id=fromid.id, TOID_id=toid) | Q(FROMID_id=toid, TOID_id=fromid.id)).order_by('id')
#     l = []
#
#     for i in res:
#         l.append({"id": i.id, "message": i.message, "to": i.TOID_id, "date": i.date, "from": i.FROMID_id})
#
#     return JsonResponse({'photo': qry.photo, "data": l, 'name': qry.name, 'toid': request.session["userid"]})

# def chat_send(request, msg):
#     lid = request.user
#     toid = request.session["userid"]
#     message = msg
#
#     import datetime
#     d = datetime.datetime.now().date()
#     chatobt = Chat()
#     chatobt.message = message
#     chatobt.TOID_id = toid
#     chatobt.FROMID_id = lid.id
#     chatobt.date = d
#     chatobt.save()
#
#     return JsonResponse({"status": "ok"})

def chat_send(request, msg):
    lid = request.user
    toid = request.session["userid"]

    encrypted_msg = encrypt_message(msg)

    import datetime
    d = datetime.datetime.now().date()

    chatobt = Chat()
    chatobt.message = encrypted_msg   # encrypted text
    chatobt.TOID_id = toid
    chatobt.FROMID_id = lid.id
    chatobt.date = d
    chatobt.save()

    return JsonResponse({"status": "ok"})




def decoy_admin(request):
    ip = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT')

    logger.warning(f"⚠️ Decoy URL accessed | IP: {ip} | Agent: {user_agent}")

    d=Decoy()
    from datetime import datetime
    d.date=datetime.now().today()
    d.ip=ip
    d.user_agent=user_agent
    d.save()
    return redirect("https://www.google.com/")


def decoy_user1(request):
    ip = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT')

    logger.warning(f"⚠️ Decoy URL accessed | IP: {ip} | Agent: {user_agent}")

    d = Decoy()
    from datetime import datetime
    d.date = datetime.now().today()
    d.ip = ip
    d.user_agent = user_agent
    d.save()
    return redirect("https://www.amazon.com/")

def decoy_user2(request):
    ip = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT')

    logger.warning(f"⚠️ Decoy URL accessed | IP: {ip} | Agent: {user_agent}")

    d = Decoy()
    from datetime import datetime
    d.date = datetime.now().today()
    d.ip = ip
    d.user_agent = user_agent
    d.save()
    return redirect("https://www.facebook.com/")

def decoy_user3(request):
    ip = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT')

    logger.warning(f"⚠️ Decoy URL accessed | IP: {ip} | Agent: {user_agent}")

    d = Decoy()
    from datetime import datetime
    d.date = datetime.now().today()
    d.ip = ip
    d.user_agent = user_agent
    d.save()
    return redirect("https://www.flipkart.com/")

def decoy_user4(request):
    ip = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT')

    logger.warning(f"⚠️ Decoy URL accessed | IP: {ip} | Agent: {user_agent}")

    d = Decoy()
    from datetime import datetime
    d.date = datetime.now().today()
    d.ip = ip
    d.user_agent = user_agent
    d.save()
    return redirect("https://www.instagram.com/")

    # return HttpResponse("403 Forbidden", status=403)




