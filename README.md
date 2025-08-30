# isopol
Creador de políticas de seguridad para ISO 27000 series escrito en python con generador de reportes por web automático.

Herramienta web avanzada para generar políticas de seguridad de la información alineadas con la familia de normas ISO/IEC 27000.

✨ Características Principales
🛡️ 15 Tipos de Políticas: Basadas en ISO/IEC 27001, 27002 y estándares relacionados

📊 Barra de Progreso Interactiva: Seguimiento en tiempo real del completado del formulario

📝 Múltiples Formatos de Exportación: Generación en HTML y texto plano

👀 Vista Previa: Visualización del contenido antes de descargar

🎨 Interfaz Moderna: Diseño oscuro con elementos visuales mejorados

📱 Responsive: Compatible con dispositivos móviles y escritorio

🚀 Instalación Rápida
Prerrequisitos
Python 3.8 o superior

pip (gestor de paquetes de Python)

Pasos de instalación
Clona o descarga el archivo policycheck_pro.py

Instala las dependencias necesarias:


pip install flask
Ejecuta la aplicación:

bash
python policycheck_pro.py
Abre tu navegador y ve a:


http://localhost:8081

🏗️ Estructura del Proyecto

policycheck_pro/
├── policycheck_pro.py          # Aplicación principal Flask
├── templates/                  # Plantillas HTML (incrustadas en el código)
└── generated_policies/         # Directorio para políticas generadas (se crea automáticamente)

📋 Políticas Disponibles
PolicyCheck Pro incluye 15 tipos de políticas basadas en estándares ISO:

Information Security Policy (POL-ISP) - Política general de seguridad

Access Control Policy (POL-ACP) - Control de acceso y permisos

Cryptography Policy (POL-CRY) - Cifrado de datos

Asset Management Policy (POL-ASM) - Gestión de activos

Acceptable Use Policy (POL-AUP) - Uso aceptable de recursos

Logging & Monitoring Policy (POL-LMP) - Registro y monitoreo

Secure Development Policy (POL-SDP) - Desarrollo seguro

Vulnerability Management Policy (POL-VMP) - Gestión de vulnerabilidades

Backup & Recovery Policy (POL-BRP) - Respaldo y recuperación

Incident Management Policy (POL-IMP) - Gestión de incidentes

Business Continuity Policy (POL-BCP) - Continuidad del negocio

Supplier Security Policy (POL-SSP) - Seguridad de proveedores

Physical & Environmental Security Policy (POL-PHY) - Seguridad física

Cloud Security Policy (POL-CLD) - Seguridad en la nube

Privacy & PII Protection Policy (POL-PII) - Privacidad y datos personales

🎯 Uso
Generar una política
Selecciona el tipo de política: Elige entre las 15 opciones disponibles

Completa los campos comunes:

Nombre de la organización

Alcance de la política

Propietario/Responsable

Aprobador

Fecha de vigencia

Ciclo de revisión

Completa los campos específicos: Cada tipo de política tiene campos especializados

Genera y descarga: Obtén tu política en formato HTML o texto plano

Personalización
Cada política generada incluye:

Encabezado con información de la organización

Referencias a estándares ISO relevantes

Propósito y principios de la política

Lineamientos específicos personalizados

Roles y responsabilidades

Información de cumplimiento y revisión

🌟 Beneficios
Ahorro de tiempo: Genera políticas profesionales en minutos

Alineación estándar: Cumple con los requisitos de ISO/IEC 27000

Personalización: Adapta las políticas a tu organización

Consistencia: Mantén un formato uniforme en todas tus políticas

Accesibilidad: Interfaz intuitiva sin curva de aprendizaje

🔧 Personalización Avanzada
Modificar plantillas
Las plantillas HTML y TXT están incrustadas en el código. Para modificarlas:

Localiza las variables HTML_TEMPLATE y TXT_TEMPLATE

Edita el contenido usando sintaxis Jinja2

Las variables disponibles incluyen:

{{title}}: Título de la política

{{code}}: Código de la política

{{org_name}}: Nombre de la organización

{{scope}}: Alcance definido

Y todas las variables específicas de cada política

Añadir nuevos tipos de políticas
Para añadir un nuevo tipo de política:

Agrega la referencia en ISO_REFERENCES

Define campos específicos en SPECIFIC_FIELDS

La herramienta automáticamente incluirá la nueva opción en la interfaz

🤝 Contribuir
Las contribuciones son bienvenidas. 
