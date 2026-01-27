from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.conf import settings
from decimal import Decimal
import os
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from PyPDF2 import PdfMerger, PdfReader
from .models import TeamMember, ValuationFile, Valuation

# Create your views here.

class HomeView(TemplateView):
    template_name = 'core/home.html'

class AboutView(TemplateView):
    template_name = 'core/about.html'

class TeamView(TemplateView):
    template_name = 'core/team.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Fetch active team members ordered by order field
        context['leadership_team'] = TeamMember.objects.filter(is_active=True, order__lt=10).order_by('order')
        context['team_members'] = TeamMember.objects.filter(is_active=True, order__gte=10).order_by('order')
        return context

class ValuationView(LoginRequiredMixin, TemplateView):
    template_name = 'core/valuation.html'
    login_url = '/accounts/login/'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Check if user is admin or superuser
        is_admin = user.is_superuser or user.is_staff
        
        if is_admin:
            # Admins can see all valuations
            valuations = Valuation.objects.all().prefetch_related('files')
            context['valuations'] = valuations
            context['is_admin'] = True
        else:
            # Normal users see no valuations and no create functionality
            context['valuations'] = Valuation.objects.none()
            context['is_admin'] = False
            
        return context

@login_required
def create_valuation_form(request):
    """Display the create valuation form"""
    # Check if user is admin or superuser
    if not (request.user.is_superuser or request.user.is_staff):
        raise Http404("Permission denied")
    
    context = {
        'file': None,  # Explicitly set file to None for create mode
        'files': ValuationFile.objects.all(),
        'is_admin': request.user.is_superuser or request.user.is_staff,
    }
    return render(request, 'core/valuation.html', context)

@login_required
@require_POST
def create_valuation_file(request):
    try:
        # Check if user is admin or superuser
        if not (request.user.is_superuser or request.user.is_staff):
            return JsonResponse({'success': False, 'message': 'Permission denied'})
        
        # Get form data
        client_name = request.POST.get('client_name', '')
        client_phone = request.POST.get('client_phone', '')
        google_map_coordinates = request.POST.get('googleMapCoordinates', '')
        road_name = request.POST.get('road_name', '')
        street_number = request.POST.get('street_number', '')
        land_area = request.POST.get('landArea', '')
        road_access = request.POST.get('roadAccess', '')
        property_description = request.POST.get('propertyDescription', '')
        market_rate_unit = request.POST.get('market_rate_unit', '')
        market_rate_value = request.POST.get('market_rate_value', '')
        
        # Get new measurement fields
        plot_no = request.POST.get('plot_no', '')
        area = request.POST.get('area', '')
        field_measurement = request.POST.get('field_measurement', '')
        minimum_length = request.POST.get('minimum_length', '')
        minimum_breadth = request.POST.get('minimum_breadth', '')
        building_measurement = request.POST.get('building_measurement', '')
        ground_floor_area = request.POST.get('ground_floor_area', '')
        first_floor_area = request.POST.get('first_floor_area', '')
        second_floor_area = request.POST.get('second_floor_area', '')
        area_unit = request.POST.get('area_unit', '')
        
        print(f"DEBUG: Form data received - client_name: {client_name}, client_phone: {client_phone}")
        print(f"DEBUG: FILES keys: {list(request.FILES.keys())}")
        
        # Create the Valuation record first
        valuation = Valuation.objects.create(
            client_name=client_name,
            client_phone=client_phone,
            google_map_coordinates=google_map_coordinates,
            property_address=f"{road_name} {street_number}".strip() if road_name or street_number else '',
            land_area=Decimal(land_area) if land_area else None,
            road_access=road_access,
            property_description=property_description,
            market_rate_unit=market_rate_unit,
            market_rate_value=market_rate_value,
            plot_no=plot_no,
            area=Decimal(area) if area else None,
            field_measurement=field_measurement,
            minimum_length=Decimal(minimum_length) if minimum_length else None,
            minimum_breadth=Decimal(minimum_breadth) if minimum_breadth else None,
            building_measurement=building_measurement,
            ground_floor_area=Decimal(ground_floor_area) if ground_floor_area else None,
            first_floor_area=Decimal(first_floor_area) if first_floor_area else None,
            second_floor_area=Decimal(second_floor_area) if second_floor_area else None,
            area_unit=area_unit,
            user=request.user
        )
        
        print(f"DEBUG: Created Valuation with ID: {valuation.id}")
        
        # Handle file uploads
        file_types = {
            'nagrita': 'citizenship',
            'lalpurja': 'land_ownership', 
            'tiro_treko': 'tax_clearance',
            'napi_naksa': 'blueprint',
            'charkilla': 'other',
            'ward_sifaris': 'other',
            'ghar_sampanna': 'other',
            'darta': 'other',
            'renew': 'other',
            'valuation_report': 'other',
            'site_plan': 'blueprint',
            'other': 'other'
        }
        
        files_created = 0
        for field_name, file_type in file_types.items():
            if field_name in request.FILES and request.FILES[field_name]:
                uploaded_files = request.FILES.getlist(field_name)
                print(f"DEBUG: {field_name} has {len(uploaded_files)} files")
                for i, uploaded_file in enumerate(uploaded_files):
                    print(f"DEBUG: Creating {field_name} file {i+1}: {uploaded_file.name}")
                    ValuationFile.objects.create(
                        valuation=valuation,
                        file_type=file_type,
                        file=uploaded_file,
                        file_name=uploaded_file.name,
                        user=request.user
                    )
                    files_created += 1
        
        if files_created == 0:
            print("DEBUG: No files uploaded, but valuation created")
        
        return JsonResponse({
            'success': True,
            'message': f'Successfully created valuation record for {client_name}',
            'valuation_id': valuation.id
        })
            
    except Exception as e:
        import traceback
        error_msg = f"Error: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        print(error_msg)
        return JsonResponse({
            'success': False,
            'message': error_msg
        })

