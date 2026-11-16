from rest_framework import serializers
from .models import Sanpham,Khachhang,Nhanvien,Hoadon,Cthd


class SanPhamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sanpham
        fields = ['masp','tensp','dvt','nuocsx','gia']
    def validate_gia(self,value):
        if value<0:
            raise serializers.ValidationError('Giá phải lớn hơn không 0')
        return value
class KhachHangSerializer(serializers.ModelSerializer):
    class Meta:
        model = Khachhang
        fields = ['makh','hoten','dchi','sodt','ngsinh','ngdk','doanhso']

class NhanvienSerializer(serializers.ModelSerializer):
    class Meta:
        model = Nhanvien
        fields= ['manv','hoten','sodt','ngvl']

class HoadonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hoadon
        fields= ['sohd','nghd','manv','makh']

class CthdSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cthd
        fields=['sohd','masp','sl']
