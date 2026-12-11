from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email: raise ValueError('Email is required')
        user = self.model(email=self.normalize_email(email), **extra); user.set_password(password); user.save(using=self._db); return user
    def create_superuser(self, email, password=None, **extra):
        extra.update(is_staff=True, is_superuser=True, is_active=True); return self.create_user(email, password, **extra)

class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        ADMIN='ADMIN','Administrator'; OPS_MANAGER='OPS_MANAGER','Operations Manager'; RESIDENT='RESIDENT','Resident'; BUSINESS='BUSINESS','Business'; COLLECTOR='COLLECTOR','Collector'
    email = models.EmailField(unique=True); first_name = models.CharField(max_length=120); last_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30, blank=True); roles = models.JSONField(default=list); is_active = models.BooleanField(default=True); auth_version = models.PositiveIntegerField(default=1); is_staff = models.BooleanField(default=False); date_joined = models.DateTimeField(auto_now_add=True)
    objects = UserManager(); USERNAME_FIELD = 'email'; REQUIRED_FIELDS = []
    def has_role(self, role): return self.is_superuser or role in self.roles

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    organization_name = models.CharField(max_length=255, blank=True); address = models.TextField(blank=True)
    def __str__(self): return self.user.email


class StaffRoleAuditLog(models.Model):
    actor = models.ForeignKey(User, on_delete=models.PROTECT, related_name='staff_role_audits_made')
    target = models.ForeignKey(User, on_delete=models.PROTECT, related_name='staff_role_audits_received')
    action = models.CharField(max_length=64)
    previous_roles = models.JSONField(default=list)
    new_roles = models.JSONField(default=list)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        default_permissions = ()
        ordering = ['created_at', 'pk']
