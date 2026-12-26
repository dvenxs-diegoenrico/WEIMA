# Modelo hecho desde cero con las láminas técnicas

Medidas leídas de `brand/3d/referencias/`.

1. `forma.py malla.npz [piezas]`: cada pieza como sólido (unos 10 s para todo).
2. `quad.py malla.npz pieza n`: remalla en cuadros y deja `q_pieza.npz`.
3. `acaba.py modelo.blend 2048`: une piezas, abre UV y hornea color, relieve, rugosidad y sombra.
4. `ver.py modelo.blend prefijo`: comparación contra las fotos.
5. `filas.py modelo.blend`: coincidencia de silueta contra las fotos (`mide.py` confunde el gorro crema con el fondo y da de menos; `camara.py` ajusta la camara).
6. `entrega.py modelo.blend carpeta`: GLB, FBX y OBJ, y los vuelve a abrir para revisarlos.

132,462 cuadros en 10 piezas cerradas. Origen al centro de la base, alto 1.0. Sin esqueleto: solo pose de pie.
Colores: los HEX de la lámina son la base; azul, crema y negro de la ropa están ajustados para que con luz se vean como las fotos.

Proporción: la cabeza sigue la lámina de cuerpo completo (5 % menos profunda y oreja más angosta que en las fotos de cabeza, `KC` y `KO` en `forma.py`). Tenis leídos del SNEAKER DETAIL.
Los HEX de la lámina son el punto de partida; piel, azul, crema y negro están ajustados para que, con luz, midan como la foto.

## Gorro segun el angulo
De frente la lamina envuelve las orejas con el gorro; de espaldas las deja afuera. La capucha trae el deslizador `Espalda` (0 = frente, 1 = espalda), que `espalda.py` crea y mueve segun el angulo de camara en el giro y en las comparaciones. Va en GLB, FBX y .blend; OBJ no admite deslizadores y sale en la version de frente.

`dobla.py` cuenta caras dobladas despues de pasar a cuadros y `alisa.py` las corrige.

## Modular
Colecciones: `Weima` (Cabeza, Cara, OrejaD, OrejaI, Cuerpo) y `Ropa 01` (Capucha, Sudadera, Short, TenisD, TenisI). Otra ropa = otra coleccion sobre el mismo cuerpo. `desnudo.py` revisa el cuerpo sin ropa.
En el modelo de pie la ropa es maciza; en la version con esqueleto es hueca.

## Impresion
`imprime.py modelo.blend carpeta 200`: solido unico cerrado de 200 mm y piezas sueltas, en milimetros. Las piezas sueltas se enciman entre si: falta el corte, los pernos y el grosor de pared que pida la fabrica.

## Mezcla de cara
La cara es una mezcla del modelo del commit 59577c6 (nariz, puente entre los ojos, arco del gorro) y del hocico nuevo de 79a3093 (perfil, labio, nuca). Se regula en `hocico()` de `forma.py` con `mz`: 0 = anterior, 1 = nuevo. `lado.py` pone varios modelos lado a lado.

## Esqueleto (brazos abiertos)
- `POSE=A python3 forma.py wa.npz cuerpo sudadera shorts` genera brazos abiertos, manos con dedos y ropa hueca (6 u de holgura). Sin `POSE` sale la pose de la lamina.
- `esqueleto.py a.blend r.blend`: 52 huesos, maximo 4 influencias por punto, animaciones `Reposo`, `Camina` y `Gestos`. La ropa hereda los pesos del cuerpo: una prenda nueva puede usar la misma funcion `hereda`.
- `poses.py` fuerza ocho poses; `entrega_esq.py` exporta GLB y FBX, los reabre y compara la pose deformada.
- La cola (`COLA`) va levantada y ladeada: de frente no debe verse entre las piernas.
- Pendiente: al mover las orejas el gorro no las sigue; la boca no abre (no hay cavidad modelada).

## Gestos de la cara
Orden: `acaba.py a.blend` -> `gestos.py a.blend g.blend` -> `esqueleto.py g.blend r.blend`.
- 12 controles en el objeto Esqueleto (Propiedades del objeto > Propiedades personalizadas, de 0 a 1): `Parpadeo`, `Abre`, `Enojo`, `Pena` y `Sonrisa`, cada uno con `.I` y `.D`; `Puchero` y `Resopla`. Mueven a la vez piel, linea negra y `Parpados`. En GLB y FBX salen como deslizadores en cada malla.
- La mirada son los huesos `ojo.I` y `ojo.D`; probado hasta 18 grados de lado.
- `gestos_ver.py g.blend x.png`: catalogo. `prueba_cara.py r.blend carpeta`: compara los gestos punto por punto en GLB y FBX. El FBX pierde los deslizadores si la malla lleva Subdivision; `entrega_esq.py` la quita antes de exportar.

## Acabado
- `pule.py`: alisado de Taubin por pieza (no encoge) para suelas, bajos y mangas; `visera()` en `acaba.py` redondea la orilla del gorro.
- Los .blend llevan Subdivision solo al renderizar. `estudio.py` hace renders con tres luces y piso.

