from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import (
    Usuario, Mascota, MascotaAdopcion, SolicitudAdopcion, 
    Cita, Mensaje, Venta, Servicio
)


class RegistroClienteForm(UserCreationForm):
    """
    Formulario para el registro de nuevos clientes
    """
    first_name = forms.CharField(
        max_length=150,
        required=True,
        label='Nombres',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese sus nombres'
        })
    )
    
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label='Apellidos',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese sus apellidos'
        })
    )
    
    email = forms.EmailField(
        required=True,
        label='Correo Electrónico',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com'
        })
    )
    
    rut = forms.CharField(
        max_length=12,
        required=True,
        label='RUT',
        help_text='Formato: 12345678-9',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '12345678-9'
        })
    )
    
    telefono = forms.CharField(
        max_length=15,
        required=False,
        label='Teléfono',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+56912345678'
        })
    )
    
    direccion = forms.CharField(
        required=False,
        label='Dirección',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese su dirección',
            'rows': 3
        })
    )
    
    fecha_nacimiento = forms.DateField(
        required=False,
        label='Fecha de Nacimiento',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    class Meta:
        model = Usuario
        fields = ['username', 'first_name', 'last_name', 'email', 'rut', 'telefono', 
                  'direccion', 'fecha_nacimiento', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personalizar los campos heredados de UserCreationForm
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Nombre de usuario'
        })
        self.fields['username'].label = 'Nombre de Usuario'
        
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Contraseña'
        })
        self.fields['password1'].label = 'Contraseña'
        
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirme su contraseña'
        })
        self.fields['password2'].label = 'Confirmar Contraseña'
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.rol = 'cliente'  # Asignar rol de cliente automáticamente
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    """
    Formulario personalizado para el login
    """
    username = forms.CharField(
        label='Usuario',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese su usuario'
        })
    )
    
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ingrese su contraseña'
        })
    )


class EditarPerfilForm(forms.ModelForm):
    """
    Formulario para editar el perfil del usuario
    """
    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name', 'email', 'telefono', 'direccion', 
                  'fecha_nacimiento', 'foto_perfil']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'foto_perfil': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'first_name': 'Nombres',
            'last_name': 'Apellidos',
            'email': 'Correo Electrónico',
            'telefono': 'Teléfono',
            'direccion': 'Dirección',
            'fecha_nacimiento': 'Fecha de Nacimiento',
            'foto_perfil': 'Foto de Perfil',
        }