@login_required
def view_file(request, file_id):
    # Check if user is admin or superuser
    if not (request.user.is_superuser or request.user.is_staff):
        raise Http404("Permission denied")
    
    file = get_object_or_404(ValuationFile, id=file_id)
    
    # Serve the file for download/viewing
    if file.file:
        # Determine content type based on file extension
        content_type = 'application/octet-stream'
        if file.file.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')):
            content_type = 'image/jpeg' if file.file.name.lower().endswith(('.jpg', '.jpeg')) else 'image/png' if file.file.name.lower().endswith('.png') else 'image/gif'
        elif file.file.name.lower().endswith('.pdf'):
            content_type = 'application/pdf'
        elif file.file.name.lower().endswith('.txt'):
            content_type = 'text/plain'
        elif file.file.name.lower().endswith(('.doc', '.docx')):
            content_type = 'application/msword'
        elif file.file.name.lower().endswith(('.xls', '.xlsx')):
            content_type = 'application/vnd.ms-excel'
        
        response = HttpResponse(file.file, content_type=content_type)
        response['Content-Disposition'] = f'inline; filename="{file.file_name}"'
        # Add CORS headers to allow preview in iframe
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET'
        response['Access-Control-Allow-Headers'] = 'Content-Type'
        return response
    else:
        raise Http404("File not found")

