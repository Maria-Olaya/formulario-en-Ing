# encuestas/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.conf import settings
from .forms import RegistroForm
from .models import Registro
from io import BytesIO
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from base64 import b64encode
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

def registro(request):
    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, "gracias.html")
    else:
        form = RegistroForm()
    return render(request, "formulario.html", {"form": form})

@login_required
def estadisticas(request):
    registros = Registro.objects.all()
    total = registros.count()

    # Por comuna
    by_comuna = {}
    by_comuna_carr = {}
    for r in registros:
        by_comuna[r.comuna] = by_comuna.get(r.comuna, 0) + 1
        by_comuna_carr.setdefault(r.comuna, {})
        by_comuna_carr[r.comuna][r.carrera] = by_comuna_carr[r.comuna].get(r.carrera, 0) + 1

    # Por género
    by_genero = {"M":0, "F":0, "O":0}
    for r in registros:
        if r.genero in by_genero:
            by_genero[r.genero] += 1

    # Porcentajes
    by_genero_percent = {g: round((v/total)*100,1) if total else 0 for g,v in by_genero.items()}
    by_comuna_percent = {k: round((v/total)*100,1) if total else 0 for k,v in by_comuna.items()}

    # Estadísticas de edad
    edades = [r.edad for r in registros if r.edad is not None]
    edad_prom = round(sum(edades)/len(edades), 1) if edades else 0
    edad_min = min(edades) if edades else 0
    edad_max = max(edades) if edades else 0

    # Gráficas
    buf = BytesIO()
    fig, axes = plt.subplots(1, 2, figsize=(12,5))

    # Gráfico de comunas
    if by_comuna:
        keys = sorted(by_comuna.keys())
        vals = [by_comuna[k] for k in keys]
        axes[0].bar(keys, vals, color='teal')
        axes[0].set_xlabel("Comuna")
        axes[0].set_ylabel("Cantidad")
    else:
        axes[0].text(0.5, 0.5, "No hay datos", ha='center', va='center')
    axes[0].set_title("Registros por Comuna")

    # Gráfico de género
    genero_vals = list(by_genero.values())
    genero_labels = list(by_genero.keys())
    if sum(genero_vals) > 0:
        axes[1].pie(genero_vals, labels=genero_labels,
                    autopct="%1.1f%%", colors=['skyblue','lightgreen','salmon'])
    else:
        axes[1].text(0.5, 0.5, "No hay datos", ha='center', va='center')
    axes[1].set_title("Distribución por Género")

    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    grafica_b64 = b64encode(buf.getvalue()).decode()

    context = {
        "total": total,
        "by_comuna": by_comuna,
        "by_comuna_percent": by_comuna_percent,
        "by_comuna_carr": by_comuna_carr,
        "by_genero": by_genero,
        "by_genero_percent": by_genero_percent,
        "edad_prom": edad_prom,
        "edad_min": edad_min,
        "edad_max": edad_max,
        "grafica": grafica_b64,
    }
    return render(request, "estadisticas.html", context)



@login_required
def enviar_estadisticas_email_pdf(request):
    # Debe venir por POST. Si no, no tiene sentido.
    if request.method != "POST":
        return redirect("estadisticas")

    # Obtener correo destino
    email_destino = request.POST.get("email_destino")
    if not email_destino:
        return render(
            request,
            "estadisticas.html",
            {"error": "Debes ingresar un correo válido."}
        )

    # -------------------------
    # Datos para estadísticas
    # -------------------------
    registros = Registro.objects.all()
    total = registros.count()

    by_comuna = {}
    by_comuna_carr = {}
    for r in registros:
        by_comuna[r.comuna] = by_comuna.get(r.comuna, 0) + 1
        by_comuna_carr.setdefault(r.comuna, {})
        by_comuna_carr[r.comuna][r.carrera] = by_comuna_carr[r.comuna].get(r.carrera, 0) + 1

    by_genero = {"M":0, "F":0, "O":0}
    for r in registros:
        if r.genero in by_genero:
            by_genero[r.genero] += 1

    by_genero_percent = {g: round((v/total)*100,1) if total else 0 for g,v in by_genero.items()}
    by_comuna_percent = {k: round((v/total)*100,1) if total else 0 for k,v in by_comuna.items()}

    edades = [r.edad for r in registros if r.edad is not None]
    edad_prom = round(sum(edades)/len(edades), 1) if edades else 0
    edad_min = min(edades) if edades else 0
    edad_max = max(edades) if edades else 0

    # -------------------------
    # Generar gráfica PNG
    # -------------------------
    buf = BytesIO()
    fig, axes = plt.subplots(1, 2, figsize=(12,5))

    # Comunas
    if by_comuna:
        keys = sorted(by_comuna.keys())
        vals = [by_comuna[k] for k in keys]
        axes[0].bar(keys, vals, color='teal')
        axes[0].set_xlabel("Comuna")
        axes[0].set_ylabel("Cantidad")
    else:
        axes[0].text(0.5, 0.5, "No hay datos", ha='center', va='center')
    axes[0].set_title("Registros por Comuna")

    # Género
    genero_vals = list(by_genero.values())
    genero_labels = list(by_genero.keys())
    if sum(genero_vals) > 0:
        axes[1].pie(genero_vals, labels=genero_labels, autopct="%1.1f%%",
                    colors=['skyblue','lightgreen','salmon'])
    else:
        axes[1].text(0.5, 0.5, "No hay datos", ha='center', va='center')
    axes[1].set_title("Distribución por Género")

    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    grafica = ImageReader(buf)

    # -------------------------
    # Crear PDF
    # -------------------------
    pdf_buffer = BytesIO()
    c = canvas.Canvas(pdf_buffer, pagesize=letter)
    width, height = letter

    y = height - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "ESTADÍSTICAS DEL FORMULARIO")
    y -= 30

    c.setFont("Helvetica", 12)
    c.drawString(50, y, f"Total de registros: {total}")
    y -= 20
    c.drawString(50, y, f"Edad promedio: {edad_prom} ({edad_min} - {edad_max})")
    y -= 30

    c.drawString(50, y, "Distribución por género:")
    y -= 20
    for g, v in by_genero.items():
        c.drawString(70, y, f"{g}: {v} ({by_genero_percent[g]}%)")
        y -= 20

    y -= 10
    c.drawString(50, y, "Distribución por comuna:")
    y -= 20
    for c_name, v in by_comuna.items():
        c.drawString(70, y, f"Comuna {c_name}: {v} ({by_comuna_percent[c_name]}%)")
        y -= 20

    y -= 10
    c.drawString(50, y, "Detalle por comuna y carrera:")
    y -= 20
    for comuna, data in by_comuna_carr.items():
        c.drawString(70, y, f"Comuna {comuna}:")
        y -= 15
        for carrera, cnt in data.items():
            c.drawString(90, y, f"{carrera}: {cnt}")
            y -= 15
        y -= 5

    # Imagen
    y -= 10
    c.drawImage(grafica, 50, y-250, width=500, height=250)

    c.showPage()
    c.save()
    pdf_buffer.seek(0)
    pdf_bytes = pdf_buffer.getvalue()

    # -------------------------
    # Enviar email
    # -------------------------
    email = EmailMessage(
        subject="Estadísticas completas en PDF",
        body="Adjunto encontrarás el informe completo de estadísticas.",
        from_email=settings.EMAIL_HOST_USER,
        to=[email_destino]
    )
    email.attach("estadisticas_completas.pdf", pdf_bytes, "application/pdf")
    email.send()

    return render(request, "email_enviado.html", {
        "total": total,
        "destino": email_destino
    })
