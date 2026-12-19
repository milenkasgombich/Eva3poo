# Sistema de Soporte Técnico

Aplicación de consola desarrollada en **Python** con persistencia en **SQLite**, diseñada bajo una arquitectura modular separada por capas (acceso a datos, lógica de negocio/seguridad e interfaz de usuario) para gestionar usuarios, categorías, solicitudes de soporte e historial de estados.

## Características principales

* **Autenticación y seguridad:** contraseñas almacenadas mediante hash `PBKDF2-HMAC-SHA256` (600.000 iteraciones y sal aleatoria de 16 bytes), comparación segura con `hmac.compare_digest` y consultas SQL parametrizadas (`?`) para prevenir inyección SQL.
* **Control de acceso por rol (RBAC):**
  * **Administrador:** gestiona usuarios, categorías, solicitudes y reportes.
  * **Operador:** gestiona únicamente solicitudes y reportes.
* **Reglas de negocio:**
  * No se permite desactivar al único Administrador activo.
  * Flujo de estados controlado: `Pendiente → En proceso → Resuelta → Cerrada`.
  * Al pasar una solicitud a `En proceso` es obligatorio asignar un usuario responsable activo.
  * Eliminación lógica (`activo = 0`) en usuarios, categorías y solicitudes (no se ejecutan `DELETE` físicos).
  * Trazabilidad completa de cambios en la tabla `historial_estados`.

## Estructura del proyecto

* `main.py`: punto de entrada que conecta repositorios, servicios y menú.
* `database_manager.py`: conexión a SQLite (`soporte_tecnico.db`) y creación de las 4 tablas (`usuarios`, `categorias`, `solicitudes`, `historial_estados`) con `PRAGMA foreign_keys = ON`.
* `init_db.py`: carga inicial de usuarios y categorías base.
* `auth_service.py`: clases `AuthService` (hashing, login/logout, validación de rol) y `UsuarioService`.
* `usuario_repository.py`: operaciones SQL para la tabla `usuarios`.
* `categoriaRepository.py` / `categoriaService.py`: repositorio y servicio de categorías.
* `solicitud_repository.py` / `solicitud_service.py`: repositorio y servicio de solicitudes, transiciones de estado, historial y reportes.
* `menu.py`: interfaz de consola (`MenuConsola`) para los roles Administrador y Operador.

## Requisitos

* Python 3.x (solo utiliza módulos de la librería estándar: `sqlite3`, `hashlib`, `hmac`, `secrets`).

## Instalación y ejecución

1. Ubícate en la carpeta del proyecto desde la terminal.
2. Inicializa la base de datos y los datos de prueba (solo la primera vez):
   ```bash
   python init_db.py