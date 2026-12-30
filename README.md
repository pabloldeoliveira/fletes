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
| E | Hablar si estás cerca de Peter o subir a la chata con las manos libres | Bajar una vez detenido |
| C | Abrir la carta de colores junto a Peter con la chata estacionada | — |
| V | Alternar entre la vista original y la proyección 3D después de salir del túnel | Igual que a pie |
| Espacio | — | Freno de mano |
| R | Volver con la chata al camino | Enderezar y recuperar la chata |
| P | Pausar y elegir vistas con 1 y 2 | Igual que a pie |

En pausa, **P** continúa, **R** reinicia el viaje y **Q** sale. En el ejecutable también podés pausar con **Esc**.

En **P → Geometrías**, pulsá **1** para cambiar la vista hiperbólica o **2** para cambiar la esférica. La columna iluminada indica la opción elegida. Podés elegir antes de entrar al túnel, incluso desde la zona euclídea. Las preferencias se guardan por separado en `GameUserSettings.ini`.

## Túnel del Flete y tráfico

Salí de El Pinar por la ruta hacia La Posta y mantenete a la derecha. A unos 110 metros del galpón vas a ver el cartel del túnel. La galería tiene una bifurcación en T.

- **Derecho** salís hacia La Posta para completar la entrega.
- **A la izquierda** tomás el ramal de la autopista, que da una vuelta y vuelve a la ruta antes del túnel. Bajá la velocidad y dejá pasar a los autos que vienen de frente antes de doblar.

La conexión también se puede recorrer al revés desde el primer cruce al salir de El Pinar.

Los siete autos recorren dos carriles en sentidos opuestos. Frenan en las curvas y al encontrar al fletero, la camioneta o una fila de autos. Siguen recorridos fijos sin adelantamientos. En el actor **Autopista y tráfico** podés ajustar la velocidad de crucero y la lista de modelos. La chata sigue usando las físicas de Chaos.

## Geometría de la misión

Cada viaje empieza en geometría euclídea. Al entrar por una boca y salir por otra del mismo túnel se activa el destino de la salida, tanto a pie como al volante. El indicador del flete muestra el modo activo. La vista cambia suavemente durante 0,8 segundos.

| Salida del Túnel del Flete | Modo al salir |
|---|---|
| El Pinar, hacia el galpón y el taller | Euclídea |
| La Posta, hacia la entrega | Esférica |
| Autopista, por el ramal | Hiperbólica |

Dar marcha atrás y salir por la misma boca conserva el modo. Al subir, bajar o recuperar la camioneta con **R** se cancela el cruce pendiente y se mantiene la geometría vigente. Los autos de tráfico nunca activan los portales.

**Proyección 3D** es la opción inicial de ambas familias. Doblá a la izquierda para ver el espacio hiperbólico o seguí derecho para ver el esférico. Al salir podés alternar con **V** entre la proyección 3D y la lente **Original** de esa familia. Subí la mirada con el mouse para ver el terreno sobre tu cabeza en la esfera.

En la vista hiperbólica el juego transforma posiciones completas en el espacio tridimensional desde el ojo del jugador. Se retiró el aplanamiento vertical del disco anterior. En la vista esférica la superficie de Paso del Pino se cierra alrededor del observador. Las lentes originales actúan sobre la imagen después de renderizar la escena.

La conducción, las colisiones, los metros que muestra el HUD, el tráfico y las reglas del flete siguen usando las coordenadas físicas euclídeas. El selector y la carta de colores conservan la vista normal.

### Configurar un túnel en Unreal

1. Seleccioná el actor **Túnel del Flete** en Paso del Pino. Elegí el componente de la boca que querés editar, por ejemplo `BocaAutopista`.
2. En **Geometría**, elegí `Destination` o desactivá `Change on Exit` para conservar el modo al salir. Esa boca sigue sirviendo como entrada.
3. Para otra galería, duplicá el túnel o agregá componentes **Boca de geometría** (`URutaPortal`) a un mismo actor. El eje X positivo de cada componente debe apuntar hacia afuera. Centrá el plano sobre la abertura y ajustá las semiextensiones Y y Z al ancho y la altura. La X solo da grosor a la guía del editor. Usá un actor distinto por túnel.
4. Guardá el nivel. Las bocas usan su transformación en el mundo, por lo que podés rotar y mover la galería como una unidad. La posición de la ruta y los carriles de tráfico se edita aparte.

