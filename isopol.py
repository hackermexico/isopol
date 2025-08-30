#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
PolicyCheck Pro (ISO 27000 Series) - Versión Mejorada
Creador de políticas basado en la serie ISO/IEC 27000 con interfaz mejorada y generación de reportes HTML.
- Interfaz web mejorada con Flask
- Generación de políticas en formato HTML y texto plano
- Sistema de progreso y barra de estado
- Exportación múltiple de formatos
"""

from flask import Flask, request, make_response, render_template_string, redirect, url_for, jsonify
from datetime import datetime
import textwrap
import os
import time
from typing import Dict, List, Tuple

app = Flask(__name__)

# ----------------------------
# Configuración / Datos base
# ----------------------------

ISO_REFERENCES = {
    # Núcleo 27001/27002 (2022)
    "Information Security Policy": {
        "iso": ["ISO/IEC 27001 cl.5, cl.6, cl.9", "ISO/IEC 27002: A.5, A.6"],
        "code": "POL-ISP",
        "description": "Política general de seguridad de la información que establece el marco para el ISMS"
    },
    "Access Control Policy": {
        "iso": ["ISO/IEC 27002: A.5 (Organizational), A.8 (Technological) - Access control",
                "ISO/IEC 27001 cl.9.1 (Monitoring)"],
        "code": "POL-ACP",
        "description": "Política de control de acceso para gestionar privilegios y permisos"
    },
    "Cryptography Policy": {
        "iso": ["ISO/IEC 27002: A.8.24-8.28 (Criptografía)", "ISO/IEC 27001 Annex A"],
        "code": "POL-CRY",
        "description": "Política de cifrado para proteger datos en reposo y en tránsito"
    },
    "Asset Management Policy": {
        "iso": ["ISO/IEC 27002: A.5 (Inventario y responsabilidades de activos)"],
        "code": "POL-ASM",
        "description": "Política de gestión de activos para identificar, clasificar y proteger recursos"
    },
    "Acceptable Use Policy": {
        "iso": ["ISO/IEC 27002: A.5 (Uso aceptable)", "ISO/IEC 27001 cl.7.3 Concienciación"],
        "code": "POL-AUP",
        "description": "Política de uso aceptable de recursos tecnológicos y de información"
    },
    "Logging & Monitoring Policy": {
        "iso": ["ISO/IEC 27002: A.8.15, A.8.16, A.8.33 (registro, monitoreo, detección)"],
        "code": "POL-LMP",
        "description": "Política de registro y monitoreo para detectar actividades sospechosas"
    },
    "Secure Development Policy": {
        "iso": ["ISO/IEC 27002: A.8.28 (prev. código malicioso)", "A.8.25-8.27 (SDLC seguro)"],
        "code": "POL-SDP",
        "description": "Política de desarrollo seguro para aplicaciones y sistemas"
    },
    "Vulnerability Management Policy": {
        "iso": ["ISO/IEC 27002: A.8.8 (Gestión de vulnerabilidades), A.8.9 (Parcheo)"],
        "code": "POL-VMP",
        "description": "Política de gestión de vulnerabilidades para identificar y remediar debilidades"
    },
    "Backup & Recovery Policy": {
        "iso": ["ISO/IEC 27002: A.8.13 (Copia de seguridad)", "ISO/IEC 27031 (Continuidad TI)"],
        "code": "POL-BRP",
        "description": "Política de respaldo y recuperación para garantizar la continuidad"
    },
    "Incident Management Policy": {
        "iso": ["ISO/IEC 27001 cl.6.1.2, A.5/A.8 (Incidentes)", "ISO/IEC 27035 (Gestión de incidentes)"],
        "code": "POL-IMP",
        "description": "Política de gestión de incidentes para responder a eventos de seguridad"
    },
    "Business Continuity (IS) Policy": {
        "iso": ["ISO/IEC 27001 cl.6, cl.8 (planificación/operación)", "ISO/IEC 22301 (referencia BCP)"],
        "code": "POL-BCP",
        "description": "Política de continuidad del negocio para mantener operaciones críticas"
    },
    "Supplier Security Policy": {
        "iso": ["ISO/IEC 27002: A.5.19-5.23 (seguridad en relaciones con proveedores)"],
        "code": "POL-SSP",
        "description": "Política de seguridad para proveedores y terceros"
    },
    "Physical & Environmental Security Policy": {
        "iso": ["ISO/IEC 27002: A.7 (Físico y ambiental)"],
        "code": "POL-PHY",
        "description": "Política de seguridad física y ambiental para instalaciones"
    },
    "Cloud Security Policy": {
        "iso": ["ISO/IEC 27017 (controles cloud)", "ISO/IEC 27018 (datos personales en cloud)"],
        "code": "POL-CLD",
        "description": "Política de seguridad para servicios en la nube"
    },
    "Privacy & PII Protection Policy": {
        "iso": ["ISO/IEC 27701 (extensión de privacidad)"],
        "code": "POL-PII",
        "description": "Política de privacidad y protección de datos personales"
    }
}

# Campos comunes que pediremos para personalizar
COMMON_FIELDS = [
    ("org_name", "Nombre de la organización", "text"),
    ("scope", "Alcance (procesos, ubicaciones, sistemas)", "textarea"),
    ("owner", "Propietario/Responsable de la política", "text"),
    ("approver", "Aprobador (Comité/Dirección)", "text"),
    ("effective_date", "Fecha de entrada en vigor (YYYY-MM-DD)", "date"),
    ("review_cycle", "Ciclo de revisión (ej. anual, semestral)", "text"),
]

# Campos específicos por tipo de política
SPECIFIC_FIELDS = {
    "Access Control Policy": [
        ("id_mgmt", "Gestión de identidades (alta/baja/cambio)", "textarea"),
        ("authn_authz", "Autenticación/Autorización (MFA, RBAC/ABAC)", "textarea"),
        ("remote_access", "Acceso remoto (VPN, restricciones)", "textarea"),
        ("least_privilege", "Principio de mínimo privilegio (sí/no + cómo)", "textarea")
    ],
    "Cryptography Policy": [
        ("crypto_scope", "Alcance criptográfico (datos en reposo/en tránsito)", "textarea"),
        ("algorithms", "Algoritmos y parámetros aprobados (ej. AES-256, TLS1.2+)", "textarea"),
        ("key_mgmt", "Gestión de llaves (generación, rotación, custodia)", "textarea")
    ],
    "Secure Development Policy": [
        ("sdlc_model", "Modelo SDLC (Agile/DevOps/Waterfall)", "textarea"),
        ("sec_requirements", "Requerimientos de seguridad en requisitos", "textarea"),
        ("code_review", "Revisiones de código (SAST/DAST/IAST)", "textarea"),
        ("deps_policy", "Política de dependencias (SBOM, firma, origen confiable)", "textarea")
    ],
    "Vulnerability Management Policy": [
        ("scan_freq", "Frecuencia de escaneo (semanal/mensual)", "text"),
        ("patch_sla", "SLA de parches (Crítico=XXd, Alto=XXd)", "text"),
        ("tools", "Herramientas (ej. OpenVAS, OSV-Scanner)", "text")
    ],
    "Backup & Recovery Policy": [
        ("backup_freq", "Frecuencia de respaldos", "text"),
        ("retention", "Retención (días/meses)", "text"),
        ("rto_rpo", "RTO/RPO objetivo", "text"),
        ("offsite", "Almacenamiento offsite/air-gapped (sí/no)", "text")
    ],
    "Incident Management Policy": [
        ("ir_team", "Equipo de respuesta (roles)", "textarea"),
        ("ir_steps", "Flujo (detección, análisis, contención, erradicación, recuperación)", "textarea"),
        ("report_window", "Ventana de reporte (minutos/horas)", "text"),
        ("evidence", "Preservación de evidencia (cadena de custodia)", "textarea")
    ],
    "Logging & Monitoring Policy": [
        ("events_scope", "Eventos a registrar (accesos fallidos, privilegios, etc.)", "textarea"),
        ("siem", "Centralización (SIEM, retención logs)", "textarea"),
        ("alerting", "Alertas y umbrales", "textarea")
    ],
    "Supplier Security Policy": [
        ("supplier_criteria", "Criterios de evaluación proveedores", "textarea"),
        ("contracts", "Cláusulas contractuales de seguridad", "textarea"),
        ("assurance", "Aseguramiento continuo (auditorías, evidencias)", "textarea")
    ],
    "Cloud Security Policy": [
        ("cloud_models", "Modelos usados (IaaS/PaaS/SaaS)", "textarea"),
        ("shared_resp", "Matriz de responsabilidad compartida", "textarea"),
        ("cloud_hardening", "Hardening (CSPM, CIS Benchmarks)", "textarea")
    ],
    "Privacy & PII Protection Policy": [
        ("pii_scope", "Tipos de PII tratados", "textarea"),
        ("roles_priv", "Roles de privacidad (Controller/Processor)", "textarea"),
        ("dpo", "DPO o responsable de privacidad", "text"),
        ("dpias", "Evaluaciones de impacto (DPIA)", "textarea"),
    ],
    "Physical & Environmental Security Policy": [
        ("perimeter", "Control perimetral (acceso físico, CCTV)", "textarea"),
        ("env_controls", "Controles ambientales (energía, incendios)", "textarea"),
        ("visitors", "Gestión de visitantes", "textarea"),
    ],
    "Asset Management Policy": [
        ("inventory", "Inventario (clasificación y propietarios)", "textarea"),
        ("labeling", "Etiquetado/clasificación de información", "textarea"),
        ("disposal", "Baja/Destrucción segura", "textarea"),
    ],
    "Acceptable Use Policy": [
        ("acceptable", "Uso permitido de activos (ejemplos)", "textarea"),
        ("prohibited", "Uso prohibido (ejemplos)", "textarea"),
        ("awareness", "Concienciación y sanciones", "textarea"),
    ],
    "Business Continuity (IS) Policy": [
        ("bci_scope", "Procesos críticos en alcance", "textarea"),
        ("tests", "Pruebas BCP/DRP (frecuencia)", "text"),
        ("comms", "Comunicación de crisis", "textarea"),
    ],
    "Information Security Policy": [
        ("policy_objectives", "Objetivos de seguridad de la información", "textarea"),
        ("risk_method", "Metodología de gestión de riesgos", "textarea"),
        ("roles", "Roles y responsabilidades ISMS", "textarea"),
    ]
}

# Plantilla HTML para políticas
HTML_TEMPLATE = textwrap.dedent("""\
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{title}} - {{code}}</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; margin: 0; padding: 20px; background-color: #f9f9f9; color: #333; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        h2 { color: #2980b9; margin-top: 25px; }
        .header-info { background: #f8f9fa; padding: 15px; border-left: 4px solid #3498db; margin-bottom: 20px; }
        .section { margin-bottom: 20px; }
        .progress-bar { height: 20px; background: #ecf0f1; border-radius: 5px; margin: 20px 0; overflow: hidden; }
        .progress-fill { height: 100%; background: #3498db; width: {{progress}}%; transition: width 0.5s; }
        footer { margin-top: 30px; padding-top: 15px; border-top: 1px solid #ddd; font-size: 0.9em; color: #7f8c8d; text-align: center; }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{title}} ({{code}})</h1>
        
        <div class="header-info">
            <p><strong>Organización:</strong> {{org_name}}</p>
            <p><strong>Alcance:</strong> {{scope}}</p>
            <p><strong>Propietario:</strong> {{owner}}</p>
            <p><strong>Aprobador:</strong> {{approver}}</p>
            <p><strong>Vigencia:</strong> {{effective_date}}</p>
            <p><strong>Ciclo de Revisión:</strong> {{review_cycle}}</p>
        </div>

        <div class="progress-bar">
            <div class="progress-fill"></div>
        </div>

        <div class="section">
            <h2>1. Propósito</h2>
            <p>Establecer lineamientos para {{purpose}} en concordancia con la familia de normas ISO/IEC 27000, priorizando ISO/IEC 27001 e ISO/IEC 27002.</p>
        </div>

        <div class="section">
            <h2>2. Referencias ISO/IEC 27000</h2>
            <ul>
                {% for r in iso_refs %}
                <li>{{r}}</li>
                {% endfor %}
            </ul>
        </div>

        <div class="section">
            <h2>3. Principios</h2>
            <ul>
                <li>Alineación al ISMS (ISO/IEC 27001).</li>
                <li>Enfoque basado en riesgo.</li>
                <li>Mejora continua (PDCA).</li>
                <li>Responsabilidades claras y medibles.</li>
            </ul>
        </div>

        <div class="section">
            <h2>4. Lineamientos específicos</h2>
            <ul>
                {% for k,v in specifics.items() %}
                <li><strong>{{labels.get(k,k)}}:</strong> {{v if v else "N/A"}}</li>
                {% endfor %}
            </ul>
        </div>

        <div class="section">
            <h2>5. Roles y responsabilidades</h2>
            <ul>
                <li><strong>Propietario:</strong> {{owner}} – responsable de mantener y difundir esta política.</li>
                <li><strong>Aprobador:</strong> {{approver}} – responsable de la aprobación y patrocinio.</li>
                <li><strong>Todos los colaboradores:</strong> Cumplir esta política y reportar incumplimientos.</li>
            </ul>
        </div>

        <div class="section">
            <h2>6. Cumplimiento y sanciones</h2>
            <p>El incumplimiento puede implicar medidas disciplinarias y acciones correctivas. Esta política es de obligatorio cumplimiento en el alcance definido.</p>
        </div>

        <div class="section">
            <h2>7. Revisión</h2>
            <p>Esta política será revisada de acuerdo con el ciclo indicado o cuando cambie el riesgo/negocio.</p>
        </div>

        <footer>
            <p>Generado por PolicyCheck Pro · {{now}}</p>
        </footer>
    </div>
</body>
</html>
""")

# Plantilla TXT para políticas
TXT_TEMPLATE = textwrap.dedent("""\
{{title}} ({{code}})
Organización: {{org_name}}
Alcance: {{scope}}
Propietario: {{owner}}
Aprobador: {{approver}}
Vigencia: {{effective_date}}
Ciclo de Revisión: {{review_cycle}}

1. Propósito
Establecer lineamientos para {{purpose}} en concordancia con la familia de normas ISO/IEC 27000, priorizando ISO/IEC 27001 e ISO/IEC 27002.

2. Referencias ISO/IEC 27000
{% for r in iso_refs %}
- {{r}}
{% endfor %}

3. Principios
- Alineación al ISMS (ISO/IEC 27001).
- Enfoque basado en riesgo.
- Mejora continua (PDCA).
- Responsabilidades claras y medibles.

4. Lineamientos específicos
{% for k,v in specifics.items() %}
- {{labels.get(k,k)}}: {{v if v else "N/A"}}
{% endfor %}

5. Roles y responsabilidades
- Propietario: {{owner}} – responsable de mantener y difundir esta política.
- Aprobador: {{approver}} – responsable de la aprobación y patrocinio.
- Todos los colaboradores: Cumplir esta política y reportar incumplimientos.

6. Cumplimiento y sanciones
El incumplimiento puede implicar medidas disciplinarias y acciones correctivas. Esta política es de obligatorio cumplimiento en el alcance definido.

7. Revisión
Esta política será revisada de acuerdo con el ciclo indicado o cuando cambie el riesgo/negocio.

Generado por PolicyCheck Pro · {{now}}
""")

# ----------------------------
# Funciones auxiliares
# ----------------------------

def render_template(template_str, context):
    from jinja2 import Template
    t = Template(template_str)
    return t.render(**context)

def normalize_common(form):
    data = {}
    for field, _, _ in COMMON_FIELDS:
        data[field] = form.get(field, "").strip()
    return data

def gather_specifics(policy_title, form):
    labels = {k: lbl for k, lbl, _ in SPECIFIC_FIELDS.get(policy_title, [])}
    values = {k: form.get(k, "").strip() for k in labels.keys()}
    return labels, values

def simulate_progress():
    """Simula una barra de progreso para la generación de políticas"""
    for i in range(1, 101):
        yield i
        time.sleep(0.02)

# ----------------------------
# Vistas
# ----------------------------

INDEX_HTML = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>PolicyCheck Pro · ISO 27000</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, 'Helvetica Neue', Arial, 'Noto Sans', 'Apple Color Emoji','Segoe UI Emoji'; margin: 0; background: #0f172a; color: #e2e8f0;}
    header { padding: 20px; background: #111827; position: sticky; top:0; border-bottom: 1px solid #1f2937;}
    h1 { margin: 0; font-size: 24px; color: #60a5fa; }
    main { max-width: 980px; margin: 20px auto; padding: 0 16px 40px; }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 20px; margin-bottom: 16px; }
    label { display:block; margin: 12px 0 6px; font-size: 14px; color:#cbd5e1;}
    input[type=text], textarea, select { width: 100%; padding: 12px; background: #0b1220; color:#e5e7eb; border:1px solid #334155; border-radius: 10px; }
    textarea { min-height: 80px; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    .btn { background: #3b82f6; color:white; border:none; padding: 14px 20px; border-radius: 10px; cursor: pointer; font-weight: bold; }
    .btn.sec { background:#475569; }
    .btn:hover { opacity: 0.9; }
    .badge { display:inline-block; background:#0b1220; border:1px solid #334155; padding:6px 12px; border-radius:8px; margin:4px; font-size:12px;}
    footer { text-align:center; color:#94a3b8; margin-top: 30px; }
    .progress-container { margin: 20px 0; background: #1e293b; border-radius: 10px; overflow: hidden; }
    .progress-bar { height: 20px; background: #3b82f6; width: 0%; transition: width 0.5s; }
  </style>
</head>
<body>
<header>
  <h1>PolicyCheck Pro · Creador de Políticas (ISO/IEC 27000)</h1>
</header>
<main>
  <form class="card" method="post" action="{{ url_for('generate') }}">
    <div class="grid">
      <div>
        <label for="title">Tipo de política</label>
        <select name="title" id="title" required>
          {% for k, v in iso_refs.items() %}
            <option value="{{k}}" data-desc="{{v.description}}">{{k}} ({{v.code}})</option>
          {% endfor %}
        </select>
      </div>
      <div>
        <label for="purpose">Propósito breve</label>
        <input type="text" id="purpose" name="purpose" placeholder="p.ej., administrar accesos, proteger datos en tránsito..." required>
      </div>
    </div>

    <div class="grid">
      {% for field, label, ftype in common %}
        <div>
          <label for="{{field}}">{{label}}</label>
          {% if ftype == "textarea" %}
            <textarea id="{{field}}" name="{{field}}" {% if field=='effective_date' %} placeholder="YYYY-MM-DD"{% endif %} required></textarea>
          {% else %}
            <input type="{{ftype}}" id="{{field}}" name="{{field}}" {% if field=='effective_date' %} placeholder="YYYY-MM-DD"{% endif %} required>
          {% endif %}
        </div>
      {% endfor %}
    </div>

    <div class="card">
      <strong>Campos específicos</strong>
      <p id="policy-description">Seleccione un tipo de política para ver su descripción y campos específicos.</p>
      <div id="specifics">
        <p class="badge">ISO/IEC 27001</p>
        <p class="badge">ISO/IEC 27002</p>
        <p class="badge">ISO/IEC 27017</p>
        <p class="badge">ISO/IEC 27018</p>
        <p class="badge">ISO/IEC 27701</p>
      </div>
    </div>

    <div class="progress-container">
      <div class="progress-bar" id="form-progress"></div>
    </div>

    <button class="btn" type="submit">Generar Política</button>
    <a class="btn sec" href="{{ url_for('about') }}">Acerca de</a>
  </form>

  <footer>PolicyCheck Pro · ISO/IEC 27000 · Puerto 8081</footer>
</main>

<script>
  const specificFields = {{ spec_fields|tojson }};
  const fieldTypes = {{ field_types|tojson }};
  const isoRefs = {{ iso_refs_data|tojson }};

  function updateProgress() {
    const inputs = document.querySelectorAll('input[required], textarea[required], select[required]');
    let filled = 0;
    
    inputs.forEach(input => {
      if (input.value.trim() !== '') filled++;
    });
    
    const progress = (filled / inputs.length) * 100;
    document.getElementById('form-progress').style.width = progress + '%';
  }

  function renderSpecifics(key) {
    const container = document.getElementById('specifics');
    const description = document.getElementById('policy-description');
    
    // Actualizar descripción
    if (isoRefs[key]) {
      description.textContent = isoRefs[key].description;
    }
    
    // Renderizar campos específicos
    container.innerHTML = '';
    const list = specificFields[key] || [];
    if (list.length === 0) {
      container.innerHTML = '<p>No hay campos específicos para esta política.</p>';
      return;
    }
    
    list.forEach(([field, label]) => {
      const wrap = document.createElement('div');
      const fieldType = fieldTypes[field] || 'text';
      
      wrap.innerHTML = `
        <label for="${field}">${label}</label>
        <textarea id="${field}" name="${field}" placeholder="${label}" oninput="updateProgress()"></textarea>
      `;
      container.appendChild(wrap);
    });
    
    updateProgress();
  }

  document.addEventListener('DOMContentLoaded', function() {
    const select = document.getElementById('title');
    const inputs = document.querySelectorAll('input, textarea, select');
    
    // Inicializar específicos
    renderSpecifics(select.value);
    
    // Añadir event listeners para progreso
    select.addEventListener('change', (e) => renderSpecifics(e.target.value));
    inputs.forEach(input => {
      input.addEventListener('input', updateProgress);
    });
    
    updateProgress();
  });
</script>
</body>
</html>
"""

RESULT_HTML = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>PolicyCheck Pro · Resultado</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, Arial; margin: 0; background: #0f172a; color: #e2e8f0;}
    header { padding: 20px; background: #111827; border-bottom:1px solid #1f2937;}
    main { max-width: 980px; margin: 20px auto; padding: 0 16px 40px; }
    .card { background:#1e293b; border:1px solid #334155; border-radius: 14px; padding:20px; }
    .btn { background:#3b82f6; color:white; border:none; padding: 12px 16px; border-radius:10px; text-decoration:none; display:inline-block; margin: 5px; }
    .btn.sec { background:#475569; }
    .btn:hover { opacity: 0.9; }
    .preview { background:#0b1220; padding:16px; border-radius:12px; border:1px solid #334155; max-height: 300px; overflow-y: auto; }
  </style>
</head>
<body>
<header>
  <strong>PolicyCheck Pro · Documento generado</strong>
</header>
<main>
  <div class="card">
    <p>Documento generado exitosamente. Formatos disponibles:</p>
    <p>
      <a class="btn" href="{{ url_for('download', token=token, format='html') }}">Descargar HTML</a>
      <a class="btn" href="{{ url_for('download', token=token, format='txt') }}">Descargar TXT</a>
      <a class="btn sec" href="{{ url_for('index') }}">Volver</a>
    </p>
    
    <h3>Vista previa:</h3>
    <div class="preview">
      {{ content_preview|safe }}
    </div>
  </div>
</main>
</body>
</html>
"""

ABOUT_HTML = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>PolicyCheck Pro · Acerca de</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, Arial; margin: 0; background: #0f172a; color: #e2e8f0;}
    header { padding: 20px; background: #111827; border-bottom:1px solid #1f2937;}
    main { max-width: 900px; margin: 20px auto; padding: 0 16px 40px; }
    .card { background:#1e293b; border:1px solid #334155; border-radius: 14px; padding:20px; }
    a.btn { background:#475569; color:white; border:none; padding: 12px 16px; border-radius:10px; text-decoration:none;}
  </style>
</head>
<body>
<header>
  <strong>Acerca de PolicyCheck Pro</strong>
</header>
<main>
  <div class="card">
    <p><strong>PolicyCheck Pro</strong> es una herramienta avanzada para generar políticas de seguridad de la información alineadas con la familia ISO/IEC 27000.</p>
    <p>Características principales:</p>
    <ul>
      <li>Generación de políticas basadas en ISO/IEC 27001, 27002 y estándares relacionados</li>
      <li>Interfaz intuitiva con barra de progreso</li>
      <li>Exportación a múltiples formatos (HTML, TXT)</li>
      <li>Plantillas personalizables para diferentes tipos de políticas</li>
    </ul>
    <p>Recomendación: adaptar los textos generados a tu SGSI específico, anexar matrices de riesgos y evidencias.</p>
    <a class="btn" href="{{ url_for('index') }}">Volver al generador</a>
  </div>
</main>
</body>
</html>
"""

# Almacenamiento efímero en memoria (para descargar por token simple)
STORE = {}

@app.route("/", methods=["GET"])
def index():
    # Preparar tipos de campo para JavaScript
    field_types = {}
    for fields in SPECIFIC_FIELDS.values():
        for field, _, ftype in fields:
            field_types[field] = ftype
            
    return render_template_string(
        INDEX_HTML,
        iso_refs=ISO_REFERENCES,
        common=COMMON_FIELDS,
        spec_fields=SPECIFIC_FIELDS,
        field_types=field_types,
        iso_refs_data=ISO_REFERENCES
    )

@app.route("/about", methods=["GET"])
def about():
    return render_template_string(ABOUT_HTML)

@app.route("/generate", methods=["POST"])
def generate():
    title = request.form.get("title")
    purpose = request.form.get("purpose", "").strip()
    if title not in ISO_REFERENCES:
        return redirect(url_for("index"))

    common = normalize_common(request.form)
    spec_labels, spec_values = gather_specifics(title, request.form)

    ctx = {
        "title": title,
        "code": ISO_REFERENCES[title]["code"],
        "org_name": common.get("org_name"),
        "scope": common.get("scope"),
        "owner": common.get("owner"),
        "approver": common.get("approver"),
        "effective_date": common.get("effective_date"),
        "review_cycle": common.get("review_cycle"),
        "purpose": purpose,
        "iso_refs": ISO_REFERENCES[title]["iso"],
        "specifics": spec_values,
        "labels": spec_labels,
        "now": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "progress": 100  # Progreso completo para la plantilla
    }

    # Generar ambos formatos
    html_content = render_template(HTML_TEMPLATE, ctx)
    txt_content = render_template(TXT_TEMPLATE, ctx)
    
    token = f"{ISO_REFERENCES[title]['code']}-{datetime.utcnow().timestamp()}"
    STORE[token] = {
        "filename": f"{ISO_REFERENCES[title]['code']}",
        "html_content": html_content,
        "txt_content": txt_content,
        "title": title
    }

    # Vista previa (primeros 500 caracteres)
    content_preview = txt_content[:500] + "..." if len(txt_content) > 500 else txt_content
    
    return render_template_string(RESULT_HTML, content_preview=content_preview, token=token)

@app.route("/download/<token>/<format>", methods=["GET"])
def download(token, format):
    item = STORE.get(token)
    if not item:
        return redirect(url_for("index"))
    
    if format == "html":
        content = item["html_content"]
        filename = f"{item['filename']}.html"
        mimetype = "text/html"
    else:  # txt por defecto
        content = item["txt_content"]
        filename = f"{item['filename']}.txt"
        mimetype = "text/plain"
    
    resp = make_response(content)
    resp.headers["Content-Type"] = f"{mimetype}; charset=utf-8"
    resp.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return resp

@app.route("/progress")
def progress():
    """Endpoint para simular progreso (puede ser usado para AJAX)"""
    def generate():
        for progress in simulate_progress():
            yield f"data: {progress}\n\n"
    
    return Response(generate(), mimetype="text/event-stream")

if __name__ == "__main__":
    # Ejecuta en 0.0.0.0:8081
    app.run(host="0.0.0.0", port=8081, debug=False)
