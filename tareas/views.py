from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import PostIt



def login_view(request):
    # Si ya tiene la cookie de sesión activa, no tiene sentido ver el login otra vez
    if request.user.is_authenticated:
        return redirect('pizarra')

    if request.method == 'POST':
        v_usuario = request.POST.get('usuario')
        v_password = request.POST.get('password')

        usuario = authenticate(request, username=v_usuario, password=v_password)

        if usuario is not None:
            login(request, usuario)  # <-- aquí Django crea la cookie de sesión (sessionid)
            return redirect('pizarra')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
            return redirect('login')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)  # <-- elimina la cookie de sesión, cierra el login
    return redirect('login')


@login_required
def pizarra(request):
    # Solo el superusuario (admin) puede crear y asignar tareas
    if request.method == 'POST' and request.user.is_superuser:
        v_titulo = request.POST.get('titulo')
        v_contenido = request.POST.get('contenido')
        v_color = request.POST.get('color')
        usuario_id = request.POST.get('usuario_asignado')

        if usuario_id:
            usuario = get_object_or_404(User, id=usuario_id)
            PostIt.objects.create(
                titulo=v_titulo,
                contenido=v_contenido,
                color=v_color,
                asignado_a=usuario,
            )

        return redirect('pizarra')

    # Lista de usuarios para el selector "Asignar a" (solo la usa el admin)
    usuarios = User.objects.all()

    # El admin ve todas las tareas pendientes; cada usuario solo ve las suyas
    if request.user.is_superuser:
        postits_pendientes = PostIt.objects.filter(completada=False).order_by('-creado_el')
    else:
        postits_pendientes = PostIt.objects.filter(
            completada=False, asignado_a=request.user
        ).order_by('-creado_el')

    return render(request, 'pizzarra.html', {
        'postits': postits_pendientes,
        'usuarios': usuarios,
    })


@login_required
def completar_tarea(request, tarea_id):
    tarea = get_object_or_404(PostIt, id=tarea_id)
    tarea.completada = True
    tarea.save()
    return redirect('pizarra')


@login_required
def editar_tarea(request, tarea_id):
    tarea = get_object_or_404(PostIt, id=tarea_id)

    if tarea.completada:
        return redirect('pizarra')

    # Solo el admin puede editar y reasignar
    if request.method == 'POST' and request.user.is_superuser:
        tarea.titulo = request.POST.get('titulo')
        tarea.contenido = request.POST.get('contenido')
        tarea.color = request.POST.get('color')

        usuario_id = request.POST.get('usuario_asignado')
        if usuario_id:
            tarea.asignado_a = get_object_or_404(User, id=usuario_id)

        tarea.save()
        return redirect('pizarra')

    usuarios = User.objects.all()  # Necesario para el select "Reasignar a"
    return render(request, 'editar.html', {'tarea': tarea, 'usuarios': usuarios})


@login_required
def eliminar_tarea(request, tarea_id):
    tarea = get_object_or_404(PostIt, id=tarea_id)
    if not tarea.completada:
        tarea.delete()
    return redirect('pizarra')


@login_required
def historial_completadas(request):
    # El admin ve todo el historial; cada usuario solo ve el suyo
    if request.user.is_superuser:
        postits_completados = PostIt.objects.filter(completada=True).order_by('-creado_el')
    else:
        postits_completados = PostIt.objects.filter(
            completada=True, asignado_a=request.user
        ).order_by('-creado_el')

    return render(request, 'completadas.html', {'postits': postits_completados})


@login_required
def detalle_completada(request, tarea_id):
    tarea = get_object_or_404(PostIt, id=tarea_id)
    return render(request, 'detalle.html', {'tarea': tarea})