### Usar el estado desde C++ o Blueprint

En la partida individual, `GetWorld()->GetSubsystem<URutaGeometry>()` da acceso al estado del mundo. Una misión puede consultar `Current()`, escuchar `OnGeometryChanged` con los modos anterior y actual, o pedir un cambio con `SetGeometry(ERutaGeometry::Hyperbolic)`. Repetir el modo vigente no emite otro evento. Si una mecánica teletransporta al jugador, llamá a `ForgetPath()` antes del salto para evitar cruces ficticios. También se descartan automáticamente saltos de más de 20 metros por cuadro.

`ARutaGeometryCamera` escucha los cruces y combina por separado las dos proyecciones y las lentes. `HyperbolicRadiusCm`, `SphericalRadiusCm`, `Strength` y `TransitionSeconds` se editan en los valores predeterminados de la cámara. `ARutaController::ProjectMarker` usa la misma transformación que las mallas y luego corrige la lente.

El vector histórico `Disco` de `MPC_Proyeccion` contiene la posición del ojo en centímetros y una bandera de activación. La cámara y los materiales usan la misma transformación.

- En H³ el eje X del valle es la geodésica principal. A cada sección transversal de coordenadas `u = (y,z)/R` le corresponde `a = √(1 + |u|²)`. La posición en el hiperboloide es `(a cosh(t), a sinh(t), u)`, con `t = (x − x_ojo)/R`. Un cambio de marco de Lorentz centra la vista en el ojo antes de proyectar en la bola de Poincaré. `MarcoHiperbolico` contiene el par transversal del ojo, su factor temporal e inversa del radio. El radio inicial de 67 m regula cuánto se achica el paisaje a lo largo de la ruta.
- En S³ se usa una carta estereográfica de radio 52 m con origen debajo del centro del mapa. Si `E` es el ojo respecto de ese origen y `D` es el desplazamiento respecto del ojo, `Curvatura3D` contiene `b = E / (4 R² + |E|²)`. El vector visible es `(D + b |D|²) / (1 + 2 b·D + |b|² |D|²)`. El suelo se prolonga con anillos hasta cerrar la superficie por encima de la cámara. Esta representación cubre la primera intersección con el terreno y no dibuja vueltas sucesivas del mismo objeto.

`RutaCurvedGround.cpp` genera una superficie visual por nivel. El suelo original conserva su colisión. `MI_PaisajeCurvo` hereda de `M_Pintura` y amplía el margen de visibilidad para cada instancia del paisaje y los autos mientras dure la proyección. El margen de 1500 m supera la diagonal del valle. Se excluye el cierre de la esfera para que los vértices de sus anillos externos puedan recorrer distancias mayores. Al volver al modo plano se restaura el material anterior.

Los recursos ya están incluidos en Windows. Para regenerarlos en el editor, `Scripts/Ruta/preparar_geometria.py` crea `M_VistaCurva` si falta y `Scripts/Ruta/preparar_poincare.py` prepara la colección y conecta la proyección en `World Position Offset` de los materiales de Ruta. Conserva las demás salidas y se detiene si encuentra un desplazamiento ajeno. Los modelos nuevos que usen `M_Pintura` heredan el efecto. Para otros materiales, agregá su ruta a `preparar_poincare.py` y ejecutalo con `-ExecutePythonScript`. El mapa original de V58 sigue con su propio sistema de renderizado.

`ModeloVial` en `geometry.py` subdivide el pavimento y la galería al generar los modelos. Se conserva la caja física de `Suelo`. `RutaCurvedGround` crea al cargar una malla visual para las vistas 3D y prolonga su perímetro en anillos hasta cerrar la esfera. Los vértices se proyectan en la GPU sin reconstruir la malla. Al agregar otro escenario, revisá el origen, la altura y las dimensiones de su suelo.

## Taller de Peter

En El Pinar cruzá el camino frente al galpón de carga. Peter te espera con su campera azul junto a los tarros. A menos de 2,2 metros, pulsá **E** para hablarle. La cámara gira para que veas su saludo y podés seguir mirando con el mouse. Podés ir caminando sin llevar la camioneta.

