---
title: "Capítulo 3. Capas ocultas: lo que nadie ve pero todo lo mueve"
subtitle: "El Cerebro de la Empresa — De las redes neuronales a las organizaciones que aprenden"
author: "Jeff y Manuel López Sheriff"
lang: es
---

# Capítulo 3. Capas ocultas: lo que nadie ve pero todo lo mueve

## La operaria que no estaba en el organigrama

Imagine una planta pequeña, de esas que hay por cientos en cualquier zona industrial de Colombia. Tiene un gerente, un jefe de planta, cuatro operarios, un conductor, una contadora y un comercial. El organigrama cabe en media hoja y es impecable: cajitas, líneas rectas, cada quien sabe a quién le reporta.

Un lunes, una de las operarias renuncia. Se va a otra ciudad por razones familiares. Nadie se alarma: es una operaria más, el cargo se puede reemplazar y en dos semanas llega alguien nuevo con mejor hoja de vida.

Tres meses después, el gerente no entiende qué pasa. Los camiones salen tarde. El comercial promete fechas que la planta no cumple. El jefe de planta jura que el proceso es el mismo. Los indicadores dicen que la producción por turno no cambió mucho, pero los reclamos de clientes se duplicaron.

Cuando por fin alguien pregunta, la respuesta llega sola. La operaria que se fue era la persona a la que el conductor llamaba a las seis de la mañana para saber qué lote estaba listo. Era la que le decía al comercial, por WhatsApp, "no prometas el jueves, que el material viene húmedo". Era la que le explicaba al operario nuevo por qué la máquina se traba si uno la carga de un lado. Nada de eso estaba en su manual de funciones. Nada de eso aparecía en el organigrama.

Esa empresa no perdió a una operaria. Perdió una **capa oculta**.

> **Idea central del capítulo:** lo que hace inteligente a una empresa, como a una red neuronal, no está en sus entradas ni en sus resultados, sino en las capas intermedias que nadie ve: las conexiones informales, los criterios no escritos y los conceptos que el equipo inventa para entender su propio trabajo.

## Lo que el perceptrón no podía ver

En el capítulo anterior conocimos al perceptrón, la primera neurona artificial que aprendía de la experiencia. Frank Rosenblatt la presentó a finales de los años cincuenta y la prensa de la época se emocionó como hoy se emociona con cada nuevo modelo de lenguaje. La idea era bella: una neurona recibe señales, las pondera según su importancia, las suma, y si la suma pasa un umbral, "dispara". Cuando se equivoca, ajusta sus pesos. Con la experiencia, mejora.

Pero el perceptrón tenía un límite, y ese límite es el punto de partida de este capítulo.

En 1969, Marvin Minsky y Seymour Papert publicaron un libro titulado justamente *Perceptrons*. Era un análisis matemático riguroso, y entre sus resultados había uno que cualquier gerente entiende si se le cuenta bien: una sola neurona solo puede separar el mundo con **una línea recta**. Todo lo que esté de un lado es "sí"; todo lo que esté del otro lado es "no". Si el problema no se puede partir con una sola línea, el perceptrón no lo aprende, por mucho que se le entrene.

El ejemplo clásico se llama XOR, que en lenguaje de calle significa "o lo uno o lo otro, pero no los dos". Póngalo en términos de negocio:

Un cliente renueva su contrato si recibe **una** de dos atenciones: un descuento o una visita técnica. Si no recibe ninguna, se siente abandonado y se va. Pero si recibe las dos al mismo tiempo, desconfía: siente que lo están "comprando" porque algo anda mal. Tampoco renueva.

| Descuento | Visita técnica | ¿Renueva? |
|:---:|:---:|:---:|
| No | No | No |
| No | Sí | **Sí** |
| Sí | No | **Sí** |
| Sí | Sí | No |