class MascotaAdopcionForm(forms.ModelForm):
    """
    Formulario para que veterinarios agreguen mascotas en adopción
    """
    class Meta:
        model = MascotaAdopcion
        fields = ['nombre', 'especie', 'raza', 'sexo', 'edad_aproximada', 'tamano', 
                  'color', 'peso', 'descripcion', 'foto_principal', 'foto_2', 'foto_3',
                  'esterilizado', 'vacunado', 'desparasitado', 'caracter',
                  'compatible_ninos', 'compatible_perros', 'compatible_gatos', 
                  'necesidades_especiales']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'especie': forms.Select(attrs={'class': 'form-select'}),
            'raza': forms.TextInput(attrs={'class': 'form-control'}),
            'sexo': forms.Select(attrs={'class': 'form-select'}),
            'edad_aproximada': forms.NumberInput(attrs={'class': 'form-control'}),
            'tamano': forms.Select(attrs={'class': 'form-select'}),
            'color': forms.TextInput(attrs={'class': 'form-control'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'foto_principal': forms.FileInput(attrs={'class': 'form-control'}),
            'foto_2': forms.FileInput(attrs={'class': 'form-control'}),
            'foto_3': forms.FileInput(attrs={'class': 'form-control'}),
            'esterilizado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'vacunado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'desparasitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'caracter': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'compatible_ninos': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'compatible_perros': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'compatible_gatos': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'necesidades_especiales': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class SolicitudAdopcionForm(forms.ModelForm):
    """
    Formulario completo para solicitar la adopción de una mascota
    """
    class Meta:
        model = SolicitudAdopcion
        exclude = ['mascota', 'solicitante', 'estado', 'fecha_solicitud', 'fecha_revision',
                   'fecha_respuesta', 'veterinario_revisor', 'observaciones_veterinario', 
                   'motivo_rechazo']
        widgets = {
            'edad': forms.NumberInput(attrs={'class': 'form-control'}),
            'ocupacion': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono_contacto': forms.TextInput(attrs={'class': 'form-control'}),
            'email_contacto': forms.EmailInput(attrs={'class': 'form-control'}),
            'tipo_vivienda': forms.Select(attrs={'class': 'form-select'}),
            'tipo_propiedad': forms.Select(attrs={'class': 'form-select'}),
            'tiene_patio': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'tamano_vivienda': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion_completa': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'tiene_mascotas_actuales': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'descripcion_mascotas_actuales': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'experiencia_previa': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'cantidad_adultos': forms.NumberInput(attrs={'class': 'form-control'}),
            'cantidad_ninos': forms.NumberInput(attrs={'class': 'form-control'}),
            'edades_ninos': forms.TextInput(attrs={'class': 'form-control'}),
            'todos_estan_acuerdo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'quien_cuidara': forms.TextInput(attrs={'class': 'form-control'}),
            'tiempo_disponible': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'presupuesto_mensual': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'plan_vacaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'motivo_adopcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'conoce_responsabilidades': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'referencia_nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'referencia_telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'referencia_relacion': forms.TextInput(attrs={'class': 'form-control'}),
        }


class MascotaForm(forms.ModelForm):
    """
    Formulario para que veterinarios agreguen/editen mascotas de clientes
    """
    class Meta:
        model = Mascota
        fields = ['propietario', 'nombre', 'especie', 'raza', 'sexo', 'fecha_nacimiento',
                  'color', 'peso', 'microchip', 'foto', 'esterilizado', 'alergias', 'observaciones']
        widgets = {
            'propietario': forms.Select(attrs={'class': 'form-select'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'especie': forms.Select(attrs={'class': 'form-select'}),
            'raza': forms.TextInput(attrs={'class': 'form-control'}),
            'sexo': forms.Select(attrs={'class': 'form-select'}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'color': forms.TextInput(attrs={'class': 'form-control'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'microchip': forms.TextInput(attrs={'class': 'form-control'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
            'esterilizado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'alergias': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class MascotaClienteForm(forms.ModelForm):
    """
    Formulario para que CLIENTES registren SUS propias mascotas
    (sin campo propietario, se asigna automáticamente)
    """
    class Meta:
        model = Mascota
        fields = ['nombre', 'especie', 'raza', 'sexo', 'fecha_nacimiento',
                  'color', 'peso', 'microchip', 'foto', 'esterilizado', 'alergias', 'observaciones']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Firulais'}),
            'especie': forms.Select(attrs={'class': 'form-select'}),
            'raza': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Labrador'}),
            'sexo': forms.Select(attrs={'class': 'form-select'}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Café'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Ej: 15.5'}),
            'microchip': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Número de microchip'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
            'esterilizado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'alergias': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe alergias conocidas...'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Información adicional...'}),
        }


class CitaForm(forms.ModelForm):
    """
    Formulario para agendar citas
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar solo servicios activos y ordenarlos por categoría
        self.fields['servicio'].queryset = Servicio.objects.filter(activo=True).order_by('categoria', 'nombre')
        self.fields['servicio'].empty_label = "Selecciona un servicio"
        
        # Filtrar solo veterinarios activos
        self.fields['veterinario'].queryset = Usuario.objects.filter(rol='veterinario', activo=True)
        self.fields['veterinario'].empty_label = "Elige el veterinario que prefieras"
    
    class Meta:
        model = Cita
        fields = ['mascota', 'veterinario', 'servicio', 'fecha_hora', 'motivo']
        widgets = {
            'mascota': forms.Select(attrs={
                'class': 'form-select',
            }),
            'veterinario': forms.Select(attrs={
                'class': 'form-select',
            }),
            'servicio': forms.Select(attrs={
                'class': 'form-select',
            }),
            'fecha_hora': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local',
            }),
            'motivo': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe brevemente el motivo de la consulta'
            }),
        }
        labels = {
            'mascota': 'Mascota',
            'veterinario': 'Veterinario',
            'servicio': 'Servicio',
            'fecha_hora': 'Fecha y Hora',
            'motivo': 'Motivo de la Cita',
        }


class MensajeForm(forms.ModelForm):
    """
    Formulario para enviar mensajes en el chat
    """
    class Meta:
        model = Mensaje
        fields = ['contenido', 'archivo_adjunto']
        widgets = {
            'contenido': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Escribe tu mensaje...'
            }),
            'archivo_adjunto': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'contenido': '',
            'archivo_adjunto': 'Adjuntar archivo',
        }