Para pintar, estacioná con el centro de la chata dentro del recuadro amarillo, frená y bajá con **E**. Acercate a Peter con las manos libres y pulsá **C**. Elegí rojo, azul, verde, crema o negro con las flechas o haciendo clic en una muestra. **Enter** confirma y **C** o **Esc** recuperan el color anterior. La pintura es gratuita y dura hasta que reinicies el viaje.

### Diálogos y voces

Seleccioná **Taller de Peter** en el nivel y abrí su componente **Conversacion**. Cada elemento de **Lines** admite un subtítulo y un recurso de sonido **Voice**. Con las voces vacías, Peter elige un texto al azar y lo muestra durante 4,5 segundos. Cuando haya clips, elegirá solo entre las frases con audio y mostrará su subtítulo mientras suena el clip. Una nueva pulsación corta la voz anterior. Si hay dos o más opciones, evita repetir la última.

Los clips se incorporan como sonidos individuales de Unreal sin bucle. La partida todavía usa las frases de texto. Al agregar las grabaciones, asigná a cada clip su transcripción y guardá el nivel antes de empaquetar.

## Proyecto

El mapa de inicio es `/Game/Ruta/PasoDelPino`. Para jugar en el editor alcanza con abrir ese mapa y usar Play. Los modelos y el nivel están guardados en `Content/Ruta`. La partida corre en C++ y se puede ejecutar sin Python.

| Archivo en `Source/Fletes/Ruta` | Responsabilidad |
|---|---|
| `RutaLevel` | El actor de encargo guarda los puntos de carga, destino y recuperación, y el radio de estacionamiento. Los grupos de vegetación y utilería usan instancias |
| `RutaManifest` | Reglas de carga y entrega, sin dependencias de actores o de la interfaz |
| `RutaGame` | Inicio, posesión, interacción, fijación de cajones, pausa y recuperación |
| `RutaMover` | Personaje con esqueleto, marcha y postura de carga |
| `RutaCrewHUD` | Selector de fletero y vestuario, con vista previa del personaje jugable |
| `RutaConversation` | Componente de diálogo, proximidad, subtítulos y reproducción de voces |
| `RutaWorkshop` | Edificio, colisiones, gesto de Peter, estacionamiento y cámara de pintura |
| `RutaWorkshopHUD` | Indicaciones del taller, diálogo y muestras interactivas |
| `RutaWorkshopCheck` | Pruebas de interacción y mediciones de la visita al taller |
| `RutaTunnel` | Galería en T, carteles, luces y volúmenes de colisión |
| `RutaPortal` | Plano de cruce de cada boca y destino configurable |
| `RutaGeometry` | Estado de geometría por mundo, registro de bocas y notificación de cambios |
| `RutaGeometryCamera` | Proyección 3D del mundo, preferencias por familia y transición visual |
| `RutaCurvedGround` | Superficie de juego y cierre del terreno en la esfera |
| `RutaGeometryCheck` | Ensayos de cruce, regreso y correspondencia de marcadores |
| `RutaTraffic` | Enlace, defensas, carriles cerrados, avance y frenado de los vehículos |
| `RutaPickup` | Chasis, ruedas, suspensión, transmisión, frenos y cámara |
| `RutaAudio` | Motor según revoluciones y golpes de carga, generados en el mezclador de Unreal |
| `RutaHUD` | Objetivo, progreso, indicador de distancia, velocidad, pausa y contador de FPS |
| `RutaDriveCheck` | Prueba de estados y recorrido automático para desarrollo |

Para ajustar dónde se permite descargar, seleccioná el actor `RutaJob` del nivel y editá `ParkingRadiusCm` en la categoría **Flete**. Se mide en horizontal desde la caja de la chata hasta el centro del playón de entrega. El valor inicial es de 830 cm.

`Scripts/Ruta/bake.py` es una herramienta opcional de autoría. Se ejecuta con `UnrealEditor-Cmd.exe` y `-ExecutePythonScript`, con el editor cerrado. Produce fuentes GLB en `Saved/Ruta`, importa los modelos que faltan y prepara materiales y colisiones. Conserva los modelos existentes y el mapa si ya existe. Para incorporar cambios de geometría a un modelo existente, reimportá su GLB en el editor y revisá sus colisiones. El script modifica los materiales y las colisiones de los modelos de Ruta, así que revisá el diff antes de conservar cambios de autoría.

