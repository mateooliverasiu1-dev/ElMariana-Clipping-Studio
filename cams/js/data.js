/* ==========================================================
   C.A.M.S — Registro oficial de manufactureras
   Para dar de alta una nueva manufacturera, copia el bloque
   de WarHawk, cambia los datos y agrega sus imágenes en
   assets/img/. El sitio se actualiza solo.
   ========================================================== */
window.CAMS_DATA = {
  email: "mateooliverasiu1@gmail.com",

  manufactureras: [
    {
      id: "WH-001",
      nombre: "WarHawk Industries",
      slogan: "El cielo no se recibe. Se conquista.",
      logo: "assets/img/warhawk-logo.png",
      emblema: "assets/img/warhawk-emblem.png",
      pais: "México",
      alta: "Miembro fundador",
      especialidad: ["Aviones RC", "Planeadores", "Drones", "Misiles RC"],
      descripcion:
        "Primera manufacturera del comité. Diseña y construye aeronaves de ala fija, planeadores y vehículos de prueba con una sola regla: cada proyecto tiene que volar mejor que el anterior.",
      fundadores: [
        {
          nombre: "Mateo Olivera Siu",
          rol: "Cofundador",
          nacionalidad: "Mexicano",
          foto: "assets/img/mateo-olivera.jpg",
          posicion: "50% 40%"
        },
        {
          nombre: "Luis Flores Rodriguez",
          rol: "Cofundador",
          nacionalidad: "Mexicano",
          foto: "assets/img/luis-flores.jpg",
          posicion: "50% 30%"
        }
      ]
    }
  ],

  // Plazas abiertas que se muestran como "disponibles" en el registro
  plazasLibres: 2
};
