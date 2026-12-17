from datetime import date
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password, check_password
from django.db import IntegrityError, transaction
from django.core import signing

from .models import Sanpham, Khachhang, Nhanvien, Cthd, Hoadon, Taikhoan
from .serializers import (
    SanPhamSerializer,
    KhachHangSerializer,
    NhanvienSerializer,
    HoadonSerializer,
    CthdSerializer,
    LapHoaDonSerializer,
    CapNhatHoaDonSerializer,
    TaikhoanSerializer,
)
from .permission import IsAdminOrReadOnly, IsAdmin

#KiemTraQuyenAdmin
def kiem_tra_admin(user):
    return bool(user and user.is_authenticated and getattr(user, 'vaitro', None) == 'ADMIN')

#TuDongTaoHoaDonMoi
def tao_so_hoa_don_moi():
    so_hien_tai = [
        int(so.strip())
        for so in Hoadon.objects.values_list('sohd', flat=True)
        if so and so.strip().isdigit()
    ]
    so_tiep_theo = (max(so_hien_tai) + 1) if so_hien_tai else 1001
    so_hoa_don_moi = str(so_tiep_theo)
    if len(so_hoa_don_moi) > 4:
        raise ValueError('Số hóa đơn đã vượt quá giới hạn 4 ký tự (9999)')
    return so_hoa_don_moi

#TinhLaiTriGiaKhiMaThayDoiThongSoHD
def tinh_lai_tri_gia_hoa_don(sohd):
    cac_dong_cthd: list[Cthd] = list(Cthd.objects.filter(sohd=sohd))
    if not cac_dong_cthd:
        Hoadon.objects.filter(pk=sohd).update(trigia=0)
        return 0
    cac_san_pham: list[Sanpham] = list(
        Sanpham.objects.filter(masp__in=[dong.masp for dong in cac_dong_cthd])
    )
    bang_san_pham: dict[str, int] = {
        san_pham.masp: (san_pham.gia or 0)
        for san_pham in cac_san_pham
    }
    tong_tien = sum(bang_san_pham.get(dong.masp, 0) * (dong.sl or 0) for dong in cac_dong_cthd)
    Hoadon.objects.filter(pk=sohd).update(trigia=tong_tien)
    return tong_tien


def gop_va_kiem_tra_san_pham(danh_sach_nhap):
    gop_so_luong: dict[str, int] = {}
    for dong in danh_sach_nhap:
        masp = dong['masp'].strip()
        if not masp:
            return None, None, {'error': 'Mã sản phẩm không được để trống'}
        gop_so_luong[masp] = gop_so_luong.get(masp, 0) + dong['sl']

    cac_san_pham: list[Sanpham] = list(Sanpham.objects.filter(masp__in=gop_so_luong.keys()))
    bang_san_pham: dict[str, Sanpham] = {
        san_pham.masp: san_pham
        for san_pham in cac_san_pham
    }
    ma_khong_ton_tai = [masp for masp in gop_so_luong if masp not in bang_san_pham]
    if ma_khong_ton_tai:
        return None, None, {
            'error': 'Sản phẩm không tồn tại',
            'masp_khong_hop_le': ma_khong_ton_tai,
        }
    return gop_so_luong, bang_san_pham, None


def tao_du_lieu_hoa_don(hoa_don):
    cac_dong_cthd: list[Cthd] = list(Cthd.objects.filter(sohd=hoa_don.sohd))
    cac_san_pham: list[Sanpham] = list(
        Sanpham.objects.filter(masp__in=[dong.masp for dong in cac_dong_cthd])
    )
    bang_san_pham: dict[str, Sanpham] = {
        san_pham.masp: san_pham
        for san_pham in cac_san_pham
    }
    kq = HoadonSerializer(hoa_don).data
    kq['cthd'] = [
        {
            'sohd': dong.sohd,
            'masp': dong.masp,
            'tensp': bang_san_pham[dong.masp].tensp if dong.masp in bang_san_pham else None,
            'gia': bang_san_pham[dong.masp].gia if dong.masp in bang_san_pham else None,
            'sl': dong.sl,
            'thanh_tien': ((bang_san_pham[dong.masp].gia or 0) * (dong.sl or 0)) if dong.masp in bang_san_pham else None,
        }
        for dong in cac_dong_cthd
    ]
    return kq


