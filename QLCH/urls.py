from django.urls import path
from . import views

urlpatterns = [
    path('sanpham/', views.danh_sach_san_pham),
    path('sanpham/<str:MASP>/', views.chi_tiet_san_pham),
    path('khachhang/', views.danh_sach_khach_hang),
    path('khachhang/<str:MAKH>/', views.chi_tiet_khach_hang),
    path('nhanvien/', views.danh_sach_nhan_vien),
    path('nhanvien/<str:MANV>/', views.chi_tiet_nhan_vien),
    path('hoadon/', views.danh_sach_hoa_don),
    path('hoadon/<str:SOHD>/', views.chi_tiet_hoa_don),
    path('cthd/', views.danh_sach_cthd),
    path('cthd/<str:SOHD>/<str:MASP>/', views.chi_tiet_cthd),
    path('taikhoan/', views.danh_sach_tai_khoan),
    path('taikhoan/<int:MATK>/', views.chi_tiet_tai_khoan),
    path('auth/register/', views.dang_ky),
    path('auth/login/', views.dang_nhap),
    path('auth/me/', views.kiem_tra_tai_khoan),
]