Dibuje esos cuatro casos en un plano: los "sí" quedan en dos esquinas opuestas y los "no" en las otras dos. No hay manera de trazar una sola línea recta que deje los "sí" de un lado y los "no" del otro. El perceptrón, honestamente, se rinde. En el código que acompaña este capítulo lo puede ver usted mismo: después de miles de intentos, la neurona solitaria le asigna a los cuatro casos la misma probabilidad, 50 %. Es la forma matemática de decir "no tengo idea".

Vale la pena una precisión histórica, porque suele contarse mal. Minsky y Papert demostraron una limitación de las redes de **una sola capa**. Muchos leyeron el libro como si demostrara que las redes neuronales en general no servían, y el financiamiento para esa línea de investigación se enfrió durante años. Pero el libro no probaba eso. La solución ya se intuía: agregar neuronas en el medio. Lo que faltaba era una forma práctica de entrenarlas, y esa forma se popularizó en 1986, cuando David Rumelhart, Geoffrey Hinton y Ronald Williams publicaron en la revista *Nature* el artículo que difundió el algoritmo de retropropagación (*backpropagation*). Paul Werbos ya había descrito la idea en su tesis de 1974, pero pasó casi inadvertida. Le dedicaremos el Capítulo 6 completo.

Aquí lo que importa es la intuición: **cuando el mundo no se deja partir con una línea, hace falta una capa intermedia.**

## Qué es una capa oculta (sin ecuaciones)

Una red neuronal típica tiene tres tipos de capas:

- **Capa de entrada:** recibe los datos tal como llegan. En el ejemplo, "¿hubo descuento?" y "¿hubo visita?".
- **Capa de salida:** entrega la respuesta. "¿Renueva o no?".
- **Capa oculta:** está en el medio. Nadie le da datos directamente y nadie lee directamente lo que produce. Por eso se llama oculta.

Cuando entrenamos la red del ejemplo con solo dos neuronas en la capa oculta, ocurre algo que me sigue pareciendo asombroso. Sin que nadie se lo pida, una de las neuronas ocultas aprende a encenderse cuando el cliente "recibió las dos cosas". La otra aprende a encenderse cuando el cliente "no recibió nada". Son dos alarmas. La neurona de salida solo tiene que aprender una regla sencilla: "renueva si ninguna alarma está encendida". Con eso, la red acierta el 100 % de los casos.

Fíjese en lo que pasó. Nosotros nunca le dijimos a la red que existían los conceptos "sobreatendido" y "abandonado". Le dimos datos de entrada y resultados. **La red inventó sus propios conceptos intermedios** porque los necesitaba para resolver el problema. Y si usted corre el experimento con otra semilla aleatoria, es posible que la red invente conceptos distintos (por ejemplo, "recibió al menos una cosa" y "recibió las dos"), igual de útiles. No hay una sola forma correcta de organizar el conocimiento por dentro; hay muchas que funcionan.

Esta es la primera gran lección del capítulo, y vale para las empresas tanto como para las redes: **el valor no está en los datos que entran ni en los informes que salen. Está en las representaciones intermedias que el sistema construye para conectar unos con otros.**

En 1989, el matemático George Cybenko demostró una versión de lo que hoy se llama el **teorema de aproximación universal**: una red con una sola capa oculta, con suficientes neuronas, puede aproximar prácticamente cualquier relación continua entre entradas y salidas. No dice que sea fácil entrenarla, ni que la red vaya a encontrar esa aproximación sola, ni cuántas neuronas hacen falta. Pero dice algo poderoso: la capacidad de una red para entender el mundo depende, sobre todo, de lo que pase en sus capas intermedias.

## El organigrama es el esqueleto; la red informal es el sistema nervioso

Volvamos a la operaria que se fue.

En julio de 1993, David Krackhardt y Jeffrey Hanson publicaron en *Harvard Business Review* un artículo con un título que debería estar enmarcado en todas las gerencias: "Informal Networks: The Company Behind the Chart" ("Redes informales: la empresa detrás del organigrama"). Su metáfora, que parafraseo, es casi la de este libro: si la organización formal es el esqueleto de la empresa, la organización informal es su sistema nervioso central, la que determina cómo piensa, actúa y reacciona.