`Scripts/Ruta/taller.py` define la geometría y `preparar_taller.py` genera los GLB, importa los recursos faltantes y prepara el material de pintura. `instalar_taller.py` añade el actor si falta en el nivel existente. Estos dos últimos scripts se ejecutan en el editor compilado mediante `-ExecutePythonScript`. El taller ya está incluido en Paso del Pino.

`Scripts/Ruta/tunel.py` genera los modelos, las trayectorias y los puntos de las defensas. En Unreal, `preparar_tunel.py` importa las mallas faltantes en `Content/Ruta/Vial` y desactiva Nanite en esas mallas y en `Modelos/Asfalto` para conservar las líneas y señales en DirectX 11. `instalar_tunel.py` coloca los actores y despeja las instancias que invaden la obra. Ambos se ejecutan con `-ExecutePythonScript`. El nivel ya incluye la instalación. Si los dos actores ya existen, el instalador conserva sus ajustes.

El prototipo anterior permanece en `/Game/FleteBosque/Lvl_FleteBosque`. Su script `Scripts/Flete_Bosque_UE5_V58.py` y el subsistema de proyección del túnel pertenecen a ese mapa. Para activar el prototipo anterior, abrí ese mapa en el editor y ejecutá el script V58 desde la consola de Python. Los ajustes de renderizado son compartidos por el proyecto. El tren sigue fuera de la misión nueva.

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

# Probar el taller y después completar el viaje con la chata azul
.\Scripts\Ruta\Verificar.ps1 -Workshop -Width 1920 -Height 1080

# Probar el frenado ante el fletero y capturar el ramal y los portales
.\Scripts\Ruta\Verificar.ps1 -Traffic -Screenshots

# Probar los destinos originales y comparar las cuatro vistas desde la misma posición
.\Scripts\Ruta\Verificar.ps1 -Geometry -Screenshots

# Medir la conducción y la descarga con la geometría hiperbólica sin alterar el nivel
.\Scripts\Ruta\Verificar.ps1 -Hyperbolic -Width 1920 -Height 1080

