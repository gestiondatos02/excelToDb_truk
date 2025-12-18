
import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_app():
    """Construye la aplicación usando PyInstaller"""
    
    print("🚀 Iniciando proceso de empaquetado de Ruteo App...")
    
    # Verificar que PyInstaller esté instalado
    try:
        import PyInstaller
        print(f"✅ PyInstaller encontrado: versión {PyInstaller.__version__}")
    except ImportError:
        print("❌ PyInstaller no está instalado. Instalando...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller instalado correctamente")
    
    # Limpiar build anteriores
    for folder in ["build", "dist"]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f"🧹 Limpiado directorio {folder}")
    
    # Comando PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",                    # Crear un solo ejecutable
        "--windowed",                   # Sin ventana de consola
        "--name=app_excelToDb_2.6",          # Nombre del ejecutable
        "--icon=app/assets/icon.ico", # Icono de la aplicación
        "--add-data=app/ui;app/ui",  # Incluir la UI
        "--hidden-import=asyncio",
        "--hidden-import=pandas",
        "--hidden-import=sqlalchemy",
        "--hidden-import=psycopg2",
        "--collect-all=flet",
        "--collect-all=openpyxl",
        "app/ui/main.py"
    ]
     # "--add-data=app/.env;app",  # Incluir archivo .env con credenciales
    # "--hidden-import=dotenv",

    
    print("🔨 Ejecutando PyInstaller...")
    print(f"Comando: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Empaquetado completado exitosamente!")
        
        # Verificar que el ejecutable se creó
        # Buscar cualquier archivo .exe en el directorio dist
        dist_dir = "dist"
        exe_files = [f for f in os.listdir(dist_dir) if f.lower().endswith(".exe")]
        exe_path = os.path.join(dist_dir, exe_files[0]) if exe_files else None
        if os.path.exists(exe_path):
            file_size = os.path.getsize(exe_path) / (1024 * 1024)
            print(f"📦 Ejecutable creado: {exe_path}")
            print(f"📏 Tamaño: {file_size:.1f} MB")
            print("🎉 ¡Aplicación lista para distribuir!")
        else:
            print("❌ Error: No se pudo crear el ejecutable")
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Error durante el empaquetado: {e}")
        print(f"Salida de error: {e.stderr}")
        return False

    return True

if __name__ == "__main__":
    success = build_app()
    if success:
        print("\n🎯 Proceso completado. La aplicación está lista para distribuir.")
    else:
        print("\n❌ El proceso falló. Revisa los errores arriba.")
        sys.exit(1)
   
# opcion 1     
# comando para ejecutar el .spec en casos de no avanzar
# python -m PyInstaller --clean RuteoApp2.6.spec  

#opcion 2
# para empaquetar
# & "c:/Program Files/ArcGIS/Pro/bin/Python/envs/arcgispro-py3/python.exe" -m PyInstaller RuteoApp2.6.spec