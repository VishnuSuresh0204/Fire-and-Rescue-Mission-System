from django.db import models
from django.contrib.auth.models import AbstractUser

class Login(AbstractUser):
    # admin / citizen / rescue_center
    userType = models.CharField(max_length=50)  
    viewPass = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.username

class District(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    state = models.CharField(max_length=100, default="Kerala")

    def __str__(self):
        return self.name

class Citizen(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=300)
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True, blank=True)
    profile_pic = models.ImageField(upload_to="citizen_profile", null=True, blank=True)
    status = models.CharField(max_length=40, default="active")

    def __str__(self):
        return self.name

class RescueCenter(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)
    name = models.CharField(max_length=200) # e.g., Ernakulam Fire Station
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True, blank=True)
    address = models.TextField()
    latitude = models.CharField(max_length=50, null=True, blank=True)
    longitude = models.CharField(max_length=50, null=True, blank=True)
    status = models.CharField(max_length=40, default="active") # active, inactive

    def __str__(self):
        return self.name
class RescueTeam(models.Model):
    rescue_center = models.ForeignKey(RescueCenter, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    members = models.TextField(help_text="Comma-separated list of team member names or IDs")
    status = models.CharField(max_length=40, default="active")

    def __str__(self):
        return f"{self.name} ({self.rescue_center.name})"

class EmergencyCategory(models.Model):
    name = models.CharField(max_length=100, unique=True) # e.g., Fire, Road Accident, Flood, Collapse
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class EmergencyReport(models.Model):
    SEVERITY_CHOICES = [
        ('Critical', 'Critical'),
        ('High', 'High'),
        ('Medium', 'Medium'),
        ('Low', 'Low'),
    ]
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Assigned', 'Assigned to Rescue Center'),
        ('In Progress', 'Operation In Progress'),
        ('Resolved', 'Resolved'),
        ('False Alarm', 'False Alarm'),
    ]

    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE)
    category = models.ForeignKey(EmergencyCategory, on_delete=models.SET_NULL, null=True)
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True, blank=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='High')
    description = models.TextField()
    location_details = models.TextField()
    latitude = models.CharField(max_length=50, null=True, blank=True)
    longitude = models.CharField(max_length=50, null=True, blank=True)
    supporting_image = models.ImageField(upload_to="incident_images", null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    reported_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.category} Report by {self.citizen.name} ({self.status})"

class RescueOperation(models.Model):
    report = models.OneToOneField(EmergencyReport, on_delete=models.CASCADE)
    rescue_center = models.ForeignKey(RescueCenter, on_delete=models.CASCADE)
    rescue_team = models.ForeignKey(RescueTeam, on_delete=models.SET_NULL, null=True, blank=True)
    assigned_personnel = models.TextField(help_text="Names/IDs of assigned officers")
    dispatched_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Operation for {self.report}"

class SafetyGuideline(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    document = models.FileField(upload_to="safety_guidelines", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Notification(models.Model):
    user = models.ForeignKey(Login, on_delete=models.CASCADE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}"