Krackhardt y Hanson propusieron algo muy práctico: **mapear** esa red informal con preguntas sencillas a los empleados. "¿Con quién habla todos los días sobre el trabajo?", "¿A quién acude cuando necesita un consejo?", "¿En quién confía para contarle un problema delicado?". Con las respuestas se dibujan tres redes distintas (de consejo, de confianza y de comunicación) que casi nunca coinciden con el organigrama.

Ahí aparecen las capas ocultas de carne y hueso:

- La persona a la que todos le preguntan, aunque no tenga cargo de jefe.
- El "puente" que conecta dos áreas que formalmente no se hablan.
- El veterano que sabe por qué el proceso se hace así y no de otra manera.
- El grupo que almuerza junto y resuelve en veinte minutos lo que en un comité tomaría tres reuniones.

Estas personas son, en el sentido más literal de la metáfora, neuronas ocultas. Reciben señales de muchas partes, las combinan, y producen algo que no es ni la entrada ni la salida, sino un **criterio intermedio**: "el material viene húmedo, no prometas el jueves". Ese criterio no está escrito en ninguna parte. Pero sin él, la empresa pierde la capacidad de resolver los problemas que no se pueden partir con una línea recta.

Y la mayoría de los problemas que importan no se pueden partir con una línea recta.

## Lo que sabemos y no sabemos decir

El filósofo y químico Michael Polanyi escribió en 1966, al comienzo de su libro *The Tacit Dimension*, una frase que se volvió famosa: "podemos saber más de lo que podemos decir". La llamó **conocimiento tácito**: el que tenemos en las manos, en el ojo, en el olfato, pero que no logramos poner por escrito. Es el conocimiento de la cocinera que sabe que la salsa está lista "por el color", del mecánico que reconoce la falla "por el sonido", del operario que sabe que el sustrato está bien "porque se siente así".

Las capas ocultas de una red neuronal tienen un parentesco curioso con el conocimiento tácito. La red sabe resolver el problema, pero si usted le pregunta "¿por qué?", lo único que puede mostrarle son miles de números: los pesos de sus conexiones. El conocimiento está ahí, funciona, pero no está en forma de frase. Por eso hoy existe todo un campo de investigación, la llamada IA explicable, dedicado a traducir esos números a algo que un humano entienda.

Aquí debo ser honesto con usted, como prometí desde el primer capítulo: **la analogía entre cerebro, red neuronal y empresa es una metáfora útil, no una prueba científica.** Una operaria no es una función sigmoide, y una red informal no se entrena con retropropagación. Pero la metáfora nos sirve porque señala algo que los gerentes solemos pasar por alto: en los tres sistemas, la inteligencia está en las conexiones intermedias, y esas conexiones son invisibles para quien solo mira entradas y salidas.

## Cuando el éxito vive en una zona, no en un "más es mejor"

Hay otra clase de problema donde las capas ocultas son indispensables, y aparece todos los días en procesos productivos. Lo llamo el problema de la **zona óptima**.

Muchos gerentes piensan en términos de "más es mejor" o "menos es mejor": más ventas, menos costos, más temperatura, menos tiempo. Ese razonamiento es exactamente una línea recta, y por eso funciona tan bien con un perceptrón y con una hoja de Excel. Pero los procesos biológicos, químicos y humanos rara vez funcionan así. Tienen ventanas: ni muy frío ni muy caliente, ni muy seco ni muy húmedo, ni muy poca presión ni demasiada.

En el código que acompaña este capítulo hay un experimento con datos **simulados** inspirados en una planta de larva de mosca soldado negra (BSF, por su sigla en inglés), el tipo de proceso que estamos poniendo en marcha en Ser Ecológicos. Inventé 400 lotes. Un lote sale "bueno" cuando la temperatura y la humedad del sustrato caen dentro de una ventana rectangular. Agregué un 5 % de ruido, porque el mundo real nunca obedece las reglas al pie de la letra. Insisto: la ventana es ilustrativa; no corresponde a ningún parámetro real de operación.

