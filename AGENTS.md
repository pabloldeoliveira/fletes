# AGENTS.md

Estas directivas se aplican a todo el proyecto Fletes.

## Objetivo del juego

Desarrollar un simulador de fletes basado en la sociedad argentina. Reflejar la vida cotidiana del país en los personajes, los encargos, los vehículos, los paisajes y el humor. Usar español rioplatense y voseo en los textos dirigidos al jugador.

## Prioridades

- Procurar que el juego se mantenga en **30 FPS como mínimo** al incorporar mecánicas, modelos, actores, geometría o efectos. Mantener **60 FPS** como objetivo de fluidez en el equipo de referencia.
- Generar el terreno de forma procedural. Crear paisajes coloridos y coherentes con cada región, variando los tonos, tamaños y distribución de árboles, hierbas, pastos, césped, flores, arbustos y otras plantas donde corresponda.
- Conservar una estética *low poly* con siluetas reconocibles. Asegurar que el camino, los obstáculos y los puntos de carga y entrega se distingan del entorno.
- Mantener una estructura de archivos y carpetas fácil de comprender y ampliar. Agrupar por sistema y separar responsabilidades.

## Reglas de implementación

- Formatear e indentar el código de manera consistente. Respetar las convenciones de Unreal Engine en C++ y las del lenguaje en las herramientas auxiliares.
- Dejar una línea en blanco antes y después de cada estructura de control, incluidos `if`, `for`, `while`, `do while` y `switch`. Mantener juntas las ramas de una misma estructura, como `if / else if / else` y `do / while`.
- Documentar en español las clases, estructuras, enumeraciones, funciones y métodos. Explicar su propósito y mantener los comentarios al día cuando cambie el comportamiento.
- Usar comentarios compatibles con **Doxygen** y generar con Doxygen la documentación del código. En C++, escribir el contrato junto a la declaración con `/** ... */`, `@brief`, `@param` y `@return` según corresponda. Evitar duplicarlo en la definición.
- En funciones complejas, explicar brevemente las variables y constantes difíciles de interpretar, sus unidades y el motivo de los valores elegidos. Usar nombres descriptivos y constantes con nombre para los umbrales.
- Al trabajar sobre código existente, aplicar estas reglas a las secciones modificadas y evitar reformatear archivos ajenos a la tarea.

## Arquitectura y contenido

- Trabajar sobre el segundo prototipo, cuyo mapa inicial es `/Game/Ruta/PasoDelPino`. Conservar `/Game/FleteBosque/Lvl_FleteBosque` y el script V58 como referencia, salvo que la tarea requiera modificarlos.
- Mantener la lógica de juego en C++ bajo `Source/Fletes/Ruta/`, los recursos en `Content/Ruta/` y las herramientas en `Scripts/Ruta/`. Reservar Python para preparar contenido y automatizar tareas del editor. La partida debe funcionar en el ejecutable sin Python.
- Separar las reglas del flete de la entrada del jugador, la física y la interfaz. Exponer como datos editables los parámetros que cambian entre encargos o escenarios.
- Usar semillas reproducibles para el terreno y la vegetación. Respetar caminos, accesos, zonas de interacción y puntos de aparición. Al regenerar contenido, preservar los ajustes manuales del nivel.
- Agrupar las piezas fijas de cada modelo y usar instancias para elementos repetidos. Reservar actores independientes para objetos con comportamiento propio. Usar colisiones simples que correspondan a su volumen físico.
- Preferir eventos para cambios de estado. Reservar `Tick` para actualizaciones continuas y evitar búsquedas globales de actores o reconstrucciones de geometría por cuadro.

## Pruebas y rendimiento

- Ajustar las pruebas al alcance del cambio. Para cambios de C++, compilar con `.\Scripts\Ruta\Compilar.ps1`. Al modificar las reglas de carga y entrega, ejecutar la prueba `Fletes.Ruta.Manifest` y ampliar su cobertura cuando corresponda.
- Para validar la partida completa, empaquetar con `.\Scripts\Ruta\Compilar.ps1 -Windows` y ejecutar `.\Scripts\Ruta\Verificar.ps1 -Width 1920 -Height 1080`. Comprobar que el recorrido finalice con `RUTA_CHECK PASS` y los tres cajones entregados.
- Ante cambios que puedan afectar los FPS, comparar el ejecutable antes y después con el mismo equipo, resolución, perfil gráfico, semilla y recorrido. La referencia actual es una GTX 970 con DirectX 11. Medir sin capturas ni compilaciones de fondo.
- Revisar el promedio de FPS y el percentil 95 del tiempo por cuadro en `RUTA_DRIVE`. Esa medición cubre la conducción. Comprobar también las escenas afectadas y buscar caídas por debajo de 30 FPS, equivalentes a cuadros de más de 33,3 ms. El promedio puede ocultar tirones.
- Si aparece una regresión, investigar su causa y volver a medir. Informar qué se probó, los resultados y lo que quedó sin verificar. Actualizar `README.md` cuando cambien los controles, la estructura o los pasos de compilación y prueba.
