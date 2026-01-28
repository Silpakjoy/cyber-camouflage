from django.contrib.auth.models import User
from django.db import models

# Create your models here.



class Users(models.Model):
    name=models.CharField(max_length=100)
    dob=models.DateField()
    gender=models.CharField(max_length=100)
    email=models.CharField(max_length=100)
    phone=models.CharField(max_length=100)
    photo=models.CharField(max_length=100)
    place=models.CharField(max_length=100)
    pin=models.CharField(max_length=100)
    district=models.CharField(max_length=100)
    state=models.CharField(max_length=100)
    status=models.CharField(max_length=100)
    USER=models.OneToOneField(User,on_delete=models.CASCADE)


class Uploads(models.Model):
    date=models.DateField()
    file=models.CharField(max_length=500)
    result=models.CharField(max_length=100)
    stegimg=models.CharField(max_length=500)
    USERS=models.ForeignKey(User,on_delete=models.CASCADE)

class Complaint(models.Model):
    date=models.DateField()
    complaint=models.CharField(max_length=100)
    replay=models.CharField(max_length=100)
    status=models.CharField(max_length=100)
    USERS=models.ForeignKey(Users,on_delete=models.CASCADE)




class Forward(models.Model):
    date=models.DateField()
    title=models.CharField(max_length=500,default='')
    file=models.CharField(max_length=500)
    # result=models.CharField(max_length=100)
    status=models.CharField(max_length=500)
    FUSERS=models.ForeignKey(User,on_delete=models.CASCADE,related_name="fuser")
    TUSERS=models.ForeignKey(User,on_delete=models.CASCADE,related_name="tuser")


class Log(models.Model):
    date=models.DateField()
    ip=models.CharField(max_length=500)
    result=models.CharField(max_length=1500)
    USER=models.ForeignKey(User,on_delete=models.CASCADE)


class Chat(models.Model):
    FROMID=models.ForeignKey(User,on_delete=models.CASCADE,related_name="frmuser")
    TOID=models.ForeignKey(User,on_delete=models.CASCADE,related_name="touser")
    date=models.DateField()
    message=models.CharField(max_length=2000)


class Decoy(models.Model):
    date=models.DateField()
    ip=models.CharField(max_length=500)
    user_agent=models.CharField(max_length=500)


