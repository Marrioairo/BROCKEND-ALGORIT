# Ejemplo ficticio

Cliente y datos inventados. Pedido: «Somos una gestoría de 12 personas. Creemos que alguien intenta entrar en nuestro servidor. Queremos saberlo sin tener que mirar los registros a mano».

# Encargo: saber cada mañana quién intentó entrar en el servidor y si lo consiguió

- **Tipo:** propio
- **Problema:** nadie revisa los registros; sospechan de intentos de acceso [pedido del cliente]

## Alcance
- Incluye: informe diario de accesos fallidos y logrados por SSH, por dirección y usuario, en un servidor Linux (inferencia: el pedido solo dice «servidor»)
- No incluye: bloquear direcciones, vigilar los ordenadores de la oficina, atender un ataque en marcha

## Criterios de aceptación
1. Con 5 intentos fallidos y 1 acceso logrado desde un equipo de prueba, al generar el informe, se ven los 6 con su hora y dirección. Lo comprueba el cliente con un acceso de prueba.
2. Con un registro ilegible o ausente, el informe dice que está incompleto y por qué; nunca «0 intentos».
3. Con un nombre de usuario que contiene texto malicioso, el informe lo muestra como texto y no cambia el recuento. Lo comprueba una prueba automática.

## Datos
| Dato | ¿Personal o secreto? | Dónde vive | ¿Sale de ahí? ¿A quién? |
|---|---|---|---|
| Direcciones IP y usuarios | Personal | `/var/log` del servidor | No: el informe se genera y se guarda en el servidor |

## Riesgo
- Si falla: el cliente cree que no hay intentos cuando sí los hay. Vuelta atrás: desinstalar; el programa solo lee.
- Código sensible: lectura de registros, porque un atacante escribe parte de ellos

## Arquitectura
Un ejecutable en el propio servidor, lanzado una vez al día, con permiso solo de lectura sobre los registros. Sin servicios externos.

## Entrega y soporte
Ejecutable, instalador, desinstalador y una página de manual. Plazo de soporte: pregunta abierta.

## Precio
- Base: tres rebanadas (leer registros, informe, instalación); sin gastos externos conocidos
- Importe: **lo decide el usuario**

## Preguntas abiertas
- [ ] ¿Qué sistema y versión tiene el servidor, y quién lo administra? — cambia el alcance; si es Windows, es otro trabajo
- [ ] ¿Cómo queréis recibir el informe? — por correo saldrían datos personales del servidor
- [ ] ¿Durante cuánto tiempo esperáis soporte? — cambia el precio

**Estado: no está listo para construir.** Tres preguntas cambian el alcance, los datos o el precio.
