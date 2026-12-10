# shortqr

> Acortador de enlaces y generador de códigos QR multiplataforma (**Windows** y **Linux**) construido con **FastAPI**, **SQLite** y **HTML/CSS**.

![Estado](https://img.shields.io/badge/estado-en_desarrollo-yellow)
![Licencia](https://img.shields.io/badge/licencia-MIT-blue)

## Características principales

- **Acortamiento instantáneo:** Genera códigos cortos aleatorios o permite elegir un alias personalizado (`/mi-enlace`).
- **Códigos QR automáticos:** Crea el código QR en tiempo real y permite descargarlo en formato `.png`.
- **Analíticas básicas:** Registra el número de visitas de cada enlace en **SQLite**.
- **Documentación API automática:** Incluye interfaz interactiva Swagger en `/docs`.
- **Multiplataforma:** Scripts listos para arrancar con un solo comando en **Windows** y **Linux**.

---

## Instalación y ejecución

### En Windows (`cmd` o doble clic)
```cmd
git clone [https://github.com/Fernandez-Nico/shortqr.git](https://github.com/Fernandez-Nico/shortqr.git)
cd shortqr
scripts\start.bat
```

### En Linux (`bash`)
```bash
git clone [https://github.com/Fernandez-Nico/shortqr.git](https://github.com/Fernandez-Nico/shortqr.git)
cd shortqr
chmod +x scripts/start.sh
./scripts/start.sh
```

Una vez iniciado, abre tu navegador en **http://127.0.0.1:8000** (o **http://127.0.0.1:8000/docs** para probar la API REST).