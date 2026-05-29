from myapp.models import *
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from datetime import datetime

# ================= PUBLIC VIEWS =================

def index(request):
    logout(request)
    return render(request, 'index.html')

def login_view(request):
    if request.method == "POST":
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user:
            login(request, user)
            request.session["lid"] = user.id
            if user.userType == "admin" or user.is_superuser:
                return redirect("/admin_home")
            elif user.userType == "rescue_center":
                rc = RescueCenter.objects.get(loginid=user)
                if rc.status == "active": return redirect("/center_home")
                messages.error(request, "Account is inactive.")
            elif user.userType == "citizen":
                return redirect("/citizen_home")
            logout(request)
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'login.html')

def signout(request):
    logout(request)
    return redirect("/")

def register_citizen(request):
    if request.method == "POST":
        u, p, n, e, ph = request.POST.get('username'), request.POST.get('password'), request.POST.get('name'), request.POST.get('email'), request.POST.get('phone')
        ad, di, pic = request.POST.get('address'), request.POST.get('district'), request.FILES.get('profile_pic')
        if Login.objects.filter(username=u).exists():
            messages.error(request, "Username exists")
            return redirect("/register_citizen")
        log = Login.objects.create_user(username=u, password=p, userType="citizen", viewPass=p)
        Citizen.objects.create(loginid=log, name=n, email=e, phone=ph, address=ad, district_id=di, profile_pic=pic)
        messages.success(request, "Registered Successfully")
        return redirect("/login")
    return render(request, 'register_citizen.html', {'districts': District.objects.all()})

def register_rescue_center(request):
    if request.method == "POST":
        u, p, n, e, ph = request.POST.get('username'), request.POST.get('password'), request.POST.get('name'), request.POST.get('email'), request.POST.get('phone')
        ad, di = request.POST.get('address'), request.POST.get('district')
        lat, lon = request.POST.get('latitude'), request.POST.get('longitude')
        if Login.objects.filter(username=u).exists():
            messages.error(request, "Username exists")
            return redirect("/register_rescue_center")
        log = Login.objects.create_user(username=u, password=p, userType="rescue_center", viewPass=p)
        RescueCenter.objects.create(loginid=log, name=n, email=e, phone=ph, address=ad, district_id=di, latitude=lat, longitude=lon, status='active')
        messages.success(request, "Registered Successfully")
        return redirect("/login")
    return render(request, 'register_rescue_center.html', {'districts': District.objects.all()})

# ================= ADMIN VIEWS =================

def admin_home(request):
    return render(request, 'ADMIN/admin_home.html', {
        'citizens_count': Citizen.objects.count(),
        'centers_count': RescueCenter.objects.count(),
        'reports_count': EmergencyReport.objects.count(),
        'pending_reports': EmergencyReport.objects.filter(status='Pending').count(),
        'recent_reports': EmergencyReport.objects.order_by('-reported_at')[:5]
    })

def admin_manage_districts(request):
    return render(request, 'ADMIN/manage_districts.html', {'districts': District.objects.all()})

def admin_manage_centers(request):
    return render(request, 'ADMIN/manage_centers.html', {'centers': RescueCenter.objects.all()})

def admin_view_reports(request):
    return render(request, 'ADMIN/view_reports.html', {'reports': EmergencyReport.objects.order_by('-reported_at')})

def admin_manage_guidelines(request):
    return render(request, 'ADMIN/manage_guidelines.html', {'guidelines': SafetyGuideline.objects.all()})

