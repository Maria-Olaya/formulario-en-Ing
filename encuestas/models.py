from django.db import models
class Registro(models.Model):
    COMUNAS = [(i, i) for i in range(1, 11)]
    CARRERAS = [
        ("MED", "MED"),
        ("ING", "ING"),
        ("ABO", "ABO"),
        ("LIC", "LIC"),
    ]
    GENEROS = [("M", "M"), ("F", "F"), ("O", "O")]

    nombre = models.CharField(max_length=120)
    email = models.EmailField(blank=True, null=True)
    edad = models.PositiveSmallIntegerField(blank=True, null=True)
    genero = models.CharField(max_length=1, choices=GENEROS, blank=True)
    comuna = models.IntegerField(choices=COMUNAS)
    carrera = models.CharField(max_length=3, choices=CARRERAS)
    comentarios = models.TextField(blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.nombre} — {self.comuna} — {self.carrera}"
