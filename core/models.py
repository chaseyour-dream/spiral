from django.db import models
from django.conf import settings

class TeamMember(models.Model):
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    bio = models.TextField()
    image = models.ImageField(upload_to='team_members/', blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    twitter = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.position}"


class Valuation(models.Model):
    """Main valuation record that groups all documents together"""
    client_name = models.CharField(max_length=100)
    client_phone = models.CharField(max_length=20)
    property_address = models.TextField(blank=True)
    google_map_coordinates = models.CharField(max_length=100, blank=True)
    land_area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    road_access = models.CharField(max_length=100, blank=True)
    property_description = models.TextField(blank=True)
    market_rate_unit = models.CharField(max_length=50, blank=True)
    market_rate_value = models.CharField(max_length=100, blank=True)
    
    # New measurement fields
    plot_no = models.CharField(max_length=100, blank=True)
    area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    field_measurement = models.CharField(max_length=100, blank=True)
    minimum_length = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    minimum_breadth = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    building_measurement = models.CharField(max_length=100, blank=True)
    ground_floor_area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    first_floor_area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    second_floor_area = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    area_unit = models.CharField(max_length=50, blank=True)  # User can enter any unit
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='valuations'
    )
    
    def __str__(self):
        return f"Valuation for {self.client_name} - {self.created_at.strftime('%Y-%m-%d')}"
    
    class Meta:
        ordering = ['-created_at']


class ValuationFile(models.Model):
    FILE_TYPE_CHOICES = [
        ('citizenship', 'Citizenship'),
        ('land_ownership', 'Land Ownership Certificate'),
        ('tax_clearance', 'Tax Clearance Certificate'),
        ('blueprint', 'Blueprint/Map'),
        ('other', 'Other Documents'),
    ]
    
    valuation = models.ForeignKey(
        Valuation,
        on_delete=models.CASCADE,
        related_name='files',
        null=True,
        blank=True
    )
    file_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES)
    file = models.FileField(upload_to='valuation_files/')
    file_name = models.CharField(max_length=255, default='')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,  # Allow null for backward compatibility
        blank=True
    )
    
    def __str__(self):
        return f"{self.file_name} - {self.get_file_type_display()}"
    
    class Meta:
        ordering = ['file_type', 'uploaded_at']
