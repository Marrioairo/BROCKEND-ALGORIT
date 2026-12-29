# language: es
Característica: La web responde

  Escenario: La portada se abre
    Cuando alguien abre "/"
    Entonces la respuesta es correcta
    Y la página tiene un título y un encabezado con texto

  Escenario: El servicio de avisos siempre da un aviso
    Cuando alguien abre "/api/aviso"
    Entonces la respuesta es correcta

  Escenario: Lo que no existe se dice
    Cuando alguien abre "/api/inventado"
    Entonces la respuesta es "404"
