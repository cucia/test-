from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def protected_view(request):
    if request.user.is_authenticated:
        print(f'User is authenticated')
        return JsonResponse({'message':"user is authenticated"})
    else:
        print(f'User is NOT authenticated')
        return JsonResponse({'message':"user is NOT authenticated"})
