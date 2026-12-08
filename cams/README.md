# C.A.M.S — Comité de Aero Manufactureras Scrompi

Sitio web del comité. Es una página estática: no necesita servidor ni instalación.

## Cómo verla

- **En tu computadora:** abre `index.html` con doble clic (Chrome, Edge, Firefox o Safari).
- **En internet (GitHub Pages):** en el repositorio ve a *Settings → Pages*, elige la rama y la carpeta raíz; la página quedará en `https://<usuario>.github.io/<repositorio>/cams/`.

## Estructura

```
cams/
├── index.html          Página principal
├── css/styles.css      Estilos (negro, plata y cobre oscuro)
├── js/data.js          Registro de manufactureras  ← aquí se dan de alta nuevas
├── js/models.js        Modelos 3D (avión, planeador, dron, carro, misil)
├── js/main.js          Interacciones: hangar, registro, generador de solicitud
├── js/three.min.js     Librería three.js r149 (3D)
└── assets/img/         Logos y fotos
```

## Dar de alta una nueva manufacturera

1. Copia el logo (PNG con fondo transparente) y las fotos de los integrantes en `assets/img/`.
2. Abre `js/data.js`, copia el bloque de WarHawk Industries dentro de `manufactureras` y cambia los datos
   (`id` como `XX-002`, nombre, slogan, logo, fundadores con su foto…).
3. Baja en 1 el número de `plazasLibres` si quieres que se vea una plaza menos disponible.

El sitio arma solo el expediente, las credenciales de los fundadores y el contador del inicio.

## Solicitudes de ingreso

Se reciben en **mateooliverasiu1@gmail.com**. Los requisitos están en la sección *Ingreso* del sitio.