# Capturar las vestimentas y recorrer la misión con El Melenudo de recital
.\Scripts\Ruta\Verificar.ps1 -Person Melenudo -Alternative -Screenshots
```

Cada recorrido comprueba todas las combinaciones de malla y textura, confirma una elección y verifica que se conserve al entregar los cajones. `-Person` acepta `Turro`, `Melenudo` o `Rulo`. Si omitís los parámetros, el viaje se hace con El Turro de local. Buscá `RUTA_CREW PASS` en el registro para identificar la combinación elegida.

Con `-Workshop`, la prueba coloca al fletero y la chata en puntos de control, verifica el diálogo, el bloqueo fuera de la zona, la cancelación y la confirmación. `RUTA_TALLER PASS` registra los tiempos por cuadro de esa visita por separado. Luego restaura la posición inicial y comprueba que el vehículo conserve el azul al entregar la carga. La maniobra de estacionamiento queda para la prueba manual.

La prueba `Fletes.Ruta.Manifest` puede ejecutarse en Session Frontend → Automation. Comprueba el orden de los cajones y rechaza acciones fuera de alcance, al volante o tras la última entrega. El recorrido `-RutaCheck` controla los personajes mediante código y usa las interacciones y físicas de la partida. Buscá `RUTA_CHECK PASS Entregados 3/3` para confirmar que los tres cajones quedaron en sus posiciones finales. Registrá por separado la prueba manual de teclado, mouse, audio y pausa.

Los resultados de `Verificar.ps1` se guardan en `Saved/PruebasRuta`. La línea `RUTA_DRIVE` mide únicamente la conducción. Para comparar cambios, usá el mismo equipo, resolución, perfil gráfico, semilla y recorrido, sin capturas ni compilaciones de fondo.

- `fps` es el promedio. El objetivo de 60 FPS equivale a 16,67 ms por cuadro.
- `p95_ms` es el tiempo en el que se completó el 95 % de los cuadros. `max_ms` indica cuánto tardó el cuadro más lento.
- `slow_frames` cuenta los cuadros que tardaron más de 33,3 ms, el límite para sostener 30 FPS. Si aparece una advertencia, revisá el registro y repetí la medición.

La prueba barre ambos carriles con una caja del tamaño de la camioneta para detectar obstáculos fijos. Después maneja por el carril derecho hacia La Posta y regula la velocidad según el tránsito. `RUTA_TUNEL PASS` comprueba el movimiento de los autos y mide los cuadros entre los portales de la ruta principal. La pasada por el ramal se comprueba por espacio libre. La conducción automática con carga sigue derecho.

Con `-Traffic`, el recorrido coloca al fletero en la recta del ramal cuando hay espacio. Comprueba que el auto se frene, permanezca detenido y pase después de retirar al fletero. Buscá `RUTA_TRAFICO PASS` en el registro. Podés combinarlo con `-Workshop` y con `-Hyperbolic`. En este último caso se aplica el destino del ramal al peatón y se recupera la vista euclídea al volver a El Pinar.

Con `-Geometry` se envían al detector desplazamientos de prueba por las bocas reales antes de cargar. Se comprueban el regreso por la misma boca, la cancelación, las dos proyecciones, el menú de pausa, la alternancia de vistas, el cambio entre ramas y el retorno a El Pinar. Buscá `RUTA_PORTALES PASS`. El ensayo espera los tres destinos originales de Paso del Pino. En Automation, `Fletes.Ruta.Geometry` comprueba los límites de las bocas, la escala de la vista hiperbólica, la dirección del suelo y el ancho angular de un cartel lejano en la esfera y la posición de los marcadores en las lentes.

El viaje habitual conduce con la física de la chata hacia La Posta, comprueba el destino al entregar y mide el tramo posterior al túnel en `RUTA_SALIDA`. Con `-Hyperbolic` la prueba asigna temporalmente el modo hiperbólico a La Posta al subir a la chata, así se puede comparar el mismo trayecto con las dos vistas. Buscá `RUTA_HIPERBOLICA PASS` al descargar. Podés combinar ambas opciones. Se mantiene `-Poincare` como alias del parámetro anterior.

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
| Antes del taller, con contador (paquete) | 1920 × 1080 | No | 20,59 s | 129,6 | 9,28 ms | 26,05 ms | 0 |
| Taller, recorrido habitual (paquete) | 1920 × 1080 | No | 20,62 s | 127,2 | 9,64 ms | 29,21 ms | 0 |
| Taller, recorrido habitual (local) | 1920 × 1080 | No | 20,60 s | 126,7 | 9,63 ms | 30,58 ms | 0 |
| Taller, chata azul (paquete) | 1920 × 1080 | No | 20,60 s | 128,1 | 9,45 ms | 28,74 ms | 0 |

En la visita previa al viaje con la chata azul, `RUTA_TALLER` registró 857 cuadros a 128,4 FPS de promedio, p95 de 9,32 ms y un máximo de 25,97 ms. La prueba visual aparte a 1600 × 900 registró cinco cuadros de más de 33,3 ms al guardar las cinco capturas del taller.

El registro anterior al refactor omitía el tiempo máximo y el recuento de cuadros lentos. Las mediciones corresponden al mapa pequeño y excluyen el arranque, el selector, los tramos a pie, el editor, el tráfico y la proyección hiperbólica. En la comprobación visual con El Melenudo a 1600 × 900 se registró un cuadro de 128,65 ms con las capturas activadas. Compará el rendimiento con las capturas desactivadas.

### Túnel y tránsito del 28 de diciembre de 2026

GTX 970, DirectX 11, 1920 × 1080, Development sin ventana, sin VSync ni capturas. Se usó el mismo flete con El Turro. Durante el trayecto, el conductor de prueba ahora ocupa el carril derecho y regula la marcha según la distancia al auto de adelante.

| Medición | FPS promedio | p95 | Máximo | Cuadros > 33,3 ms |
|---|---:|---:|---:|---:|
| Paquete antes del túnel | 127,2 | 9,64 ms | 29,21 ms | 0 |
| Paquete con tráfico, recorrido | 123,2 | 10,04 ms | 30,80 ms | 0 |
| Paquete con tráfico, solo túnel | 115,6 | 10,43 ms | 29,10 ms | 0 |
| Local con tráfico, recorrido | 122,9 | 9,98 ms | 29,99 ms | 0 |
| Local con tráfico, solo túnel | 114,7 | 10,62 ms | 27,43 ms | 0 |
| Paquete tras pintar, recorrido 1 | 119,2 | 10,56 ms | 35,21 ms | 1 |
| Paquete tras pintar, recorrido 2 | 122,4 | 9,96 ms | 29,84 ms | 0 |

En el paquete, el cruce del túnel abarcó 393 de los 2539 cuadros medidos. La prueba visual de frenado a 1600 × 900 completó el recorrido y registró cinco cuadros lentos con las capturas activadas, dos de ellos dentro de la galería.

Tras pasar por el taller, los dos viajes duraron 24,16 segundos. El cuadro de 35,21 ms ocurrió fuera del túnel y no se repitió. Dentro del túnel los máximos fueron 32,39 ms y 29,84 ms. Los cuatro viajes a 1080p terminaron con los tres cajones entregados.

### Geometría del 29 de diciembre de 2026

La comparación usa el paquete de Windows con El Turro, el recorrido habitual, GTX 970, DirectX 11, 1920 × 1080 y VSync desactivada, sin capturas ni compilación de fondo. Las pasadas posteriores al cambio activaron la vista esférica al salir hacia La Posta y entregaron los tres cajones.

| Medición | FPS promedio | p95 | Máximo | Cuadros > 33,3 ms |
|---|---:|---:|---:|---:|
| Conducción antes del cambio | 126,4 | 9,49 ms | 27,46 ms | 0 |
| Conducción, primera pasada | 123,6 | 10,10 ms | 31,16 ms | 0 |
| Conducción, segunda pasada | 125,8 | 9,82 ms | 29,22 ms | 0 |
| Salida hacia La Posta, primera pasada | 127,3 | 9,69 ms | 31,16 ms | 0 |
| Salida hacia La Posta, segunda pasada | 129,2 | 9,47 ms | 28,02 ms | 0 |

Las dos pasadas locales con `-Geometry -Workshop -Traffic` completaron los cambios de modo, la visita a Peter, el frenado y la entrega. En el primer taller se midió un cuadro de 62,32 ms antes de activar la curvatura. No se reprodujo al repetir el recorrido, con un máximo de 26,87 ms en el taller. En ambas pasadas la conducción se mantuvo por debajo de 33,3 ms por cuadro. La prueba visual aparte a 1600 × 900 registró seis cuadros lentos al guardar capturas durante la conducción.

### Disco de Poincaré del 29 de diciembre de 2026

Windows Development en la GTX 970, DirectX 11, 1920 × 1080 y VSync desactivada. Mismo recorrido con El Turro y siete autos, sin capturas ni compilación de fondo. Todas las pasadas terminaron con `RUTA_CHECK PASS Entregados 3/3`. El promedio, el p95 y el máximo corresponden a la conducción completa. Las últimas dos columnas corresponden al tramo desde la salida de La Posta.

| Pasada | FPS | p95 | Máximo | Cuadros > 33,3 ms | FPS salida | p95 salida |
|---|---:|---:|---:|---:|---:|---:|
| Antes del disco, esférica original | 127,4 | 9,60 ms | 28,22 ms | 0 | 130,2 | 9,40 ms |
| Esférica alterna 1 | 122,1 | 9,90 ms | 28,64 ms | 0 | 125,6 | 9,55 ms |
| Esférica alterna 2 | 120,7 | 10,73 ms | 33,53 ms | 2 | 125,1 | 9,95 ms |
| Esférica alterna 3 | 121,3 | 10,63 ms | 29,88 ms | 0 | 123,2 | 11,90 ms |
| Disco, paquete | 124,3 | 10,05 ms | 29,24 ms | 0 | 130,7 | 10,06 ms |
| Disco, local con taller, portales y tráfico | 127,6 | 9,90 ms | 29,16 ms | 0 | 136,9 | 9,07 ms |

El recorrido habitual perdió entre un 4 y un 5 % de FPS frente a la referencia. La diferencia ya aparece dentro del túnel, antes del cambio de vista. Ahí el promedio pasó de 119,5 a 112,3–114,6 FPS. La galería y el ramal suman unos 14.800 triángulos adicionales y los materiales ahora admiten desplazamiento de vértices. Las pruebas no aíslan el costo de cada cambio. En la segunda pasada hubo un cuadro lento antes de la galería y otro después. El registro no muestra errores coincidentes y en la tercera pasada no se repitieron. Las dos pasadas con el disco mantuvieron todos los cuadros medidos por debajo de 33,3 ms. En la prueba local, Peter, la pintura, los cambios de vista y el frenado en el ramal pasaron sus verificaciones. El taller registró 127,5 FPS y un máximo de 26,14 ms.

El ensayo visual por separado a 1600 × 900 registró seis cuadros lentos al guardar capturas. Sirvió para revisar el borde del suelo, los carteles del túnel y la posición del marcador en la curva.

### Proyecciones 3D del 30 de diciembre de 2026

Windows Development, GTX 970, DirectX 11, 1920 × 1080, misma ruta, siete autos, El Turro de local, sin capturas ni compilaciones de fondo. La referencia se tomó antes del cambio de esta fecha. Se usó la salida de La Posta para ambas geometrías, con `-Hyperbolic` en la pasada hiperbólica. En todas se verificó `RUTA_CHECK PASS Entregados 3/3`.

| Pasada | FPS conducción | p95 | Máximo | Cuadros > 33,3 ms | FPS túnel | FPS salida | p95 salida |
|---|---:|---:|---:|---:|---:|---:|---:|
| Referencia, esférica anterior | 120,9 | 10,05 ms | 30,51 ms | 0 | 112,5 | 123,9 | 9,74 ms |
| Esférica 3D | 112,9 | 10,79 ms | 30,47 ms | 0 | 107,5 | 112,8 | 10,69 ms |
| Hiperbólica 3D | 113,7 | 10,66 ms | 30,19 ms | 0 | 109,9 | 113,4 | 10,71 ms |
| Local con taller, portales y tráfico | 112,3 | 11,39 ms | 31,21 ms | 0 | 105,7 | 112,1 | 11,29 ms |
| Repetición local | 117,2 | 10,14 ms | 32,62 ms | 0 | 112,5 | 116,6 | 10,15 ms |

En las dos pasadas del paquete, la conducción perdió entre un 6 y un 7 % de FPS frente a la referencia. Por diferencia de cuadros y tiempos, el tramo anterior a la galería pasó de 8,25 a 8,65–8,69 ms por cuadro, aun en vista plana. Después de la salida pasó de 8,07 a 8,82–8,87 ms. La variación entre las dos pruebas locales fue de 4,9 FPS. La nueva superficie, la subdivisión del asfalto y los márgenes para mantener visibles los objetos curvos agregan trabajo de renderizado. Las mediciones no aíslan el costo individual de cada cambio.

Ambas pasadas locales verificaron el taller, la pausa, las variantes, el retorno a la vista plana y el frenado del tráfico. El taller registró un cuadro de 44,77 ms antes de activar los portales y sin errores coincidentes. Al repetir, su máximo fue de 32,53 ms. Las capturas a 1600 × 900 se hicieron aparte porque escribirlas a disco provoca tirones.

En una pasada adicional con el perfilador de GPU de Unreal (`-csvCaptureFrames=3750 -csvGpuStats`), la mediana pasó de 112.411 a 379.203 primitivas dibujadas y de 31 a 60 llamadas de dibujo para profundidad de sombras al comparar los cuadros 2150–2639 antes del túnel con los 3340–3739 en la esfera. El tiempo mediano de GPU fue de 7,67 y 7,76 ms, respectivamente. Se comparan escenas distintas dentro de la misma partida. Con el perfilador activo hubo dos cuadros de conducción por encima del umbral, con un máximo de 43,06 ms. Esta pasada queda fuera de la tabla.

## Documentación del código

El archivo `Doxyfile` incluye el código de Ruta, las dependencias del módulo y los scripts de Python. Para regenerar la documentación desde la raíz del proyecto con Doxygen instalado, ejecutá `doxygen Doxyfile`. Si usás la copia portátil de esta máquina, el comando es `.\Saved\RutaTools\doxygen\doxygen.exe Doxyfile`.

Abrí `Saved/DocumentacionRuta/html/index.html` en el navegador. Los archivos generados y las herramientas portátiles quedan en `Saved` y se pueden regenerar o reinstalar por separado.