@login_required
def edit_file(request, valuation_id):
    print(f"DEBUG: edit_file view called with method: {request.method}, valuation_id: {valuation_id}")
    
    # Check if user is admin or superuser
    if not (request.user.is_superuser or request.user.is_staff):
        raise Http404("Permission denied")
    
    valuation = get_object_or_404(Valuation, id=valuation_id)
    files = valuation.files.all()
    print(f"DEBUG: Found valuation: {valuation.id} with {files.count()} files")
    
    if request.method == 'POST':
        print(f"DEBUG: Processing POST request")
        
        # Check if a specific file is marked for removal
        remove_file_id = request.POST.get('remove_file_id')
        if remove_file_id:
            try:
                file_to_remove = get_object_or_404(ValuationFile, id=remove_file_id)
                if file_to_remove.file:
                    file_to_remove.file.delete()
                file_to_remove.delete()
                return JsonResponse({
                    'success': True,
                    'message': 'File removed successfully'
                })
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'message': f'Error removing file: {str(e)}'
                })
        
        # Update the valuation with new data
        valuation.client_name = request.POST.get('client_name', valuation.client_name)
        valuation.client_phone = request.POST.get('client_phone', valuation.client_phone)
        valuation.google_map_coordinates = request.POST.get('google_map_coordinates', valuation.google_map_coordinates)
        
        # Handle the new fields
        road_name = request.POST.get('road_name', '')
        street_number = request.POST.get('street_number', '')
        land_area = request.POST.get('landArea', '')
        road_access = request.POST.get('roadAccess', '')
        property_description = request.POST.get('propertyDescription', '')
        market_rate_unit = request.POST.get('market_rate_unit', '')
        market_rate_value = request.POST.get('market_rate_value', '')
        
        # Get new measurement fields
        plot_no = request.POST.get('plot_no', '')
        area = request.POST.get('area', '')
        field_measurement = request.POST.get('field_measurement', '')
        minimum_length = request.POST.get('minimum_length', '')
        minimum_breadth = request.POST.get('minimum_breadth', '')
        building_measurement = request.POST.get('building_measurement', '')
        ground_floor_area = request.POST.get('ground_floor_area', '')
        first_floor_area = request.POST.get('first_floor_area', '')
        second_floor_area = request.POST.get('second_floor_area', '')
        area_unit = request.POST.get('area_unit', '')
        
        # Update property address
        if road_name or street_number:
            combined_address = f"{road_name} {street_number}".strip()
            valuation.property_address = combined_address
        
        # Update other fields
        valuation.land_area = Decimal(land_area) if land_area else valuation.land_area
        valuation.road_access = road_access or valuation.road_access
        valuation.property_description = property_description or valuation.property_description
        valuation.market_rate_unit = market_rate_unit or valuation.market_rate_unit
        valuation.market_rate_value = market_rate_value or valuation.market_rate_value
        
        # Update measurement fields
        valuation.plot_no = plot_no or valuation.plot_no
        valuation.area = Decimal(area) if area else valuation.area
        valuation.field_measurement = field_measurement or valuation.field_measurement
        valuation.minimum_length = Decimal(minimum_length) if minimum_length else valuation.minimum_length
        valuation.minimum_breadth = Decimal(minimum_breadth) if minimum_breadth else valuation.minimum_breadth
        valuation.building_measurement = building_measurement or valuation.building_measurement
        valuation.ground_floor_area = Decimal(ground_floor_area) if ground_floor_area else valuation.ground_floor_area
        valuation.first_floor_area = Decimal(first_floor_area) if first_floor_area else valuation.first_floor_area
        valuation.second_floor_area = Decimal(second_floor_area) if second_floor_area else valuation.second_floor_area
        valuation.area_unit = area_unit or valuation.area_unit
        
        # Handle new file uploads - ADD new files, don't replace
        print(f"DEBUG: Edit mode - request.FILES keys: {list(request.FILES.keys())}")
        
        file_types = {
            'nagrita': 'citizenship',
            'lalpurja': 'land_ownership', 
            'tiro_treko': 'tax_clearance',
            'napi_naksa': 'blueprint',
            'charkilla': 'other',
            'ward_sifaris': 'other',
            'ghar_sampanna': 'other',
            'darta': 'other',
            'renew': 'other',
            'valuation_report': 'other',
            'site_plan': 'blueprint',
            'other': 'other'
        }
        
        # Create new ValuationFile objects for uploaded files
        for field_name, file_type in file_types.items():
            if field_name in request.FILES and request.FILES[field_name]:
                uploaded_files = request.FILES.getlist(field_name)
                print(f"DEBUG: Edit mode - {field_name} has {len(uploaded_files)} files")
                for i, uploaded_file in enumerate(uploaded_files):
                    print(f"DEBUG: Creating new {field_name} file {i+1}: {uploaded_file.name}")
                    ValuationFile.objects.create(
                        valuation=valuation,
                        file_type=file_type,
                        file=uploaded_file,
                        file_name=uploaded_file.name,
                        user=request.user
                    )
        
        try:
            valuation.save()
            return JsonResponse({
                'success': True,
                'message': 'Valuation updated successfully'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error updating valuation: {str(e)}'
            })
    
    # For GET request, render the edit form
    # Get the first file to display in the template (for backward compatibility)
    first_file = files.first() if files.exists() else None
    
    context = {
        'valuation': valuation,
        'file': first_file,  # For backward compatibility with template
        'files': files,
        'is_admin': request.user.is_superuser or request.user.is_staff,
    }
    return render(request, 'core/valuation.html', context)

