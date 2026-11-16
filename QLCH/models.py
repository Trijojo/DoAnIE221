# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Khachhang(models.Model):
    makh = models.CharField(db_column='MAKH', primary_key=True, max_length=4, blank=True)  # Field name made lowercase.
    hoten = models.CharField(db_column='HOTEN', max_length=40, blank=True, null=True)  # Field name made lowercase.
    dchi = models.CharField(db_column='DCHI', max_length=50, blank=True, null=True)  # Field name made lowercase.
    sodt = models.CharField(db_column='SODT', max_length=20, blank=True, null=True)  # Field name made lowercase.
    ngsinh = models.TextField(db_column='NGSINH', blank=True, null=True)  # Field name made lowercase. This field type is a guess.
    doanhso = models.TextField(db_column='DOANHSO', blank=True, null=True)  # Field name made lowercase. This field type is a guess.
    ngdk = models.TextField(db_column='NGDK', blank=True, null=True)  # Field name made lowercase. This field type is a guess.

    class Meta:
        managed = False
        db_table = 'KHACHHANG'


class Nhanvien(models.Model):
    manv = models.CharField(db_column='MANV', primary_key=True, max_length=4, blank=True)  # Field name made lowercase.
    hoten = models.CharField(db_column='HOTEN', max_length=40, blank=True, null=True)  # Field name made lowercase.
    sodt = models.CharField(db_column='SODT', max_length=20, blank=True, null=True)  # Field name made lowercase.
    ngvl = models.TextField(db_column='NGVL', blank=True, null=True)  # Field name made lowercase. This field type is a guess.

    class Meta:
        managed = False
        db_table = 'NHANVIEN'


class Sanpham(models.Model):
    masp = models.CharField(db_column='MASP', primary_key=True, max_length=4)  # Field name made lowercase.
    tensp = models.CharField(db_column='TENSP', max_length=40)  # Field name made lowercase.
    dvt = models.CharField(db_column='DVT', max_length=20)  # Field name made lowercase.
    nuocsx = models.CharField(db_column='NUOCSX', max_length=40)  # Field name made lowercase.
    gia = models.IntegerField(db_column='GIA', blank=True)  # Field name made lowercase. This field type is a guess.

    class Meta:
        managed = False
        db_table = 'SANPHAM'


class Hoadon(models.Model):
    sohd = models.CharField(db_column='SOHD', primary_key=True, max_length=4)
    nghd = models.DateField(db_column='NGHD', blank=True, null=True)
    makh = models.CharField(db_column='MAKH', max_length=4, blank=True, null=True)
    manv = models.CharField(db_column='MANV', max_length=4, blank=True, null=True)
    trigia = models.IntegerField(db_column='TRIGIA', blank=True, null=True)
    class Meta:
        managed = False
        db_table = 'HOADON'
    def __str__(self):
        return self.sohd


class Cthd(models.Model):
    sohd = models.CharField(db_column='SOHD', max_length=4, blank=True)  # Field name made lowercase.
    masp = models.CharField(db_column='MASP', max_length=4, blank=True, null=True)  # Field name made lowercase.
    sl = models.IntegerField(db_column='SL', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'CTHD'


class Taikhoan(models.Model):
    matk = models.AutoField(db_column='MATK', primary_key=True)
    makh = models.ForeignKey(Khachhang, on_delete=models.DO_NOTHING, db_column='MAKH', blank=True, null=True)
    tendn = models.CharField(db_column='TENDN', max_length=50, unique=True)
    matkhau = models.CharField(db_column='MATKHAU', max_length=255)
    vaitro = models.CharField(db_column='VAITRO', max_length=10, default='USER')
    trangthai = models.BooleanField(db_column='TRANGTHAI', default=True)

    class Meta:
        managed = False
        db_table = 'TAIKHOAN'

    def __str__(self):
        return self.tendn