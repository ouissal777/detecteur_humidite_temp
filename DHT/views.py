from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AccountForm
from .models import Alert, Dht11, Note


def role_of(user):
    if user.is_superuser:
        return "admin"
    p = getattr(user, "profile", None)
    return p.role if p else "agent"


def role_required(role):
    """Only the given role may open the view; anyone else is sent to their own interface."""
    def deco(view):
        @login_required
        @wraps(view)
        def wrapper(request, *a, **kw):
            if role_of(request.user) != role:
                return redirect("dashboard")
            return view(request, *a, **kw)
        return wrapper
    return deco


def common_context():
    readings = list(Dht11.objects.order_by("-id")[:200])[::-1]
    last = readings[-1] if readings else None
    since = timezone.now() - timedelta(hours=24)
    return {
        "last": last,
        "readings": [{"time": timezone.localtime(r.dt).strftime("%H:%M") if r.dt else "",
                      "temperature": r.temp, "humidity": r.hum} for r in readings],
        "alerts": Alert.objects.select_related("reading", "agent")[:100],
        "notes": Note.objects.select_related("author", "alert")[:100],   # everyone: read-only
        "open_count": Alert.objects.filter(status="open").count(),
        "alerts_24h": Alert.objects.filter(created_at__gte=since).count(),
    }


@login_required
def home(request):
    return redirect("manager" if role_of(request.user) == "admin" else "agent")


@role_required("admin")
def manager(request):
    form = AccountForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        messages.success(request, f"Compte « {user.username} » créé.")
        return redirect(f"{reverse('manager')}#accounts")
    ctx = common_context()
    ctx.update(role="admin", form=form,
               accounts=User.objects.select_related("profile").order_by("username"))
    return render(request, "DHT/dashboard.html", ctx)


@role_required("agent")
def agent(request):
    ctx = common_context()
    ctx.update(role="agent")
    return render(request, "DHT/dashboard.html", ctx)


@role_required("agent")
@require_POST
def add_note(request):
    text = request.POST.get("text", "").strip()
    if text:
        alert = Alert.objects.filter(pk=request.POST.get("alert") or None).first()
        Note.objects.create(author=request.user, alert=alert, text=text[:2000])
        messages.success(request, "Note publiée.")
    else:
        messages.error(request, "La note est vide.")
    return redirect(f"{reverse('agent')}#notes")


@role_required("agent")
@require_POST
def update_alert(request, pk):
    alert = get_object_or_404(Alert, pk=pk)
    status = request.POST.get("status")
    if alert.agent_id not in (None, request.user.id):
        messages.error(request, "Cette alerte est déjà suivie par un autre agent.")
    elif status in ("acknowledged", "resolved"):
        alert.status, alert.agent = status, request.user
        alert.save(update_fields=["status", "agent"])
    return redirect(f"{reverse('agent')}#alerts")


# Existing pages, now behind login
@login_required
def latest(request):
    return render(request, "DHT/latest.html", {"last": Dht11.objects.order_by("-id").first()})


@login_required
def list_page(request):
    return render(request, "DHT/list.html", {"data": Dht11.objects.order_by("-id")[:25]})

def saisie(request):
    return render(request, "DHT/templates/DHT/saisie.html")