@login_required
@require_POST
def delete_file(request, file_id):
    # Check if user is admin or superuser
    if not (request.user.is_superuser or request.user.is_staff):
        return JsonResponse({'success': False, 'message': 'Permission denied'})
    
    file = get_object_or_404(ValuationFile, id=file_id)
    
    try:
        # Delete the file from storage and database
        if file.file:
            file.file.delete()
        file.delete()
        
        return JsonResponse({
            'success': True,
            'message': 'File deleted successfully'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error deleting file: {str(e)}'
        })

@login_required
@require_POST
def delete_valuation(request, valuation_id):
    # Check if user is admin or superuser
    if not (request.user.is_superuser or request.user.is_staff):
        return JsonResponse({'success': False, 'message': 'Permission denied'})
    
    valuation = get_object_or_404(Valuation, id=valuation_id)
    
    try:
        # Delete all associated files and the valuation
        files = valuation.files.all()
        for file in files:
            if file.file:
                file.file.delete()
            file.delete()
        
        valuation.delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Valuation and all associated files deleted successfully'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error deleting valuation: {str(e)}'
        })


@login_required
@require_POST
def generate_valuation_pdf(request, valuation_id):
    """Generate a comprehensive PDF report for a valuation"""
    # Check if user is admin or superuser
    if not (request.user.is_superuser or request.user.is_staff):
        return JsonResponse({'success': False, 'message': 'Permission denied'})
    
    valuation = get_object_or_404(Valuation, id=valuation_id)
    
    try:
        # Create a BytesIO buffer for the PDF
        buffer = BytesIO()
        
        # Create the PDF document
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#283593'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        normal_style = styles['Normal']
        normal_style.fontSize = 11
        normal_style.leading = 14
        
        # Add title
        title = Paragraph("PROPERTY VALUATION REPORT", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Add company info
        company_info = Paragraph(
            "<b>Spiral Engineering & Educational Consultancy Pvt. Ltd.</b><br/>"
            "Engineering Excellence, Educational Innovation",
            ParagraphStyle('CompanyInfo', parent=normal_style, alignment=TA_CENTER)
        )
        elements.append(company_info)
        elements.append(Spacer(1, 0.5*inch))
        
        # Client Information Section
        elements.append(Paragraph("CLIENT INFORMATION", heading_style))
        
        # Parse property address to separate road name and street number
        road_name = ''
        street_number = ''
        if valuation.property_address:
            parts = valuation.property_address.rsplit(' ', 1)
            if len(parts) == 2:
                road_name = parts[0]
                street_number = parts[1]
            else:
                road_name = valuation.property_address
        
        client_data = [
            ['Client Name:', valuation.client_name or 'N/A'],
            ['Phone Number:', valuation.client_phone or 'N/A'],
            ['Road Name:', road_name or 'N/A'],
            ['Street Number:', street_number or 'N/A'],
            ['Report Date:', valuation.created_at.strftime('%Y-%m-%d %H:%M')],
        ]
        
        client_table = Table(client_data, colWidths=[2.2*inch, 3.8*inch])
        client_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(client_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Property Details Section - Only show if there are values
        property_data = []
        if valuation.land_area:
            property_data.append(['Land Area:', f"{valuation.land_area} sq. units"])
        if valuation.road_access:
            property_data.append(['Road Access:', valuation.road_access])
        if valuation.google_map_coordinates:
            property_data.append(['Google Map Coordinates:', valuation.google_map_coordinates])
        
        if property_data:
            elements.append(Paragraph("PROPERTY DETAILS", heading_style))
            property_table = Table(property_data, colWidths=[2.2*inch, 3.8*inch])
            property_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f5e9')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            elements.append(property_table)
            elements.append(Spacer(1, 0.3*inch))
        
        # Market Rate Section - Always show
        elements.append(Paragraph("MARKET RATE INFORMATION", heading_style))
        
        # Get unit display name
        unit_display = {
            'sqft': 'Square Feet',
            'sqm': 'Square Meter',
            'ropani': 'रोपनी (Ropani)',
            'ana': 'आना (Ana)',
            'haat': 'हाट (Haat)',
            'bigha': 'बिघा (Bigha)',
            'katha': 'कठा (Katha)',
            'dhur': 'धुर (Dhur)',
        }.get(valuation.market_rate_unit, valuation.market_rate_unit) if valuation.market_rate_unit else 'N/A'
        
        market_data = [
            ['Market Rate Per Unit:', unit_display],
            ['Market Rate Value:', valuation.market_rate_value or 'N/A'],
        ]
        
        market_table = Table(market_data, colWidths=[2.2*inch, 3.8*inch])
        market_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#fff3e0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(market_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Property Measurements Section
        if any([valuation.plot_no, valuation.area, valuation.field_measurement, 
                valuation.minimum_length, valuation.minimum_breadth, valuation.building_measurement,
                valuation.ground_floor_area, valuation.first_floor_area, valuation.second_floor_area]):
            elements.append(Paragraph("PROPERTY MEASUREMENTS", heading_style))
            
            # Get area unit display
            area_unit_display = 'Sq.Ft' if valuation.area_unit == 'sqft' else 'Sq.M' if valuation.area_unit == 'sqm' else valuation.area_unit
            
            measurement_data = []
            if valuation.plot_no:
                measurement_data.append(['Plot No:', valuation.plot_no])
            if valuation.area:
                measurement_data.append(['Area:', f"{valuation.area} {area_unit_display}"])
            if valuation.field_measurement:
                measurement_data.append(['Field Measurement:', valuation.field_measurement])
            if valuation.minimum_length:
                measurement_data.append(['Minimum Length:', f"{valuation.minimum_length} units"])
            if valuation.minimum_breadth:
                measurement_data.append(['Minimum Breadth:', f"{valuation.minimum_breadth} units"])
            if valuation.building_measurement:
                measurement_data.append(['Building Measurement:', valuation.building_measurement])
            if valuation.ground_floor_area:
                measurement_data.append(['Ground Floor Area:', f"{valuation.ground_floor_area} {area_unit_display}"])
            if valuation.first_floor_area:
                measurement_data.append(['First Floor Area:', f"{valuation.first_floor_area} {area_unit_display}"])
            if valuation.second_floor_area:
                measurement_data.append(['Second Floor Area:', f"{valuation.second_floor_area} {area_unit_display}"])
            
            if measurement_data:
                measurement_table = Table(measurement_data, colWidths=[2.2*inch, 3.8*inch])
                measurement_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e1f5fe')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                    ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ]))
                elements.append(measurement_table)
                elements.append(Spacer(1, 0.3*inch))
        
        # Additional Description Section
        if valuation.property_description:
            elements.append(Paragraph("ADDITIONAL NOTES", heading_style))
            description_info = Paragraph(valuation.property_description, normal_style)
            elements.append(description_info)
            elements.append(Spacer(1, 0.3*inch))
        
        # Documents Section
        files = valuation.files.all().order_by('file_type', 'uploaded_at')
        if files.exists():
            elements.append(Paragraph("DOCUMENT SUMMARY", heading_style))
            
            doc_data = [['#', 'Document Type', 'File Name', 'Format', 'Upload Date']]
            for idx, file in enumerate(files, 1):
                # Get file extension
                file_ext = file.file_name.split('.')[-1].upper() if '.' in file.file_name else 'N/A'
                
                doc_data.append([
                    str(idx),
                    file.get_file_type_display(),
                    file.file_name[:35] + '...' if len(file.file_name) > 35 else file.file_name,
                    file_ext,
                    file.uploaded_at.strftime('%Y-%m-%d')
                ])
            
            doc_table = Table(doc_data, colWidths=[0.4*inch, 1.6*inch, 2.5*inch, 0.6*inch, 0.9*inch])
            doc_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (3, 0), (3, -1), 'CENTER'),  # Center align format column
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('TOPPADDING', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            elements.append(doc_table)
            elements.append(Spacer(1, 0.2*inch))
            
            # Add note about PDF documents
            pdf_count = files.filter(file__iendswith='.pdf').count()
            if pdf_count > 0:
                note = Paragraph(
                    f"<i>Note: {pdf_count} PDF document(s) are attached at the end of this report. "
                    "Each document starts on a new page.</i>",
                    ParagraphStyle('Note', parent=normal_style, fontSize=9, textColor=colors.grey, alignment=TA_LEFT)
                )
                elements.append(note)
                elements.append(Spacer(1, 0.3*inch))
        
        # Footer
        elements.append(Spacer(1, 0.5*inch))
        footer_text = Paragraph(
            "<i>This is a computer-generated report from Spiral Engineering & Educational Consultancy Pvt. Ltd.</i><br/>"
            f"<i>Generated on: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}</i>",
            ParagraphStyle('Footer', parent=normal_style, fontSize=9, textColor=colors.grey, alignment=TA_CENTER)
        )
        elements.append(footer_text)
        
        # Build the main PDF
        doc.build(elements)
        
        # Get the value of the BytesIO buffer
        main_pdf_data = buffer.getvalue()
        buffer.close()
        
        # Now merge with uploaded PDFs - each document starts on a new page
        merger = PdfMerger()
        
        # Add the main report
        main_pdf_buffer = BytesIO(main_pdf_data)
        merger.append(main_pdf_buffer)
        
        # Add all PDF files from the valuation
        # Each PDF will start on a new page automatically
        pdf_files = files.filter(file__iendswith='.pdf').order_by('file_type', 'uploaded_at')
        
        if pdf_files.exists():
            # Add a separator page before attached documents
            separator_buffer = BytesIO()
            separator_doc = SimpleDocTemplate(separator_buffer, pagesize=A4,
                                            rightMargin=72, leftMargin=72,
                                            topMargin=72, bottomMargin=18)
            separator_elements = []
            
            separator_title = Paragraph(
                "ATTACHED DOCUMENTS",
                ParagraphStyle('SeparatorTitle', 
                             parent=heading_style, 
                             fontSize=20,
                             alignment=TA_CENTER,
                             spaceAfter=20)
            )
            separator_elements.append(Spacer(1, 2*inch))
            separator_elements.append(separator_title)
            separator_elements.append(Spacer(1, 0.5*inch))
            
            separator_text = Paragraph(
                "The following pages contain all the uploaded documents for this valuation.<br/>"
                "Each document is presented in its original format.",
                ParagraphStyle('SeparatorText', 
                             parent=normal_style, 
                             alignment=TA_CENTER,
                             fontSize=12)
            )
            separator_elements.append(separator_text)
            
            separator_doc.build(separator_elements)
            separator_pdf_data = separator_buffer.getvalue()
            separator_buffer.close()
            
            # Add separator page
            separator_pdf_buffer = BytesIO(separator_pdf_data)
            merger.append(separator_pdf_buffer)
            separator_pdf_buffer.close()
            
            # Add each PDF file - they will automatically start on new pages
            for idx, pdf_file in enumerate(pdf_files, 1):
                try:
                    pdf_path = pdf_file.file.path
                    if os.path.exists(pdf_path):
                        # Read the PDF to verify it's valid
                        with open(pdf_path, 'rb') as f:
                            pdf_reader = PdfReader(f)
                            num_pages = len(pdf_reader.pages)
                            
                        # Append the entire PDF - it will start on a new page
                        merger.append(pdf_path)
                        print(f"Added PDF {idx}: {pdf_file.file_name} ({num_pages} pages)")
                except Exception as e:
                    print(f"Error adding PDF {pdf_file.file_name}: {str(e)}")
                    continue
        
        # Write the merged PDF to a new buffer
        final_buffer = BytesIO()
        merger.write(final_buffer)
        merger.close()
        main_pdf_buffer.close()
        
        # Get the final PDF
        final_pdf = final_buffer.getvalue()
        final_buffer.close()
        
        # Create the HTTP response
        response = HttpResponse(final_pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="valuation_report_{valuation_id}_{valuation.client_name.replace(" ", "_")}.pdf"'
        
        return response
        
    except Exception as e:
        import traceback
        error_msg = f"Error generating PDF: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        print(error_msg)
        return JsonResponse({
            'success': False,
            'message': error_msg
        })


@login_required
@require_POST
def send_valuation_email(request, valuation_id):
    """Send valuation PDF report via email"""
    # Check if user is admin or superuser
    if not (request.user.is_superuser or request.user.is_staff):
        return JsonResponse({'success': False, 'message': 'Permission denied'})
    
    valuation = get_object_or_404(Valuation, id=valuation_id)
    
    try:
        # Get email details from request
        recipient_email = request.POST.get('recipient_email', '').strip()
        custom_message = request.POST.get('email_message', '').strip()
        
        # Validate email
        if not recipient_email:
            return JsonResponse({'success': False, 'message': 'Recipient email is required'})
        
        # Generate PDF (reuse the PDF generation logic)
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Define styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#283593'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        normal_style = styles['Normal']
        normal_style.fontSize = 11
        normal_style.leading = 14
        
        # Add title
        title = Paragraph("PROPERTY VALUATION REPORT", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Add company info
        company_info = Paragraph(
            "<b>Spiral Engineering & Educational Consultancy Pvt. Ltd.</b><br/>"
            "Engineering Excellence, Educational Innovation",
            ParagraphStyle('CompanyInfo', parent=normal_style, alignment=TA_CENTER)
        )
        elements.append(company_info)
        elements.append(Spacer(1, 0.5*inch))
        
        # Client Information Section
        elements.append(Paragraph("CLIENT INFORMATION", heading_style))
        
        # Parse property address
        road_name = ''
        street_number = ''
        if valuation.property_address:
            parts = valuation.property_address.rsplit(' ', 1)
            if len(parts) == 2:
                road_name = parts[0]
                street_number = parts[1]
            else:
                road_name = valuation.property_address
        
        client_data = [
            ['Client Name:', valuation.client_name or 'N/A'],
            ['Phone Number:', valuation.client_phone or 'N/A'],
            ['Road Name:', road_name or 'N/A'],
            ['Street Number:', street_number or 'N/A'],
            ['Report Date:', valuation.created_at.strftime('%Y-%m-%d %H:%M')],
        ]
        
        client_table = Table(client_data, colWidths=[2.2*inch, 3.8*inch])
        client_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(client_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Property Details Section - Only show if there are values
        property_data = []
        if valuation.land_area:
            property_data.append(['Land Area:', f"{valuation.land_area} sq. units"])
        if valuation.road_access:
            property_data.append(['Road Access:', valuation.road_access])
        if valuation.google_map_coordinates:
            property_data.append(['Google Map Coordinates:', valuation.google_map_coordinates])
        
        if property_data:
            elements.append(Paragraph("PROPERTY DETAILS", heading_style))
            property_table = Table(property_data, colWidths=[2.2*inch, 3.8*inch])
            property_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f5e9')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            elements.append(property_table)
            elements.append(Spacer(1, 0.3*inch))
        
        # Market Rate Section
        elements.append(Paragraph("MARKET RATE INFORMATION", heading_style))
        
        unit_display = {
            'sqft': 'Square Feet',
            'sqm': 'Square Meter',
            'ropani': 'रोपनी (Ropani)',
            'ana': 'आना (Ana)',
            'haat': 'हाट (Haat)',
            'bigha': 'बिघा (Bigha)',
            'katha': 'कठा (Katha)',
            'dhur': 'धुर (Dhur)',
        }.get(valuation.market_rate_unit, valuation.market_rate_unit) if valuation.market_rate_unit else 'N/A'
        
        market_data = [
            ['Market Rate Per Unit:', unit_display],
            ['Market Rate Value:', valuation.market_rate_value or 'N/A'],
        ]
        
        market_table = Table(market_data, colWidths=[2.2*inch, 3.8*inch])
        market_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#fff3e0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        elements.append(market_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Additional Description
        if valuation.property_description:
            elements.append(Paragraph("ADDITIONAL NOTES", heading_style))
            description_info = Paragraph(valuation.property_description, normal_style)
            elements.append(description_info)
            elements.append(Spacer(1, 0.3*inch))
        
        # Documents Section
        files = valuation.files.all().order_by('file_type', 'uploaded_at')
        if files.exists():
            elements.append(Paragraph("DOCUMENT SUMMARY", heading_style))
            
            doc_data = [['#', 'Document Type', 'File Name', 'Format', 'Upload Date']]
            for idx, file in enumerate(files, 1):
                file_ext = file.file_name.split('.')[-1].upper() if '.' in file.file_name else 'N/A'
                doc_data.append([
                    str(idx),
                    file.get_file_type_display(),
                    file.file_name[:35] + '...' if len(file.file_name) > 35 else file.file_name,
                    file_ext,
                    file.uploaded_at.strftime('%Y-%m-%d')
                ])
            
            doc_table = Table(doc_data, colWidths=[0.4*inch, 1.6*inch, 2.5*inch, 0.6*inch, 0.9*inch])
            doc_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (3, 0), (3, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('TOPPADDING', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            elements.append(doc_table)
            elements.append(Spacer(1, 0.2*inch))
            
            pdf_count = files.filter(file__iendswith='.pdf').count()
            if pdf_count > 0:
                note = Paragraph(
                    f"<i>Note: {pdf_count} PDF document(s) are attached at the end of this report. "
                    "Each document starts on a new page.</i>",
                    ParagraphStyle('Note', parent=normal_style, fontSize=9, textColor=colors.grey, alignment=TA_LEFT)
                )
                elements.append(note)
                elements.append(Spacer(1, 0.3*inch))
        
        # Footer
        elements.append(Spacer(1, 0.5*inch))
        footer_text = Paragraph(
            "<i>This is a computer-generated report from Spiral Engineering & Educational Consultancy Pvt. Ltd.</i><br/>"
            f"<i>Generated on: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}</i>",
            ParagraphStyle('Footer', parent=normal_style, fontSize=9, textColor=colors.grey, alignment=TA_CENTER)
        )
        elements.append(footer_text)
        
        # Build PDF
        doc.build(elements)
        main_pdf_data = buffer.getvalue()
        buffer.close()
        
        # Merge with uploaded PDFs
        merger = PdfMerger()
        main_pdf_buffer = BytesIO(main_pdf_data)
        merger.append(main_pdf_buffer)
        
        pdf_files = files.filter(file__iendswith='.pdf').order_by('file_type', 'uploaded_at')
        
        if pdf_files.exists():
            # Add separator page
            separator_buffer = BytesIO()
            separator_doc = SimpleDocTemplate(separator_buffer, pagesize=A4,
                                            rightMargin=72, leftMargin=72,
                                            topMargin=72, bottomMargin=18)
            separator_elements = []
            
            separator_title = Paragraph(
                "ATTACHED DOCUMENTS",
                ParagraphStyle('SeparatorTitle', 
                             parent=heading_style, 
                             fontSize=20,
                             alignment=TA_CENTER,
                             spaceAfter=20)
            )
            separator_elements.append(Spacer(1, 2*inch))
            separator_elements.append(separator_title)
            separator_elements.append(Spacer(1, 0.5*inch))
            
            separator_text = Paragraph(
                "The following pages contain all the uploaded documents for this valuation.<br/>"
                "Each document is presented in its original format.",
                ParagraphStyle('SeparatorText', 
                             parent=normal_style, 
                             alignment=TA_CENTER,
                             fontSize=12)
            )
            separator_elements.append(separator_text)
            
            separator_doc.build(separator_elements)
            separator_pdf_data = separator_buffer.getvalue()
            separator_buffer.close()
            
            separator_pdf_buffer = BytesIO(separator_pdf_data)
            merger.append(separator_pdf_buffer)
            separator_pdf_buffer.close()
            
            # Add PDF files
            for pdf_file in pdf_files:
                try:
                    pdf_path = pdf_file.file.path
                    if os.path.exists(pdf_path):
                        merger.append(pdf_path)
                except Exception as e:
                    print(f"Error adding PDF {pdf_file.file_name}: {str(e)}")
                    continue
        
        # Write final PDF
        final_buffer = BytesIO()
        merger.write(final_buffer)
        merger.close()
        main_pdf_buffer.close()
        
        final_pdf = final_buffer.getvalue()
        final_buffer.close()
        
        # Prepare email
        from django.core.mail import EmailMessage
        
        subject = f"Property Valuation Report - {valuation.client_name}"
        
        # Build email body
        email_body = f"""
Dear Recipient,

Please find attached the property valuation report for {valuation.client_name}.

Report Details:
- Client Name: {valuation.client_name}
- Phone: {valuation.client_phone}
- Property Address: {valuation.property_address or 'N/A'}
- Report Date: {valuation.created_at.strftime('%Y-%m-%d %H:%M')}
"""
        
        if custom_message:
            email_body += f"\n\nAdditional Message:\n{custom_message}\n"
        
        email_body += """

This report has been generated by Spiral Engineering & Educational Consultancy Pvt. Ltd.

Best regards,
Spiral Engineering & Educational Consultancy Pvt. Ltd.
Engineering Excellence, Educational Innovation
"""
        
        # Create email
        email = EmailMessage(
            subject=subject,
            body=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient_email],
        )
        
        # Attach PDF
        filename = f"valuation_report_{valuation_id}_{valuation.client_name.replace(' ', '_')}.pdf"
        email.attach(filename, final_pdf, 'application/pdf')
        
        # Send email
        email.send(fail_silently=False)
        
        return JsonResponse({
            'success': True,
            'message': f'Email sent successfully to {recipient_email}'
        })
        
    except Exception as e:
        import traceback
        error_msg = f"Error sending email: {str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        print(error_msg)
        return JsonResponse({
            'success': False,
            'message': str(e)
        })
