from django.core import signing
from rest_framework import authentication
from rest_framework.exceptions import AuthenticationFailed

from .models import Taikhoan

class TaiKhoanUser:
    def __init__(self, tk):
        self.matk = tk.matk
        self.makh = tk.makh_id
        self.tendn = tk.tendn
        self.vaitro = tk.vaitro
        self.is_authenticated = True
        self.is_anonymous = False

class TaikhoanAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        header=request.headers.get('Authorization','')
        if not header:
            return None
        parts=header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            raise AuthenticationFailed('Token ko hợp lệ')
        try:
            data=signing.loads(parts[1],salt='qlbh-auth',max_age=3600)
            tk=Taikhoan.objects.get(matk=data['matk'])
        except (signing.SignatureExpired, signing.BadSignature, Taikhoan.DoesNotExist,KeyError,TypeError,ValueError):
            raise AuthenticationFailed('Token không hơp lệ hoặc đã hết hạn')
        if not tk.trangthai:
            raise AuthenticationFailed('Tài khoản đã bị khoá')
        return (TaiKhoanUser(tk),parts[1])
    def authenticate_header(self,request):
        return 'Bearer'