Los resultados, con lotes que el modelo no había visto durante el entrenamiento, fueron estos:

| Modelo | Exactitud | Lotes buenos que reconoce |
|---|:---:|:---:|
| "Siempre diga malo" (no pensar) | 83 % | 0 % |
| Perceptrón (una neurona) | 83 % | 0 % |
| Red con 6 neuronas ocultas | 94 % | 82 % |

Esta tabla tiene dos lecciones, y la segunda es tan importante como la primera.

![Datos simulados. Izquierda: el perceptrón no encuentra la zona. Derecha: la red con capa oculta dibuja una región que se parece a la ventana real (línea punteada), que nunca se le dio.](../capitulo_03_capas_ocultas/zona_optima.png)

**Primera lección:** el perceptrón no ve la zona. Lo mejor que puede hacer es decir "más calor es mejor" o "menos humedad es mejor", y como ninguna de esas reglas funciona, termina diciendo "malo" para todo. La red con capa oculta, en cambio, combina varias fronteras simples (cada neurona oculta traza una línea) y con ellas encierra una isla. La figura que genera el código lo muestra con claridad: el perceptrón pinta todo de gris; la red dibuja una mancha verde que se parece mucho a la ventana real, aunque nunca se la dijimos.

**Segunda lección:** mire la columna de exactitud. El perceptrón "acierta" el 83 % de las veces, igual que alguien que no piensa y responde siempre "malo". Si usted solo mira ese indicador, pensará que el perceptrón es un buen modelo. No lo es: no reconoce ni un solo lote bueno. La exactitud engaña cuando lo que usted busca es raro. Esto le va a pasar con indicadores de su empresa: un porcentaje alto puede esconder que el sistema no ve lo único que importa. Volveremos a este tema con todo rigor en el Capítulo 4, cuando hablemos de cómo observar bien.

Hay una tercera lección, más sutil, que guardo para el Capítulo 7. Si mira con atención la figura, verá que la red pintó una pequeña isla verde por fuera de la ventana real, cerca de los 38 °C. Ahí hay un par de lotes buenos "por casualidad" (el ruido que agregamos) y la red, entusiasta, decidió que esa también era una zona buena. Eso se llama **sobreajuste**: aprender de memoria las excepciones como si fueran reglas. Las empresas también lo hacen. Un cliente grande que llegó por casualidad se convierte en "nuestra estrategia de mercado". Lo veremos.

## Cuántas capas, cuántas neuronas: el arte del tamaño justo

Si las capas ocultas son tan útiles, ¿por qué no ponerle a la red mil neuronas, o cien capas?

Porque cada neurona adicional es capacidad, pero también costo y riesgo. Con muy pocas neuronas ocultas, la red no alcanza a representar el problema: es como una empresa que tiene tan poca gente en el medio que nadie conecta ventas con producción. Con demasiadas, la red memoriza el ruido, tarda más en aprender y se vuelve imposible de interpretar: es como una empresa con tantas capas de coordinación que la información se distorsiona en cada paso, igual que en el juego del teléfono roto.

Las redes modernas de aprendizaje profundo (*deep learning*) tienen muchas capas, y cada capa aprende conceptos un poco más abstractos que la anterior. En una red que reconoce imágenes, las primeras capas detectan bordes, las siguientes formas, las siguientes partes de objetos, y las últimas objetos completos. En una empresa ocurre algo parecido: el operario ve el dato crudo (la temperatura, el peso, el reclamo), el supervisor ve patrones (este turno siempre tiene más merma), el gerente ve tendencias (este cliente está perdiendo confianza) y la junta ve estrategia (este mercado está cambiando).

El problema es que en muchas empresas esa jerarquía de conceptos no existe. Los datos crudos suben sin procesar hasta la gerencia, o las decisiones bajan sin traducción hasta el operario. Faltan capas intermedias que transformen la información en algo útil para el siguiente nivel. O sobran capas que solo reenvían correos.

