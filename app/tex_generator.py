import os
from datetime import datetime
from typing import Optional


def generar_hoja_ruta(producto: str, cantidad: int) -> str:
    """
    Genera una hoja de ruta de fabricación en formato JSON
    
    Args:
        producto: Nombre del producto
        cantidad: Cantidad a producir
        
    Returns:
        str: JSON con los pasos de fabricación
    """
    # Plantilla básica de hoja de ruta
    hoja_ruta = {
        "producto": producto,
        "cantidad": cantidad,
        "pasos": [
            {"orden": 1, "nombre": "Recepción de Materia Prima", "tiempo_estimado": "30min"},
            {"orden": 2, "nombre": "Preparación y Corte", "tiempo_estimado": "1h"},
            {"orden": 3, "nombre": "Proceso de Fabricación", "tiempo_estimado": f"{max(2, cantidad // 100)}h"},
            {"orden": 4, "nombre": "Control de Calidad", "tiempo_estimado": "45min"},
            {"orden": 5, "nombre": "Empaquetado", "tiempo_estimado": "30min"},
            {"orden": 6, "nombre": "Almacenamiento", "tiempo_estimado": "15min"}
        ],
        "responsables": ["Supervisor de Producción", "Operario de Línea", "Control de Calidad"],
        "materiales_requeridos": [
            f"Materia prima para {producto}",
            "Material de empaquetado",
            "Etiquetas"
        ]
    }
    
    import json
    return json.dumps(hoja_ruta, ensure_ascii=False)


def generar_archivo_tex(idOrden: str, producto: str, cantidad: int, 
                        estado: str, hoja_ruta: Optional[str] = None,
                        fecha_creacion: Optional[datetime] = None) -> str:
    """
    Genera un archivo .tex con la información de la orden de producción
    
    Args:
        idOrden: ID de la orden
        producto: Nombre del producto
        cantidad: Cantidad a producir
        estado: Estado actual de la orden
        hoja_ruta: JSON con la hoja de ruta
        fecha_creacion: Fecha de creación de la orden
        
    Returns:
        str: Ruta del archivo .tex generado
    """
    # Parsear hoja de ruta si existe
    import json
    ruta_info = ""
    if hoja_ruta:
        try:
            ruta_data = json.loads(hoja_ruta)
            ruta_info = "\\subsection{Pasos de Fabricación}\n\\begin{enumerate}\n"
            for paso in ruta_data.get("pasos", []):
                ruta_info += f"    \\item \\textbf{{{paso['nombre']}}}: {paso['tiempo_estimado']}\n"
            ruta_info += "\\end{enumerate}\n\n"
            
            if ruta_data.get("materiales_requeridos"):
                ruta_info += "\\subsection{Materiales Requeridos}\n\\begin{itemize}\n"
                for material in ruta_data["materiales_requeridos"]:
                    ruta_info += f"    \\item {material}\n"
                ruta_info += "\\end{itemize}\n"
        except:
            pass
    
    # Contenido del archivo LaTeX
    latex_content = f"""\\documentclass[12pt,a4paper]{{article}}
\\usepackage[utf8]{{inputenc}}
\\usepackage[spanish]{{babel}}
\\usepackage{{geometry}}
\\usepackage{{graphicx}}
\\usepackage{{xcolor}}
\\usepackage{{tcolorbox}}
\\usepackage{{fancyhdr}}

\\geometry{{margin=2.5cm}}

\\pagestyle{{fancy}}
\\fancyhf{{}}
\\fancyhead[L]{{Orden de Producción - {idOrden}}}
\\fancyhead[R]{{Sistema de Gestión}}
\\fancyfoot[C]{{\\thepage}}

\\begin{{document}}

% Portada
\\begin{{titlepage}}
    \\centering
    \\vspace*{{2cm}}
    
    {{\\Huge\\textbf{{ORDEN DE PRODUCCIÓN}}\\\\[0.5cm]}}
    {{\\LARGE\\textbf{{{idOrden}}}\\\\[2cm]}}
    
    \\begin{{tcolorbox}}[colback=blue!5!white,colframe=blue!75!black,width=0.8\\textwidth]
        \\centering
        \\textbf{{Información de la Orden}}\\\\[0.5cm]
        \\begin{{tabular}}{{ll}}
            \\textbf{{Producto:}} & {producto} \\\\
            \\textbf{{Cantidad:}} & {cantidad} unidades \\\\
            \\textbf{{Estado:}} & {estado.upper()} \\\\
            \\textbf{{Fecha:}} & {fecha_creacion.strftime('%d/%m/%Y %H:%M') if fecha_creacion else datetime.now().strftime('%d/%m/%Y %H:%M')} \\\\
        \\end{{tabular}}
    \\end{{tcolorbox}}
    
    \\vfill
    
    {{\\large Sistema de Gestión de Producción\\\\}}
    {{\\normalsize FastAPI + RabbitMQ + MySQL}}
    
    \\vspace{{1cm}}
    
    {{\\large \\today}}
\\end{{titlepage}}

\\newpage

\\section{{Detalles de la Orden}}

\\subsection{{Información General}}

Esta orden de producción fue generada automáticamente por el sistema de gestión.

\\begin{{itemize}}
    \\item \\textbf{{ID de Orden:}} {idOrden}
    \\item \\textbf{{Producto a Fabricar:}} {producto}
    \\item \\textbf{{Cantidad Solicitada:}} {cantidad} unidades
    \\item \\textbf{{Estado Actual:}} {estado}
    \\item \\textbf{{Fecha de Creación:}} {fecha_creacion.strftime('%d de %B de %Y, %H:%M:%S') if fecha_creacion else datetime.now().strftime('%d de %B de %Y, %H:%M:%S')}
\\end{{itemize}}

\\section{{Hoja de Ruta de Fabricación}}

{ruta_info if ruta_info else 'Hoja de ruta pendiente de generación.'}

\\section{{Observaciones}}

\\begin{{tcolorbox}}[colback=yellow!5!white,colframe=orange!75!black,title=Notas Importantes]
\\begin{{itemize}}
    \\item Verificar disponibilidad de materia prima antes de iniciar
    \\item Cumplir con los estándares de calidad establecidos
    \\item Reportar cualquier anomalía al supervisor
    \\item Documentar el proceso de fabricación
\\end{{itemize}}
\\end{{tcolorbox}}

\\vspace{{2cm}}

\\section{{Firmas de Autorización}}

\\vspace{{1.5cm}}

\\noindent
\\begin{{minipage}}{{0.45\\textwidth}}
    \\centering
    \\rule{{5cm}}{{0.4pt}}\\\\
    Supervisor de Producción
\\end{{minipage}}
\\hfill
\\begin{{minipage}}{{0.45\\textwidth}}
    \\centering
    \\rule{{5cm}}{{0.4pt}}\\\\
    Control de Calidad
\\end{{minipage}}

\\end{{document}}
"""
    
    # Crear directorio si no existe
    tex_dir = "/app/ordenes_tex"
    os.makedirs(tex_dir, exist_ok=True)
    
    # Escribir archivo
    filename = f"{idOrden.replace('/', '_').replace(' ', '_')}.tex"
    filepath = os.path.join(tex_dir, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(latex_content)
    
    return filepath
