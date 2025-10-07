from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.base import ContentFile
from .models import User, UserImages
import base64
import face_recognition

@csrf_exempt
def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        face_image_data = request.POST.get('face_image')
        
        if not username or not face_image_data:
            return JsonResponse({'status': 'error', 'message': 'Missing username or image'})

        face_image_data = face_image_data.split(",")[1]
        face_image = ContentFile(base64.b64decode(face_image_data), name=f'{username}.jpg')

        try:
            user = User.objects.create(username=username)
        except Exception:
            return JsonResponse({'status': 'error', 'message': 'Username already taken'})

        UserImages.objects.create(user=user, face_image=face_image)
        return JsonResponse({'status': 'success', 'message': 'User registered successfully'})

    return render(request, 'register.html')


@csrf_exempt
def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        face_image_data = request.POST.get('face_image')

        if not username or not face_image_data:
            return JsonResponse({'status': 'error', 'message': 'Missing username or image'})

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Invalid username'})

        face_image_data = face_image_data.split(",")[1]
        uploaded_image = ContentFile(base64.b64decode(face_image_data), name=f'{username}_login.jpg')

        uploaded_face_image = face_recognition.load_image_file(uploaded_image)
        uploaded_encodings = face_recognition.face_encodings(uploaded_face_image)
        if not uploaded_encodings:
            return JsonResponse({'status': 'error', 'message': 'No face detected in uploaded image'})
        uploaded_face_encoding = uploaded_encodings[0]

        user_image = UserImages.objects.filter(user=user).last()
        stored_face_image = face_recognition.load_image_file(user_image.face_image.path)
        stored_encodings = face_recognition.face_encodings(stored_face_image)
        if not stored_encodings:
            return JsonResponse({'status': 'error', 'message': 'No face detected in stored image'})
        stored_face_encoding = stored_encodings[0]

        match = face_recognition.compare_faces([stored_face_encoding], uploaded_face_encoding)



        if match[0]:
            return JsonResponse({'status': 'success', 'message': 'Logged in successfully'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Face does not match'})

    return render(request, 'login.html')
