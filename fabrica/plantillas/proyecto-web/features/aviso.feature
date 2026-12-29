# language: es
Característica: Avisos para quien visita la web

  @local
  Escenario: Se muestra el aviso vigente
    Dada una fuente de avisos que responde "Cerramos el lunes" con nivel "alerta"
    Cuando alguien pide el aviso
    Entonces recibe "Cerramos el lunes" con nivel "alerta"
    Y la respuesta no está degradada

  @local
  Esquema del escenario: La web sigue funcionando si la fuente falla
    Dada una fuente de avisos que <fallo>
    Cuando alguien pide el aviso
    Entonces recibe el aviso de respaldo
    Y la respuesta está degradada

    Ejemplos:
      | fallo                     |
      | no existe                 |
      | responde con error        |
      | no contesta a tiempo      |
      | envía datos que no sirven |

  @local
  Escenario: Un fallo pasajero no se nota
    Dada una fuente de avisos que falla una vez y luego responde "Todo normal"
    Cuando alguien pide el aviso
    Entonces recibe "Todo normal" con nivel "info"