La pregunta para el gerente no es "¿cuántos niveles jerárquicos tengo?" sino **"¿qué transforma cada capa?"**. Una capa que no transforma nada, que solo pasa el dato de un lado a otro, no es una capa oculta: es un cable con salario.

## La fuerza de los lazos débiles

Hay un hallazgo de la sociología que conecta muy bien con las capas ocultas. En 1973, Mark Granovetter publicó en el *American Journal of Sociology* un artículo titulado "The Strength of Weak Ties" ("La fuerza de los lazos débiles"). Estudiando cómo la gente consigue empleo, encontró que la información nueva y útil llega con más frecuencia por conocidos lejanos que por amigos cercanos. La razón es sencilla: los amigos cercanos saben lo mismo que uno. Los conocidos lejanos se mueven en otros círculos y traen información que uno no tiene.

Trasladado a la empresa: los equipos muy cohesionados son excelentes para ejecutar, pero tienden a pensar igual. Las conexiones débiles entre áreas, entre empresas, entre sectores, son las que traen ideas nuevas. En una red neuronal, una neurona oculta que recibe señales de entradas muy distintas es la que puede detectar combinaciones que ninguna otra ve.

Las empresas que aprenden cuidan esos lazos débiles. Las que repiten errores los cortan por "eficiencia".

## Caso del ecosistema: el grupo como una red con capas ocultas

> **Nota para el lector:** en este libro uso como casos las empresas con las que trabajo. No son el tema del libro; son el laboratorio donde pongo a prueba las ideas. Donde falta un dato verificado, lo marco como pendiente en vez de inventarlo.

Cuando empecé a organizar el grupo de empresas con el que trabajo (Biosfera, CITS, Ser Ecológicos y SavIA), lo dibujé como cualquier empresario lo dibujaría: cuatro cajas, cada una con su objeto social, su NIT y sus responsables. Biosfera, una empresa de servicios públicos de aseo y aprovechamiento con sede en Acopi, Yumbo. Ser Ecológicos, que está montando la planta de larva de mosca soldado negra en El Tunal. CITS y SavIA, con sus propios frentes de trabajo [COMPLETAR: descripción breve de CITS y SavIA en una línea cada una, en palabras de Jeff].

Ese dibujo era el organigrama. Útil, necesario, pero ciego.

Lo que realmente mueve el grupo está en el medio, en conexiones que no aparecen en ningún certificado de Cámara de Comercio:

- **Los flujos de material.** Lo que para una empresa es un residuo puede ser la entrada de otra. [COMPLETAR: ejemplo concreto del flujo de residuos orgánicos entre Biosfera y la planta BSF, si Jeff autoriza mencionarlo y con qué cifras.]
- **Los flujos de conocimiento.** Lo que se aprende negociando con una entidad pública en un frente sirve para el siguiente trámite en otro. Ese aprendizaje no está en ningún manual; vive en unas pocas personas. [COMPLETAR: anécdota real de Jeff sobre un aprendizaje que pasó de una empresa a otra.]
- **Los lazos débiles.** Las relaciones con universidades, autoridades ambientales, gremios y otros empresarios son las conexiones que traen información nueva. [COMPLETAR: un ejemplo real de un lazo débil que cambió una decisión, sin nombrar acuerdos privados.]
- **Las personas-puente.** [COMPLETAR: ¿quién o qué rol cumple hoy la función de "neurona oculta" del grupo? ¿Qué pasaría si esa persona no estuviera? Jeff decide si se nombra o se describe solo el rol.]

La lección que saqué, y que le propongo a usted, es incómoda: **si su conocimiento crítico vive en dos o tres personas y nadie lo ha mapeado, su empresa no tiene un cerebro: tiene unas pocas neuronas heroicas.** Y las neuronas heroicas se cansan, se van o se enferman.

