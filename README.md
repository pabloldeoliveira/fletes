# Fletes · Paso del Pino

Segundo prototipo para Windows, desarrollado con Unreal Engine 5.8 y Chaos Vehicles. Abrí `Src/Prototipo2/Windows/Fletes.exe` en la copia local o compilá el proyecto. Si trasladás el juego a otra PC, copiá la carpeta `Windows` completa.

En la PC de desarrollo también podés abrir `Binaries/Win64/Fletes.exe` directamente. Usa el mapa y los recursos preparados en `Saved/Cooked/Windows`. La opción `bUseZenStore=False` en `Config/DefaultGame.ini` permite jugar con el editor y el servidor Zen cerrados. Si borraste `Saved` o el proceso queda sin ventana intentando conectarse a Zen, regenerá el contenido con `.\Scripts\Ruta\Compilar.ps1 -Windows`.

## Primer viaje

Elegí a **El Turro**, **El Melenudo** o **El Rulo** con las flechas o haciendo clic en su nombre. Pulsá **C** o hacé clic en **Vestuario** para cambiar la ropa. Con **Enter** o **Arrancar** comienza el viaje. **Q** cierra el juego desde el selector. Todos tienen la misma velocidad y capacidad de carga. Al reiniciar el viaje volvés al selector.

En El Pinar, acercate al cajón que marca la flecha. Levantalo con **G** y volvé a pulsar **G** junto a la parte trasera de la camioneta. Cargá los tres, subí con **E** y seguí la ruta hasta La Posta. Frená junto a la zona verde, bajá y llevá cada cajón al lugar señalado. **Enter** inicia otro viaje después de entregar los tres.

| Control | A pie | En la chata |
|---|---|---|
| W A S D | Caminar | Acelerar, girar y frenar. Mantené S para retroceder |
| Mouse | Mirar | Mover en vertical. Mantené el botón derecho para girar la cámara |
| G | Tomar o dejar el cajón marcado | — |
| E | Subir con las manos libres | Bajar una vez detenido |
| Espacio | — | Freno de mano |
| R | Volver con la chata al camino | Enderezar y recuperar la chata |
| P | Pausa | Pausa |

En pausa, **P** continúa, **R** reinicia el viaje y **Q** sale. En el ejecutable también podés pausar con **Esc**.

## Proyecto

El mapa de inicio es `/Game/Ruta/PasoDelPino`. Para jugar en el editor alcanza con abrir ese mapa y usar Play. Los modelos y el nivel están guardados en `Content/Ruta`. La partida corre en C++ y se puede ejecutar sin Python.

| Archivo en `Source/Fletes/Ruta` | Responsabilidad |
|---|---|
| `RutaLevel` | El actor de encargo guarda los puntos de carga, destino y recuperación, y el radio de estacionamiento. Los grupos de vegetación y utilería usan instancias |
| `RutaManifest` | Reglas de carga y entrega, sin dependencias de actores o de la interfaz |
| `RutaGame` | Inicio, posesión, interacción, fijación de cajones, pausa y recuperación |
| `RutaMover` | Personaje con esqueleto, marcha y postura de carga |
| `RutaCrewHUD` | Selector de fletero y vestuario, con vista previa del personaje jugable |
| `RutaPickup` | Chasis, ruedas, suspensión, transmisión, frenos y cámara |
| `RutaAudio` | Motor según revoluciones y golpes de carga, generados en el mezclador de Unreal |
| `RutaHUD` | Objetivo, progreso, indicador de distancia, velocidad y pausa |
| `RutaDriveCheck` | Prueba de estados y recorrido automático para desarrollo |

Para ajustar dónde se permite descargar, seleccioná el actor `RutaJob` del nivel y editá `ParkingRadiusCm` en la categoría **Flete**. Se mide en horizontal desde la caja de la chata hasta el centro del playón de entrega. El valor inicial es de 830 cm.

