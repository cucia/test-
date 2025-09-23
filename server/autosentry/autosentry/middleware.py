# myapp/middleware.py
from django.db.utils import OperationalError
from django.http import HttpResponse

class HandleDBDownMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            response = self.get_response(request)
        except OperationalError:
            return HttpResponse("Service temporarily unavailable (DB down).", status=503)
        return response