## Herramienta práctica: mapee su capa oculta en una semana

> **Caja de herramienta — para aplicar el lunes**
>
> **Objetivo:** descubrir quiénes y qué conexiones sostienen en realidad su empresa, antes de que una renuncia se lo enseñe a la mala.
>
> **Lunes — tres preguntas.** Pida a cada persona del equipo (de forma anónima si es posible) que responda por escrito:
> 1. ¿A quién acude cuando tiene una duda sobre su trabajo?
> 2. ¿A quién le avisa primero cuando algo sale mal?
> 3. ¿Quién sabe algo que, si se fuera mañana, nadie más sabría?
>
> **Martes — dibuje la red.** Ponga los nombres en una hoja y trace una flecha de quien pregunta hacia quien responde. No use el organigrama como guía; dibuje lo que dicen las respuestas. Si prefiere, use el script `03_red_informal.py` del repositorio: reemplace los datos ficticios por los suyos y calcule quién recibe más consultas y por quién pasan más rutas de información (la "intermediación").
>
> **Miércoles — compare.** Ponga la red al lado del organigrama. Marque con rojo a las personas con mucha intermediación y poco cargo formal. Esas son sus neuronas ocultas.
>
> **Jueves — riesgo.** Para cada neurona oculta, pregunte: ¿qué sabe esta persona que no está escrito? ¿Quién la reemplaza si se va mañana? ¿La estamos reconociendo y pagando de acuerdo con lo que realmente aporta?
>
> **Viernes — una acción por persona.** Elija una sola acción para cada neurona oculta: documentar un criterio clave, asignarle un aprendiz, reconocer formalmente su rol o abrir un canal para que su conocimiento llegue a más gente.
>
> **Regla de oro:** el mapa no es para vigilar a nadie. Es para proteger lo que la empresa sabe. Comuníquelo así o la gente responderá lo que cree que usted quiere oír.

## Código para el lector curioso

Este capítulo viene con tres pequeños programas en Python, escritos sin librerías especializadas para que cualquiera pueda leerlos línea por línea. Están en la carpeta `capitulo_03_capas_ocultas` del repositorio del libro.

1. **`01_xor_perceptron_vs_capa_oculta.py`** — el cliente que renueva con descuento o con visita, pero no con las dos. Muestra cómo el perceptrón se queda en 50 % y la red con dos neuronas ocultas llega al 100 %, e imprime lo que "pensó" cada neurona oculta.
2. **`02_zona_optima_proceso.py`** — la zona óptima de temperatura y humedad (datos simulados). Compara perceptrón y red con capa oculta, muestra por qué la exactitud engaña y genera la figura con la mancha verde.
3. **`03_red_informal.py`** — el mapa de la red informal con una encuesta ficticia. Calcula quién recibe más consultas y quién es el puente por el que pasa la información.

No necesita entender cada línea. Basta con correrlos, mirar los resultados y cambiar un número para ver qué pasa. Esa es, de hecho, la mejor manera de aprender cómo aprende una red.

## Autodiagnóstico: ¿conoce usted su capa oculta?

Responda sí o no. Sea honesto; nadie lo está mirando.

1. Si mañana renuncia la persona a la que más le consultan en mi empresa, sé exactamente quién es.
2. Ese conocimiento crítico está documentado, al menos en sus criterios principales.
3. Hay al menos una segunda persona que podría asumir esa función en menos de un mes.
4. Sé qué conexiones informales entre áreas hacen que las cosas funcionen, y las protejo.
5. Cada nivel de mi organización transforma la información (no solo la reenvía).
6. Tengo al menos tres "lazos débiles" activos (personas o instituciones fuera de mi sector) que me traen información nueva.
7. Cuando mido el desempeño, reviso si mis indicadores ven lo que importa o solo dan un porcentaje alto.
8. Entiendo en qué parte de mi proceso el éxito vive en una "zona" y no en un "más es mejor".
9. Reconozco (con dinero, con títulos o con tiempo) a las personas que cumplen funciones de puente.
10. He comparado al menos una vez mi organigrama con la red real de consultas.