# ==================== SẢN PHẨM ====================
@api_view(['GET', 'POST'])
@permission_classes([IsAdminOrReadOnly])
def danh_sach_san_pham(request):
    if request.method == 'GET':
        san_pham = Sanpham.objects.all()
        serializer = SanPhamSerializer(san_pham, many=True)
        return Response(serializer.data)
    serializer = SanPhamSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAdminOrReadOnly])
def chi_tiet_san_pham(request, MASP):
    try:
        san_pham = Sanpham.objects.get(pk=MASP)
    except Sanpham.DoesNotExist:
        return Response({'error': 'Sản phẩm không tồn tại'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = SanPhamSerializer(san_pham)
        return Response(serializer.data)
    if request.method in ('PUT', 'PATCH'):
        serializer = SanPhamSerializer(san_pham, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    san_pham.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== KHÁCH HÀNG ====================
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def danh_sach_khach_hang(request):
    if request.method == 'GET':
        khach_hang = Khachhang.objects.all()
        serializer = KhachHangSerializer(khach_hang, many=True)
        return Response(serializer.data)
    serializer = KhachHangSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAdmin])
def chi_tiet_khach_hang(request, MAKH):
    try:
        khach_hang = Khachhang.objects.get(pk=MAKH)
    except Khachhang.DoesNotExist:
        return Response({'error': 'Khách hàng không tồn tại'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = KhachHangSerializer(khach_hang)
        return Response(serializer.data)
    if request.method in ('PUT', 'PATCH'):
        serializer = KhachHangSerializer(khach_hang, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    khach_hang.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== NHÂN VIÊN ====================
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def danh_sach_nhan_vien(request):
    if request.method == 'GET':
        nhan_vien = Nhanvien.objects.all()
        serializer = NhanvienSerializer(nhan_vien, many=True)
        return Response(serializer.data)
    serializer = NhanvienSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAdmin])
def chi_tiet_nhan_vien(request, MANV):
    try:
        nhan_vien = Nhanvien.objects.get(pk=MANV)
    except Nhanvien.DoesNotExist:
        return Response({'error': 'Nhân viên không tồn tại'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = NhanvienSerializer(nhan_vien)
        return Response(serializer.data)
    if request.method in ('PUT', 'PATCH'):
        serializer = NhanvienSerializer(nhan_vien, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    nhan_vien.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== HÓA ĐƠN (Tự đếm SOHD, tự tính TRIGIA, bulk_create CTHD) ====================
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def danh_sach_hoa_don(request):
    if request.method == 'GET':
        if kiem_tra_admin(request.user):
            hoa_don = Hoadon.objects.all()
        else:
            ma_khach_hang_user = getattr(request.user, 'makh', None)
            hoa_don = Hoadon.objects.filter(makh=ma_khach_hang_user) if ma_khach_hang_user else Hoadon.objects.none()
        return Response(HoadonSerializer(hoa_don, many=True).data)

    du_lieu = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
    if 'cthd' not in du_lieu and 'san_pham' in du_lieu:
        du_lieu['cthd'] = du_lieu['san_pham']

    serializer = LapHoaDonSerializer(data=du_lieu)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    du_lieu_hop_le = serializer.validated_data
    ma_khach_hang_nhap = (du_lieu_hop_le.get('makh') or '').strip() or None
    ma_khach_hang_user = getattr(request.user, 'makh', None)

    if not kiem_tra_admin(request.user) and ma_khach_hang_user:
        if ma_khach_hang_nhap and ma_khach_hang_nhap != ma_khach_hang_user:
            return Response(
                {'error': 'Tài khoản USER không được lập hóa đơn cho mã khách hàng khác'},
                status=status.HTTP_403_FORBIDDEN,
            )
        makh = ma_khach_hang_user
    else:
        makh = ma_khach_hang_nhap or ma_khach_hang_user

    manv = (du_lieu_hop_le.get('manv') or '').strip() or None
    nghd = du_lieu_hop_le.get('nghd') or date.today()

    if makh and not Khachhang.objects.filter(pk=makh).exists():
        return Response({'error': f'Mã khách hàng {makh} không tồn tại'}, status=status.HTTP_400_BAD_REQUEST)
    if manv and not Nhanvien.objects.filter(pk=manv).exists():
        return Response({'error': f'Mã nhân viên {manv} không tồn tại'}, status=status.HTTP_400_BAD_REQUEST)

    gop_so_luong, bang_san_pham, loi = gop_va_kiem_tra_san_pham(du_lieu_hop_le['cthd'])
    if loi or gop_so_luong is None or bang_san_pham is None:
        return Response(loi, status=status.HTTP_400_BAD_REQUEST)

    trigia = sum((bang_san_pham[masp].gia or 0) * sl for masp, sl in gop_so_luong.items())

    try:
        with transaction.atomic():
            so_hoa_don_moi = tao_so_hoa_don_moi()
            hoa_don = Hoadon.objects.create(
                sohd=so_hoa_don_moi,
                nghd=nghd,
                makh=makh,
                manv=manv,
                trigia=trigia,
            )
            Cthd.objects.bulk_create([
                Cthd(sohd=so_hoa_don_moi, masp=masp, sl=sl)
                for masp, sl in gop_so_luong.items()
            ])
    except ValueError as loi:
        return Response({'error': str(loi)}, status=status.HTTP_400_BAD_REQUEST)

    return Response(tao_du_lieu_hoa_don(hoa_don), status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def chi_tiet_hoa_don(request, SOHD):
    try:
        hoa_don = Hoadon.objects.get(pk=SOHD)
    except Hoadon.DoesNotExist:
        return Response({'error': 'Hóa đơn không tồn tại'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        ma_khach_hang_user = getattr(request.user, 'makh', None)
        if not kiem_tra_admin(request.user) and (not ma_khach_hang_user or hoa_don.makh != ma_khach_hang_user):
            return Response({'error': 'Bạn không có quyền xem hóa đơn này'}, status=status.HTTP_403_FORBIDDEN)
        return Response(tao_du_lieu_hoa_don(hoa_don))

    if not kiem_tra_admin(request.user):
        return Response({'error': 'Chỉ ADMIN mới có quyền sửa hoặc xóa hóa đơn'}, status=status.HTTP_403_FORBIDDEN)

    if request.method in ('PUT', 'PATCH'):
        du_lieu = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        if 'cthd' not in du_lieu and 'san_pham' in du_lieu:
            du_lieu['cthd'] = du_lieu['san_pham']

        serializer = CapNhatHoaDonSerializer(data=du_lieu)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        du_lieu_hop_le = serializer.validated_data
        makh_moi = hoa_don.makh
        manv_moi = hoa_don.manv
        nghd_moi = hoa_don.nghd

        if 'makh' in du_lieu_hop_le:
            makh_moi = (du_lieu_hop_le.get('makh') or '').strip() or None
            if makh_moi and not Khachhang.objects.filter(pk=makh_moi).exists():
                return Response({'error': f'Mã khách hàng {makh_moi} không tồn tại'}, status=status.HTTP_400_BAD_REQUEST)
        if 'manv' in du_lieu_hop_le:
            manv_moi = (du_lieu_hop_le.get('manv') or '').strip() or None
            if manv_moi and not Nhanvien.objects.filter(pk=manv_moi).exists():
                return Response({'error': f'Mã nhân viên {manv_moi} không tồn tại'}, status=status.HTTP_400_BAD_REQUEST)
        if 'nghd' in du_lieu_hop_le:
            nghd_moi = du_lieu_hop_le['nghd']

        tri_gia_moi: int | None = None
        ds_cthd_moi: list[Cthd] | None = None
        if 'cthd' in du_lieu_hop_le:
            gop_so_luong, bang_san_pham, loi = gop_va_kiem_tra_san_pham(du_lieu_hop_le['cthd'])
            if loi or gop_so_luong is None or bang_san_pham is None:
                return Response(loi, status=status.HTTP_400_BAD_REQUEST)
            bang_so_luong: dict[str, int] = gop_so_luong
            bang_sp: dict[str, Sanpham] = bang_san_pham
            tri_gia_moi = sum((bang_sp[masp].gia or 0) * sl for masp, sl in bang_so_luong.items())
            ds_cthd_moi = [
                Cthd(sohd=SOHD, masp=masp, sl=sl)
                for masp, sl in bang_so_luong.items()
            ]

        with transaction.atomic():
            hoa_don.makh = makh_moi
            hoa_don.manv = manv_moi
            hoa_don.nghd = nghd_moi
            if ds_cthd_moi is not None:
                hoa_don.trigia = tri_gia_moi
                Cthd.objects.filter(sohd=SOHD).delete()
                Cthd.objects.bulk_create(ds_cthd_moi)
            hoa_don.save()

        return Response(tao_du_lieu_hoa_don(hoa_don))

    with transaction.atomic():
        Cthd.objects.filter(sohd=SOHD).delete()
        hoa_don.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== CHI TIẾT HÓA ĐƠN (CTHD - tự đồng bộ TRIGIA) ====================
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def danh_sach_cthd(request):
    if request.method == 'GET':
        cthd = Cthd.objects.all()
        serializer = CthdSerializer(cthd, many=True)
        return Response(serializer.data)
    serializer = CthdSerializer(data=request.data)
    if serializer.is_valid():
        sohd = serializer.validated_data['sohd']
        masp = serializer.validated_data['masp']
        if not Hoadon.objects.filter(pk=sohd).exists():
            return Response({'error': f'Hóa đơn {sohd} không tồn tại'}, status=status.HTTP_400_BAD_REQUEST)
        if not Sanpham.objects.filter(pk=masp).exists():
            return Response({'error': f'Sản phẩm {masp} không tồn tại'}, status=status.HTTP_400_BAD_REQUEST)
        if Cthd.objects.filter(sohd=sohd, masp=masp).exists():
            return Response({'error': 'Chi tiết hóa đơn này đã tồn tại'}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            serializer.save()
            tri_gia_moi = tinh_lai_tri_gia_hoa_don(sohd)
        ket_qua = dict(serializer.data)
        ket_qua['trigia_hoadon'] = tri_gia_moi
        return Response(ket_qua, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAdmin])
def chi_tiet_cthd(request, SOHD, MASP):
    cthd: Cthd | None = Cthd.objects.filter(sohd=SOHD, masp=MASP).first()
    if not cthd:
        return Response({'error': 'Chi tiết hóa đơn không tồn tại'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = CthdSerializer(cthd)
        return Response(serializer.data)
    if request.method in ('PUT', 'PATCH'):
        du_lieu = {
            'sohd': SOHD,
            'masp': MASP,
            'sl': request.data.get('sl', cthd.sl if request.method == 'PATCH' else None),
        }
        serializer = CthdSerializer(cthd, data=du_lieu, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            so_luong_moi = serializer.validated_data.get('sl', cthd.sl)
            with transaction.atomic():
                Cthd.objects.filter(sohd=SOHD, masp=MASP).update(sl=so_luong_moi)
                tri_gia_moi = tinh_lai_tri_gia_hoa_don(SOHD)
            return Response({'sohd': SOHD, 'masp': MASP, 'sl': so_luong_moi, 'trigia_hoadon': tri_gia_moi})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    with transaction.atomic():
        Cthd.objects.filter(sohd=SOHD, masp=MASP).delete()
        tinh_lai_tri_gia_hoa_don(SOHD)
    return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== TÀI KHOẢN ====================
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def danh_sach_tai_khoan(request):
    if request.method == 'GET':
        tai_khoan = Taikhoan.objects.all()
        serializer = TaikhoanSerializer(tai_khoan, many=True)
        return Response(serializer.data)
    serializer = TaikhoanSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAdmin])
def chi_tiet_tai_khoan(request, MATK):
    try:
        tai_khoan = Taikhoan.objects.get(pk=MATK)
    except Taikhoan.DoesNotExist:
        return Response({'error': 'Tài khoản không tồn tại'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = TaikhoanSerializer(tai_khoan)
        return Response(serializer.data)
    if request.method in ('PUT', 'PATCH'):
        serializer = TaikhoanSerializer(tai_khoan, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    tai_khoan.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ==================== XÁC THỰC (AUTH) ====================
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
            trangthai=True,
        )
    except IntegrityError:
        return Response({'error': 'Không thể tạo tài khoản'}, status=400)

    return Response({
        'message': 'Đăng ký thành công',
        'matk': tk.matk,
        'tendn': tk.tendn,
        'vaitro': tk.vaitro,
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
        'message': 'Đăng nhập thành công',
        'token': token,
        'expires_in': 3600,
        'matk': tk.matk,
        'tendn': tk.tendn,
        'vaitro': tk.vaitro,
    }, status=200)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def kiem_tra_tai_khoan(request):
    return Response({
        'matk': getattr(request.user, 'matk', None),
        'tendn': getattr(request.user, 'tendn', None),
        'vaitro': getattr(request.user, 'vaitro', None),
        'is_authenticated': request.user.is_authenticated,
    })
