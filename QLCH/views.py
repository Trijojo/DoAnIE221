from django.shortcuts import render
from django.http import HttpResponse
# Create your views here.
from rest_framework import status
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password,check_password
from django.db import IntegrityError
from django.core import signing
from . import serializers
from .models import Sanpham, Khachhang, Nhanvien, Cthd, Hoadon, Taikhoan
from .serializers import SanPhamSerializer,KhachHangSerializer,NhanvienSerializer,HoadonSerializer,CthdSerializer
from .permission import *
@api_view(['GET','POST'])
@permission_classes([IsAdminOrReadOnly])
def danh_sach_san_pham(request):
    if request.method == 'GET':
        san_pham = Sanpham.objects.all()
        serializer = SanPhamSerializer(san_pham, many=True)
        return Response(serializer.data)
    serializer = SanPhamSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data,status=status.HTTP_201_CREATED)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','PUT','DELETE'])
@permission_classes([IsAdminOrReadOnly])
def chi_tiet_san_pham(request,MASP):
    try:
        san_pham=Sanpham.objects.get(pk=MASP)
    except Sanpham.DoesNotExist:
        return Response({'error':'Sản phẩm không tồn tại'},status=status.HTTP_404_NOT_FOUND)
    if request.method == 'GET':
        serializer = SanPhamSerializer(san_pham)
        return Response(serializer.data)
    if request.method == 'PUT':
        serializer = SanPhamSerializer(san_pham, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    if request.method == 'DELETE':
        if Sanpham.objects.filter(pk=MASP).exists():
            san_pham.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET','POST'])
def danh_sach_khach_hang(request):
    if request.method == 'GET':
        khach_hang=Khachhang.objects.all()
        serializer= KhachHangSerializer(khach_hang, many=True)
        return Response(serializer.data)
    serializer = KhachHangSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','PUT','DELETE'])
def chi_tiet_khach_hang(request,MAKH):
    try:
        khach_hang=Khachhang.objects.get(pk=MAKH)
    except Khachhang.DoesNotExist:
        return Response({'error':'Khách hàng không tồn tại'},status=status.HTTP_404_NOT_FOUND)
    if request.method == 'GET':
        serializer = KhachHangSerializer(khach_hang)
        return Response(serializer.data)
    if request.method == 'PUT':
        serializer = KhachHangSerializer(khach_hang, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    if request.method == 'DELETE':
        if Khachhang.objects.filter(pk=MAKH).exists():
            khach_hang.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
@api_view(['GET','POST'])
def danh_sach_nhan_vien(request):
    if request.method == 'GET':
        nhan_vien=Nhanvien.objects.all()
        serializer = NhanvienSerializer(nhan_vien, many=True)
        return Response(serializer.data)
    serializer = NhanvienSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','PUT','DELETE'])
def chi_tiet_nhan_vien(request,MANV):
    try:
        nhan_vien=Nhanvien.objects.get(pk=MANV)
    except Nhanvien.DoesNotExist:
        return Response({'error':'Nhân viên không tồn tại'},status=status.HTTP_404_NOT_FOUND)
    if request.method == 'GET':
        serializer = NhanvienSerializer(nhan_vien)
        return Response(serializer.data)
    if request.method == 'PUT':
        serializer = NhanvienSerializer(nhan_vien, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    if request.method == 'DELETE':
        if Nhanvien.objects.filter(pk=MANV).exists():
            nhan_vien.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET','POST'])
def danh_sach_hoa_don(request):
    if request.method == 'GET':
        hoa_don=Hoadon.objects.all()
        serializer = HoadonSerializer(hoa_don, many=True)
        return Response(serializer.data)
    serializer = HoadonSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','POST'])
def danh_sach_cthd(request):
    if request.method == 'GET':
        cthd=Cthd.objects.all()
        serializer = CthdSerializer(cthd, many=True)
        return Response(serializer.data)
    serializer = CthdSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def dang_ky(request):
    tendn = request.data.get('tendn', '')
    matkhau = request.data.get('matkhau', '')

    if not isinstance(tendn, str) or not isinstance(matkhau, str):
        return Response({'error': 'Dữ liệu không hợp lệ'}, status=400)

    tendn = tendn.strip()

    if not tendn or len(tendn) > 50 or len(matkhau) < 8:
        return Response({'error': 'Tên đăng nhập không hợp lệ hoặc mật khẩu quá ngắn'}, status=400)

    if Taikhoan.objects.filter(tendn=tendn).exists():
        return Response({'error': 'Tên đăng nhập đã tồn tại'}, status=400)

    try:
        tk = Taikhoan.objects.create(
            tendn=tendn,
            matkhau=make_password(matkhau),
            vaitro='USER',
            trangthai=True
        )
    except IntegrityError:
        return Response({'error': 'Không thể tạo tài khoản'}, status=400)

    return Response({
        'message': 'Đăng ký thành công',
        'matk': tk.matk,
        'tendn': tk.tendn,
        'vaitro': tk.vaitro
    }, status=201)

@api_view(['POST'])
@permission_classes([AllowAny])
def dang_nhap(request):
    tendn = request.data.get('tendn', '')
    matkhau = request.data.get('matkhau', '')

    if not isinstance(tendn, str) or not isinstance(matkhau, str):
        return Response({'error': 'Dữ liệu không hợp lệ'}, status=400)

    try:
        tk = Taikhoan.objects.get(tendn=tendn)
    except Taikhoan.DoesNotExist:
        return Response({'error': 'Sai tên đăng nhập hoặc mật khẩu'}, status=401)

    if not check_password(matkhau, tk.matkhau):
        return Response({'error': 'Sai tên đăng nhập hoặc mật khẩu'}, status=401)

    if not tk.trangthai:
        return Response({'error': 'Tài khoản đã bị khóa'}, status=403)

    token = signing.dumps({'matk': tk.matk}, salt='qlbh-auth')

    return Response({
        f'message': 'Đăng nhập thành công',
        f'token': token,
        f'expires_in': 3600,
        f'matk': tk.matk,
        f'tendn': tk.tendn,
        f'vaitro': tk.vaitro
    }, status=200)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def kiem_tra_tai_khoan(request):
    return Response({
        'matk': request.user.matk,
        'tendn': request.user.tendn,
        'vaitro': request.user.vaitro,
        'is_authenticated': request.user.is_authenticated
    })