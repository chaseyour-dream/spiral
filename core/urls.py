from django.urls import path
from .views import (
    HomeView, AboutView, TeamView, ValuationView,
    create_valuation_form, create_valuation_file, edit_file, view_file,
    delete_file, delete_valuation, generate_valuation_pdf, send_valuation_email
)
app_name = 'core'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('team/', TeamView.as_view(), name='team'),
    path('valuation/', ValuationView.as_view(), name='valuation'),
    path('valuation/create/', create_valuation_form, name='create_valuation_form'),
    path('valuation/files/create/', create_valuation_file, name='create_valuation_file'),
    path('valuation/files/<int:file_id>/view/', view_file, name='view_file'),
    path('valuation/valuations/<int:valuation_id>/edit/', edit_file, name='edit_valuation'),
    path('valuation/valuations/<int:valuation_id>/delete/', delete_valuation, name='delete_valuation'),
    path('valuation/valuations/<int:valuation_id>/generate-pdf/', generate_valuation_pdf, name='generate_valuation_pdf'),
    path('valuation/valuations/<int:valuation_id>/send-email/', send_valuation_email, name='send_valuation_email'),
]