## Animacion (anima.py)
- `esqueleto.py` llama a `Ani`: `Camina` (28 cuadros), `Reposo` (144) y `Gestos` (168), a 24 por segundo, en ciclo cerrado.
- Pies con cinematica inversa: cada cuadro apoya el punto mas bajo real de la suela. Orejas y cola se simulan (resorte, gravedad, largo fijo) y se graban como claves; la oreja tiene tope hacia atras para no entrar al gorro.
- `Camina` va en su lugar: el piso debe correr 5.76 u por cuadro (de 1302 u de alto) para que no patine.
- `mide_anim.py r.blend`: patinaje, altura de suela, velocidad y cierre del ciclo. `filma2.py`: cuadros de una animacion.
- FBX: `bake_anim_simplify_factor=0`; con el valor de fabrica la pose se iba hasta 8 u.

## Gorro
- `gor.py q_capucha.npz x.png` ensena la malla final junto a la lamina en 20 s, con la misma cadena que `acaba.py`. Usarlo antes de hornear (13 a 17 min).
- El arco redondo de la frente depende de la cabeza (`acomoda` en `pule.py`), no solo del gorro.
- `cierra.py` tapa hoyos de la malla sin mover puntos. `quads.py` prueba semillas del remallado (variable `SEM`).
- `imprime.py` falla si algun STL sale vacio. El zip del commit fde739d traia el solido de 200 mm en 0 bytes.

## Orejas, craneo y cuerpo sin ropa
- La oreja es una hoja de piel (`_hoja`, `oreja_f` en `forma.py`): caras planas, canto redondo, ahuecada hacia la cabeza. No volver a la gota inflada.
- `craneo.py` da la cabeza sin gorro (clave `SinGorro`): nuca con volumen, craneo de Weimaraner (cuna visto de arriba, linea superior que baja al occipucio).
- `vestir.py esqueleto.blend salida.blend res conjunto`: `ropa02` (playera y pantalon de prueba) o `desnudo` (cuerpo propio en alta, con patas con dedos). La prenda hereda pesos del cuerpo.
- `desnudo2.py` + `estudio.py`: render del cuerpo sin ropa.

## Esqueleto para posar
- `controles.py r.blend salida.blend`: IK de pies y manos (`IK_piernas`, `IK_brazos` en el esqueleto; en 0 no cambia nada), hueso `antebrazo_giro` y mapa de nombres a humanoide estandar (`-mapa-mocap.json`). El angulo del polo se afina midiendo: prendido en reposo mueve 0.
- Acciones: Camina, Reposo, Gestos, Barbilla, Encoge, Ritmo, Sacude, Patina, y poses de un cuadro (`Pose T`, `Pose Parado`, ...). `hoja_poses.py` las ensena.
- En `Patina` las orejas no se simulan (la cabeza va muy girada); la cola si.
- `patineta.py`: tabla con grafico generado (azul gastado, WEIMA, estrellas). Sigue al hueso `patineta` y va oculta al render salvo en `Patina`.

## Materiales y luz
- `materiales.py`: acabado sobre las texturas horneadas, sin volver a hornear. Lo llaman `estudio.py`, `mg_render.py` y los scripts del metro.
- `estudio.py` con `LUZ=2` (por omision): principal calida lateral, relleno frio bajo, dos contras y cenital.

## Metro (carpeta metro/)
- `metro.py metro.blend`: anden completo, sin logos. `ensucia()` da el desgaste a cualquier material.
- Toma animada por capas: `metro_anim.py capa` (fondoA, fondoB, columna, tren, weima, baile, hojas) y `metro_compone.py` (paralaje, luz del tren, resplandor, grano, logotipo). `MODO=bucle` saca el ciclo de 72 cuadros que usa el sitio.
- La capa de Weima usa un plano liso que solo recibe sombra y render por region: 30 s por cuadro en vez de 110.
- Un comentario `#` a media linea corta el resto de la linea: paso dos veces.

## Tecnicas de render (revision con audita3d.py)

`python3 audita3d.py archivo.blend` dice cuales tiene cada archivo (`MEJORA=1` aplica antes el acabado de Weima).

| Tecnica | Donde vive |
| --- | --- |
| Ruido procedural | `materiales.mejora()` (rugosidad y microrelieve de piel, felpa y cuero); `metro.py` `ensucia()` (mugre, oxido, desgaste) |
| Mapa de normales | Relieve horneado por pieza (`*_relieve`) mas microrelieve encima |
| Oclusion ambiental | Horneada en el color y, ademas, nodo de oclusion en el render (`mejora()` y `metro_clase.py`) |
| Capa transparente (coat) | Ojos, nariz y tenis de Weima; patineta; piezas de marca; piso, acero pintado y madera del anden |
| Mapa de rugosidad | `Cara_rugosidad` horneada; el resto por ruido |
| Dispersion bajo la superficie | Piel, orejas y cuerpo; vinil de las piezas de marca |
| Reflejo en plano | Piso pulido y humedo del anden. El reflejo del tren y el de Weima se rinden como capas (`reflejo`, `wref`) y se suman al componer |
| Niebla volumetrica | Volumen `Neblina` del anden |
| Sombra suave con direccion | Luz principal de area chica mas el foco del charco |
| Causticas | Charco con ondas de geometria, foco marcado como luz de causticas y piso que las recibe. Con un charco tan bajo se notan poco |
| Borde fresnel | `mejora()` en piel y tela; acero del tren en `metro_clase.py` |
| Resplandor de lo emisivo | Tubos y ventanas emisivos; el resplandor se hace al componer (`metro_compone.py`) |
| Malla densa | Weima: 166 mil caras con subdivision en 12 piezas |