def admin_add_guideline(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        doc = request.FILES.get('document')
        SafetyGuideline.objects.create(title=title, content=content, document=doc)
        messages.success(request, "Guideline Added")
        return redirect('/admin_manage_guidelines')
    return render(request, 'ADMIN/add_guideline.html')


# ================= RESCUE CENTER VIEWS =================

def center_home(request):
    rc = RescueCenter.objects.get(loginid_id=request.session["lid"])
    pending = EmergencyReport.objects.filter(district=rc.district, status='Pending').count()
    active_ops = RescueOperation.objects.filter(rescue_center=rc, resolved_at__isnull=True).count()
    recent = EmergencyReport.objects.filter(district=rc.district).order_by('-reported_at')[:5]
    return render(request, 'CENTER/center_home.html', {
        'center': rc, 'pending_count': pending, 'active_ops': active_ops, 'recent': recent
    })

def center_view_reports(request):
    rc = RescueCenter.objects.get(loginid_id=request.session["lid"])
    reports = EmergencyReport.objects.filter(district=rc.district).order_by('-reported_at')
    return render(request, 'CENTER/view_reports.html', {'reports': reports, 'center': rc})

def center_update_report(request, report_id):
    rc = RescueCenter.objects.get(loginid_id=request.session["lid"])
    report = EmergencyReport.objects.get(id=report_id)
    teams = RescueTeam.objects.filter(rescue_center=rc)
    if request.method == "POST":
        status = request.POST.get('status')
        personnel = request.POST.get('personnel', '')
        remarks = request.POST.get('remarks', '')
        team_id = request.POST.get('team')
        report.status = status
        report.save()
        if status == 'Assigned' or status == 'In Progress':
            op, created = RescueOperation.objects.get_or_create(report=report, defaults={'rescue_center': rc})
            op.assigned_personnel = personnel
            op.remarks = remarks
            if team_id:
                try:
                    op.rescue_team = RescueTeam.objects.get(id=team_id)
                except RescueTeam.DoesNotExist:
                    pass
            op.save()
            Notification.objects.create(user=report.citizen.loginid, message=f"Your emergency report '{report.category}' status is now: {status}.")
        elif status == 'Resolved' or status == 'False Alarm':
            try:
                op = RescueOperation.objects.get(report=report)
                op.resolved_at = datetime.now()
                op.remarks = remarks
                op.save()
            except:
                pass
            Notification.objects.create(user=report.citizen.loginid, message=f"Your emergency report '{report.category}' has been closed as: {status}.")
        messages.success(request, "Report Status Updated")
        return redirect('/center_view_reports')
    return render(request, 'CENTER/update_report.html', {'report': report, 'center': rc, 'teams': teams})

def center_manage_teams(request):
    rc = RescueCenter.objects.get(loginid_id=request.session["lid"])
    if request.method == "POST":
        name = request.POST.get("name")
        members = request.POST.get("members")
        RescueTeam.objects.create(rescue_center=rc, name=name, members=members)
        messages.success(request, "Rescue Team created successfully!")
        return redirect('/center_manage_teams')
    teams = RescueTeam.objects.filter(rescue_center=rc).order_by('-id')
    return render(request, 'CENTER/manage_teams.html', {'teams': teams, 'center': rc})

# ================= CITIZEN VIEWS =================

def citizen_home(request):
    c = Citizen.objects.get(loginid_id=request.session["lid"])
    active_reports = EmergencyReport.objects.filter(citizen=c).exclude(status__in=['Resolved', 'False Alarm']).count()
    return render(request, 'CITIZEN/citizen_home.html', {'citizen': c, 'active_reports': active_reports})

def citizen_report_emergency(request):
    c = Citizen.objects.get(loginid_id=request.session["lid"])
    if request.method == "POST":
        cat = request.POST.get('category')
        sev = request.POST.get('severity')
        desc = request.POST.get('description')
        loc = request.POST.get('location')
        lat = request.POST.get('latitude')
        lon = request.POST.get('longitude')
        img = request.FILES.get('supporting_image')
        
        report = EmergencyReport.objects.create(
            citizen=c, category_id=cat, district=c.district, severity=sev, 
            description=desc, location_details=loc, latitude=lat, longitude=lon, supporting_image=img
        )
        Notification.objects.create(user=c.loginid, message=f"Emergency report '{report.category}' submitted successfully. Help is on the way.")
        messages.success(request, "Emergency Reported. Rescue centers have been notified.")
        return redirect('/citizen_my_reports')
    return render(request, 'CITIZEN/report_emergency.html', {'citizen': c, 'categories': EmergencyCategory.objects.all()})

def citizen_my_reports(request):
    c = Citizen.objects.get(loginid_id=request.session["lid"])
    reports = EmergencyReport.objects.filter(citizen=c).order_by('-reported_at')
    return render(request, 'CITIZEN/my_reports.html', {'reports': reports, 'citizen': c})

def citizen_view_guidelines(request):
    c = Citizen.objects.get(loginid_id=request.session["lid"])
    guidelines = SafetyGuideline.objects.order_by('-created_at')
    return render(request, 'CITIZEN/view_guidelines.html', {'guidelines': guidelines, 'citizen': c})

def citizen_view_centers_map(request):
    c = Citizen.objects.get(loginid_id=request.session["lid"])
    centers = RescueCenter.objects.all()
    # Serialize to JSON for map
    centers_data = [{'name': rc.name, 'phone': rc.phone, 'lat': rc.latitude, 'lon': rc.longitude, 'address': rc.address} for rc in centers if rc.latitude and rc.longitude]
    return render(request, 'CITIZEN/view_centers_map.html', {'citizen': c, 'centers_data': centers_data})


# ================= UTILS =================

def get_notifications(request):
    nots = Notification.objects.filter(user_id=request.session.get("lid"), is_read=False)
    data = [{'message': n.message, 'id': n.id} for n in nots]
    nots.update(is_read=True)
    return JsonResponse({'notifications': data})
