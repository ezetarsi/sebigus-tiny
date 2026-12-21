# Compila el plugin de Android propio (tools/tiny_android/src) -> addons/tiny_android/bin/tiny_android.jar
#
#   python tools/tiny_android/build.py
#
# No usa Gradle: javac contra android.jar, las clases de Godot (de la plantilla instalada en android/build) y las
# bibliotecas de Google que Gradle ya bajó a ~/.gradle al compilar el juego (play-services-games-v2 y las que usa).
# El .jar entra al APK porque addons/tiny_android/export_plugin.gd lo nombra en `_get_android_libraries`.
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = os.path.join(RAIZ, "tools", "tiny_android", "src")
SALIDA = os.path.join(RAIZ, "addons", "tiny_android", "bin", "tiny_android.jar")
SDK = os.environ.get("ANDROID_HOME", "C:/Android/Sdk")
GODOT_AAR = os.path.join(RAIZ, "android", "build", "libs", "debug", "godot-lib.template_debug.aar")
GMS = os.path.join(os.path.expanduser("~"), ".gradle", "caches", "modules-2", "files-2.1", "com.google.android.gms")
# biblioteca -> versión (las que resolvió Gradle para el juego: ver android/build, `gradlew dependencies`)
BIBLIOTECAS = {"play-services-games-v2": "21.0.0", "play-services-tasks": "18.2.1", "play-services-basement": "18.10.0",
               "play-services-base": "18.5.0",
               "play-services-ads-api": "25.6.0"}  # (las clases de los anuncios que usa TinyAnuncios)


def clases(aar, carpeta, nombre):
    """Saca classes.jar de un .aar y devuelve dónde quedó."""
    destino = os.path.join(carpeta, nombre + ".jar")
    with zipfile.ZipFile(aar) as z, open(destino, "wb") as f:
        f.write(z.read("classes.jar"))
    return destino


def main():
    java = os.environ.get("JAVA_HOME", "").rstrip("\\/")
    javac = os.path.join(java, "bin", "javac") if java else "javac"
    jar = os.path.join(java, "bin", "jar") if java else "jar"
    plataformas = sorted(glob.glob(os.path.join(SDK, "platforms", "android-*", "android.jar")))
    assert plataformas, "no encuentro android.jar en " + SDK
    assert os.path.exists(GODOT_AAR), "falta la plantilla de Android de Godot (android/build): exportar una vez con Gradle"
    tmp = tempfile.mkdtemp(prefix="tiny_android_")
    try:
        cp = [plataformas[-1], clases(GODOT_AAR, tmp, "godot")]
        for nombre, version in BIBLIOTECAS.items():
            encontrados = glob.glob(os.path.join(GMS, nombre, version, "*", "%s-%s.aar" % (nombre, version)))
            assert encontrados, "falta %s %s en ~/.gradle (compilar el juego una vez con Gradle)" % (nombre, version)
            cp.append(clases(encontrados[0], tmp, nombre))
        fuentes = glob.glob(os.path.join(SRC, "**", "*.java"), recursive=True)
        out = os.path.join(tmp, "out")
        os.makedirs(out)
        # --release 17: lo que compila la plantilla de Godot. Las concatenaciones de texto, a la antigua (sin indy).
        subprocess.run([javac, "--release", "17", "-XDstringConcat=inline", "-proc:none", "-Xlint:-options",
                        "-encoding", "UTF-8", "-cp", os.pathsep.join(cp), "-d", out] + fuentes, check=True)
        os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
        if os.path.exists(SALIDA):
            os.remove(SALIDA)
        subprocess.run([jar, "--create", "--file", SALIDA, "-C", out, "."], check=True)
        with zipfile.ZipFile(SALIDA) as z:
            print("ok", SALIDA, os.path.getsize(SALIDA), "bytes:", [n for n in z.namelist() if n.endswith(".class")])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
