"""Implementación del generador de documentos .tex"""
import os
import json
from datetime import datetime
from typing import Optional

from application.ports.services import DocumentGeneratorService


class LaTeXDocumentGenerator(DocumentGeneratorService):
    """Generador de documentos LaTeX"""
    
    def generar_hoja_ruta(self, producto: str, cantidad: int) -> str:
        """Generar hoja de ruta en formato JSON"""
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
        
        return json.dumps(hoja_ruta, ensure_ascii=False)
    
    def generar_archivo_tex(
        self,
        idOrden: str,
        producto: str,
        cantidad: int,
        estado: str,
        hoja_ruta: Optional[str] = None,
        fecha_creacion: Optional[datetime] = None
    ) -> str:
        """Generar archivo .tex"""
        # Parsear hoja de ruta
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
        
        # Contenido LaTeX
        latex_content = f"""\\documentclass[12pt,a4paper]{{article}}
\\usepackage[utf8]{{inputenc}}
\\usepackage[spanish]{{babel}}
\\usepackage{{geometry}}
\\usepackage{{tcolorbox}}
\\usepackage{{fancyhdr}}

\\geometry{{margin=2.5cm}}
\\pagestyle{{fancy}}
\\fancyhf{{}}
\\fancyhead[L]{{Orden de Producción - {idOrden}}}
\\fancyhead[R]{{Sistema de Gestión}}
\\fancyfoot[C]{{\\thepage}}

\\begin{{document}}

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
    {{\\large Sistema de Gestión de Producción}}
    \\vspace{{1cm}}
    {{\\large \\today}}
\\end{{titlepage}}

\\newpage

\\section{{Detalles de la Orden}}

{ruta_info if ruta_info else 'Hoja de ruta pendiente.'}

\\end{{document}}
"""
        
        # Crear directorio y archivo
        tex_dir = "/app/ordenes_tex"
        os.makedirs(tex_dir, exist_ok=True)
        
        filename = f"{idOrden.replace('/', '_').replace(' ', '_')}.tex"
        filepath = os.path.join(tex_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(latex_content)
        
        return filepath
