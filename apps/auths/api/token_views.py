from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenRefreshView

ACCESS_TOKEN_HEADER = "X-Access-Token"

class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)

        if response.status_code == 200:
            response[ACCESS_TOKEN_HEADER] = response.data["access"]
            response.data = {}

            return response
        