`Scripts/Ruta/bake.py` es una herramienta opcional de autoría. Se ejecuta con `UnrealEditor-Cmd.exe` y `-ExecutePythonScript`, con el editor cerrado. Produce fuentes GLB en `Saved/Ruta`, importa los modelos que faltan y prepara materiales y colisiones. Conserva los modelos existentes y el mapa si ya existe. Para incorporar cambios de geometría a un modelo existente, reimportá su GLB en el editor y revisá sus colisiones. El script modifica los materiales y las colisiones de los modelos de Ruta, así que revisá el diff antes de conservar cambios de autoría.

El prototipo anterior permanece en `/Game/FleteBosque/Lvl_FleteBosque`. Su script `Scripts/Flete_Bosque_UE5_V58.py` y el subsistema de proyección del túnel pertenecen a ese mapa. Para activar el prototipo anterior, abrí ese mapa en el editor y ejecutá el script V58 desde la consola de Python. Los ajustes de renderizado son compartidos por el proyecto. Los túneles, el tráfico y el tren siguen fuera de la misión nueva.

## Cómo agregar una vestimenta

Los tres cuerpos de `Content/Ruta/Cuadrilla` usan `Fletero_Skeleton`, los mismos doce huesos y un único material `M_Cuadrilla`. El parámetro de textura `Vestuario` cambia sobre el personaje de la partida. La opción inicial de cada lista es la predeterminada.

1. Exportá una textura existente, por ejemplo `T_Turro_0`, desde el navegador de contenido. También podés usar el TGA de `Saved/Ruta/Cuadrilla` si generaste las fuentes locales.
2. Editá la imagen en sRGB y conservá la distribución de 256 × 256. Arriba hay dos filas de ocho muestras de color. La primera cubre piel, nariz, pelo, barba, tela, ribete, detalle y cuello. La segunda cubre jean, bolsillo, dobladillo, calzado, suela, tinta, blanco y metal. Abajo están el frente y el dorso de la remera, de izquierda a derecha.
3. Importá la textura con un nombre nuevo en `/Game/Ruta/Cuadrilla`. En Paso del Pino seleccioná el actor **Flete a La Posta** (`RutaJob`), abrí **Flete → Crew**, elegí al fletero y agregá un elemento en **Outfits** con su nombre y textura **Atlas**. Guardá el nivel.
4. Probá el cambio con **C** en Play. Para usarlo en Windows, volvé a empaquetar con `.\Scripts\Ruta\Compilar.ps1 -Windows`.

`Scripts/Ruta/cuadrilla.py` define los modelos y las texturas iniciales. `Scripts/Ruta/vestuario.py` se ejecuta desde Unreal Editor con Python después de compilar el editor y contar con la malla original `Fletero`. Genera las fuentes GLB y TGA, importa los recursos faltantes, comprueba los huesos y asigna el esqueleto, la física y el material compartidos. Para actualizar un recurso existente, reimportá su fuente. El selector y la partida funcionan sin Python.

## Compilar y comprobar

Desde PowerShell en la raíz del proyecto con UE 5.8 y las herramientas C++ de Visual Studio instaladas, ejecutá el comando correspondiente.

```powershell
# Compilar el editor
.\Scripts\Ruta\Compilar.ps1

# Compilar y empaquetar en Src/Prototipo2/Windows
.\Scripts\Ruta\Compilar.ps1 -Windows

# Probar el ejecutable de Binaries/Win64 a 1080p sin ventana
.\Scripts\Ruta\Verificar.ps1 -Local -Width 1920 -Height 1080

# Probar la versión empaquetada en las mismas condiciones
.\Scripts\Ruta\Verificar.ps1 -Width 1920 -Height 1080

# Capturar las vestimentas y recorrer la misión con El Melenudo de recital
.\Scripts\Ruta\Verificar.ps1 -Person Melenudo -Alternative -Screenshots
```