**Lectura:** 8 a 10 "sí": su empresa tiene una capa oculta sana y visible. 5 a 7: tiene conocimiento valioso en riesgo; empiece por la herramienta práctica. 0 a 4: su empresa depende de neuronas heroicas que quizás usted no conoce. Haga el mapa esta semana.

## En una página

- **Una sola neurona solo traza una línea recta.** Muchos problemas de negocio ("una cosa o la otra, pero no las dos", "ni mucho ni poco") no se resuelven con una línea. Minsky y Papert mostraron en 1969 esa limitación del perceptrón de una capa.
- **Las capas ocultas inventan conceptos intermedios.** Nadie se los enseña: la red los construye porque los necesita. Así resolvió el problema del cliente y encontró la zona óptima del proceso.
- **En la empresa, la capa oculta es la red informal:** las personas-puente, el conocimiento tácito, los criterios no escritos. El organigrama es el esqueleto; la red informal es el sistema nervioso (Krackhardt y Hanson, 1993).
- **Mida lo que importa, no lo que da un número alto.** Un modelo que dice "malo" para todo puede tener 83 % de exactitud y no servir para nada.
- **Mapee su capa oculta antes de que una renuncia se la revele.** Tres preguntas, una semana, una acción por cada neurona oculta.

## Puente al siguiente capítulo

Una red con capas ocultas puede aprender casi cualquier cosa. Pero solo aprende de lo que recibe por sus entradas. Si los datos llegan mal medidos, sesgados o incompletos, la mejor capa oculta del mundo construirá conceptos equivocados con total seguridad. Lo mismo le pasa a una empresa: el equipo más brillante toma malas decisiones si observa mal.

En el próximo capítulo hablaremos de los **sentidos** del cerebro empresarial: cómo observar un proceso con rigor, desde los muestreos y las cartas de control que inventó Walter Shewhart hace un siglo, hasta las ideas de Deming, Juran y Montgomery. Veremos por qué el control estadístico de procesos no es una reliquia de fábrica, sino la base sobre la que se construye cualquier inteligencia artificial que valga la pena.

---

## Notas y fuentes

1. Minsky, M. y Papert, S. (1969). *Perceptrons: An Introduction to Computational Geometry*. MIT Press. Sobre la lectura exagerada de sus resultados, véase el resumen histórico en: University of Waterloo, CS486/686, notas "History of neural networks": https://cs.uwaterloo.ca/~a23gao/cs486686_f18/slides/lec21_history_neural_networks_typednotes.pdf
2. Rumelhart, D. E., Hinton, G. E. y Williams, R. J. (1986). "Learning representations by back-propagating errors". *Nature*, 323, 533–536. https://link.springer.com/article/10.1038/323533a0
3. Werbos, P. (1974). *Beyond Regression: New Tools for Prediction and Analysis in the Behavioral Sciences*. Tesis doctoral, Harvard University.
4. Cybenko, G. (1989). "Approximation by superpositions of a sigmoidal function". *Mathematics of Control, Signals and Systems*, 2(4), 303–314.
5. Krackhardt, D. y Hanson, J. R. (1993). "Informal Networks: The Company Behind the Chart". *Harvard Business Review*, julio-agosto 1993. https://hbr.org/1993/07/informal-networks-the-company-behind-the-chart (la metáfora esqueleto/sistema nervioso se parafrasea, no se cita textual).
6. Polanyi, M. (1966). *The Tacit Dimension*. Doubleday, p. 4. Véase también: https://infed.org/dir/michael-polanyi-and-tacit-knowledge/
7. Granovetter, M. S. (1973). "The Strength of Weak Ties". *American Journal of Sociology*, 78(6), 1360–1380.
8. Los datos de los experimentos del capítulo son **simulados** con fines didácticos. La escena inicial de la operaria es un caso ilustrativo compuesto, no un caso real identificable.
