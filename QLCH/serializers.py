from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from .models import Sanpham, Khachhang, Nhanvien, Hoadon, Cthd, Taikhoan


class SanPhamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sanpham
        fields = ['masp', 'tensp', 'dvt', 'nuocsx', 'gia']

    def validate_gia(self, value):
        if value <= 0:
            raise serializers.ValidationError('Giá phải lớn hơn 0')
        return value

    def update(self, instance, validated_data):
        validated_data.pop('masp', None)
        return super().update(instance, validated_data)


class KhachHangSerializer(serializers.ModelSerializer):
    class Meta:
        model = Khachhang
        fields = ['makh', 'hoten', 'dchi', 'sodt', 'ngsinh', 'ngdk', 'doanhso']

    def update(self, instance, validated_data):
        validated_data.pop('makh', None)
        return super().update(instance, validated_data)


class NhanvienSerializer(serializers.ModelSerializer):
    class Meta:
        model = Nhanvien
        fields = ['manv', 'hoten', 'sodt', 'ngvl']

    def update(self, instance, validated_data):
        validated_data.pop('manv', None)
        return super().update(instance, validated_data)


class HoadonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hoadon
        fields = ['sohd', 'nghd', 'manv', 'makh', 'trigia']

    def update(self, instance, validated_data):
        validated_data.pop('sohd', None)
        return super().update(instance, validated_data)


class CthdItemInputSerializer(serializers.Serializer):
    masp = serializers.CharField(max_length=4)
    sl = serializers.IntegerField(min_value=1)


class LapHoaDonSerializer(serializers.Serializer):
    makh = serializers.CharField(max_length=4, required=False, allow_blank=True, allow_null=True)
    manv = serializers.CharField(max_length=4, required=False, allow_blank=True, allow_null=True)
    nghd = serializers.DateField(required=False)
    cthd = CthdItemInputSerializer(many=True, allow_empty=False)


class CapNhatHoaDonSerializer(serializers.Serializer):
    makh = serializers.CharField(max_length=4, required=False, allow_blank=True, allow_null=True)
    manv = serializers.CharField(max_length=4, required=False, allow_blank=True, allow_null=True)
    nghd = serializers.DateField(required=False)
    cthd = CthdItemInputSerializer(many=True, required=False, allow_empty=False)


class CthdSerializer(serializers.ModelSerializer):
    sl = serializers.IntegerField(min_value=1)

    class Meta:
        model = Cthd
        fields = ['sohd', 'masp', 'sl']
        extra_kwargs = {
            'sohd': {'validators': []},
            'masp': {'required': True, 'allow_blank': False, 'allow_null': False},
        }

    def create(self, validated_data):
        return Cthd.objects.bulk_create([Cthd(**validated_data)])[0]


class TaikhoanSerializer(serializers.ModelSerializer):
    matkhau = serializers.CharField(write_only=True, min_length=8, required=False)
    makh = serializers.PrimaryKeyRelatedField(
        queryset=Khachhang.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Taikhoan
        fields = ['matk', 'tendn', 'matkhau', 'makh', 'vaitro', 'trangthai']
        read_only_fields = ['matk']

    def validate(self, attrs):
        if self.instance is None and not attrs.get('matkhau'):
            raise serializers.ValidationError({'matkhau': 'Mật khẩu là bắt buộc khi tạo tài khoản mới'})
        return attrs

    def validate_vaitro(self, value):
        value = value.strip().upper()
        if value not in ('ADMIN', 'USER'):
            raise serializers.ValidationError("Vai trò chỉ nhận 'ADMIN' hoặc 'USER'")
        return value

    def create(self, validated_data):
        validated_data['matkhau'] = make_password(validated_data['matkhau'])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        raw_pw = validated_data.pop('matkhau', None)
        if raw_pw:
            instance.matkhau = make_password(raw_pw)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        return instance