Cada recorrido comprueba todas las combinaciones de malla y textura, confirma una elección y verifica que se conserve al entregar los cajones. `-Person` acepta `Turro`, `Melenudo` o `Rulo`. Si omitís los parámetros, el viaje se hace con El Turro de local. Buscá `RUTA_CREW PASS` en el registro para identificar la combinación elegida.

La prueba `Fletes.Ruta.Manifest` puede ejecutarse en Session Frontend → Automation. Comprueba el orden de los cajones y rechaza acciones fuera de alcance, al volante o tras la última entrega. El recorrido `-RutaCheck` controla los personajes mediante código y usa las interacciones y físicas de la partida. Buscá `RUTA_CHECK PASS Entregados 3/3` para confirmar que los tres cajones quedaron en sus posiciones finales. Registrá por separado la prueba manual de teclado, mouse, audio y pausa.

Los resultados de `Verificar.ps1` se guardan en `Saved/PruebasRuta`. La línea `RUTA_DRIVE` mide únicamente la conducción. Para comparar cambios, usá el mismo equipo, resolución, perfil gráfico, semilla y recorrido, sin capturas ni compilaciones de fondo.

- `fps` es el promedio. El objetivo de 60 FPS equivale a 16,67 ms por cuadro.
- `p95_ms` es el tiempo en el que se completó el 95 % de los cuadros. `max_ms` indica cuánto tardó el cuadro más lento.
- `slow_frames` cuenta los cuadros que tardaron más de 33,3 ms, el límite para sostener 30 FPS. Si aparece una advertencia, revisá el registro y repetí la medición.

### Referencia del 27 de diciembre de 2026

En la compilación Development de Windows con GTX 970, DirectX 11, renderizado sin ventana y VSync desactivada, todos los recorridos terminaron con tres cajones en sus posiciones de entrega.

| Prueba | Resolución | Capturas | Conducción | FPS promedio | p95 | Máximo | Cuadros > 33,3 ms |
|---|---|---|---:|---:|---:|---:|---:|
| Inicial | 1600 × 900 | Sí | 20,71 s | 189,1 | 5,97 ms | — | — |
| Inicial | 1920 × 1080 | No | 20,59 s | 139,0 | 7,95 ms | — | — |
| Antes del refactor | 1920 × 1080 | No | 20,61 s | 141,4 | 7,97 ms | — | — |
| Después, viaje 1 | 1920 × 1080 | No | 20,59 s | 140,3 | 7,90 ms | 14,20 ms | 0 |
| Después, viaje 2 | 1920 × 1080 | No | 20,59 s | 138,4 | 8,13 ms | 13,24 ms | 0 |
| Selector, El Turro (paquete) | 1920 × 1080 | No | 20,61 s | 138,1 | 8,03 ms | 12,78 ms | 0 |
| Selector, El Rulo (local) | 1920 × 1080 | No | 20,59 s | 138,3 | 8,05 ms | 13,22 ms | 0 |

El registro anterior al refactor omitía el tiempo máximo y el recuento de cuadros lentos. Las mediciones corresponden al mapa pequeño y excluyen el arranque, el selector, los tramos a pie, el editor, el tráfico y la proyección hiperbólica. En la comprobación visual con El Melenudo a 1600 × 900 se registró un cuadro de 128,65 ms con las capturas activadas. Compará el rendimiento con las capturas desactivadas.

## Documentación del código

El archivo `Doxyfile` incluye el código de Ruta, las dependencias del módulo y los scripts de Python. Para regenerar la documentación desde la raíz del proyecto con Doxygen instalado, ejecutá `doxygen Doxyfile`. Si usás la copia portátil de esta máquina, el comando es `.\Saved\RutaTools\doxygen\doxygen.exe Doxyfile`.

Abrí `Saved/DocumentacionRuta/html/index.html` en el navegador. Los archivos generados y las herramientas portátiles quedan en `Saved` y se pueden regenerar o reinstalar por separado.
