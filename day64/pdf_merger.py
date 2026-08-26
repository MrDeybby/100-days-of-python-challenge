import os
from PyPDF2 import PdfMerger


def main():
    print("Bienvenido al fusionador de PDF de day64")

    base_dir = os.path.dirname(__file__)
    input_dir = os.path.join(base_dir, "pdf a unir")
    output_dir = os.path.join(base_dir, "merged")

    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    print(f"Coloque los PDFs que desea unir dentro de: {input_dir}")
    files_input = input("Introduce los nombres de los PDFs separados por ',' (ej: a.pdf, b.pdf): ").strip()

    if not files_input:
        print("No se ingresaron archivos. Saliendo.")
        return

    filenames = [f.strip() for f in files_input.split(',') if f.strip()]

    pdf_paths = []
    missing = []

    for name in filenames:
        # Si el usuario proporciona una ruta absoluta, la usamos tal cual
        if os.path.isabs(name):
            path = name
        else:
            path = os.path.join(input_dir, name)

        if not os.path.splitext(path)[1]:
            path += '.pdf'

        if os.path.exists(path):
            pdf_paths.append(path)
        else:
            missing.append(path)

    if missing:
        print("Los siguientes archivos no se encontraron:")
        for m in missing:
            print(" -", m)
        print("Corrija los nombres o coloque los PDFs en la carpeta indicada y vuelva a ejecutar el programa.")
        return

    output_name = input("Introduce el nombre final del PDF (sin extensión): ").strip()
    if not output_name:
        print("Nombre inválido. Saliendo.")
        return

    if not output_name.lower().endswith('.pdf'):
        output_name += '.pdf'

    output_path = os.path.join(output_dir, output_name)

    merger = PdfMerger()
    try:
        for path in pdf_paths:
            merger.append(path)

        # Escribe el PDF resultante
        merger.write(output_path)
        print(f"PDF creado en: {output_path}")
    except Exception as e:
        print("Error al fusionar PDFs:", e)
    finally:
        merger.close()


if __name__ == '__main__':
    main()
