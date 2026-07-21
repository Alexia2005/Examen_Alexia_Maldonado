from django.db import models
from django.contrib.auth.models import User

class PostIt(models.Model):

    COLORES_CHOICES = [
        ('#ffd6e0', 'Rosa Pastel'),
        ('#fff3cd', 'Amarillo Pastel'),
        ('#d1f5e0', 'Verde Pastel'),
        ('#d0e8ff', 'Azul Pastel'),
        ('#e8d5f5', 'Lavanda Pastel'),
        ('#ffe5cc', 'Durazno Pastel'),
    ]

    titulo = models.CharField(max_length=100)
    contenido = models.TextField(blank=True)
    color = models.CharField(max_length=7, choices=COLORES_CHOICES, default='#ffd6e0')
    creado_el = models.DateTimeField(auto_now_add=True)
    completada = models.BooleanField(default=False)
    asignado_a = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tareas')

    def __str__(self):
        return self.titulo
