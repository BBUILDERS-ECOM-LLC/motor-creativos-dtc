# Método: Iteración (diagnóstico + multiplicación)

> Complemento de [02 — Clasificación] (que define *qué es* iterar) y hermano de [03 — Imitación]
> (que clona un ganador ajeno). Este doc define *cómo* se itera un anuncio **propio**.
>
> **Fuente:** "2026 Iteration Playbook" de EVOLVE (Spencer Pawliw, 20-jun-2026). Aquí está el
> método destilado y traducido al vocabulario del motor; los casos de ejemplo del deck son de
> clientes bajo NDA y **no** se reproducen.

---

## 1. La regla de ruteo (lo primero, y no es criterio: es data)

No se itera igual un anuncio que perdió que uno que rompió el mercado. **Antes de tocar nada hay
que saber en cuál de los 4 estados está**, y eso sale de la data de Meta Ads, no del ojo:

| Estado | Qué significa | Cómo se itera |
|---|---|---|
| **Loser** | No gastó o gastó sin resultado | **Diagnóstico.** Encontrar qué palanca está rota y arreglar ESA |
| **Spend Winner** | Atrae gasto (el algoritmo lo empuja) pero no convierte | **Diagnóstico**, sesgado a congruencia de funnel, urgencia y stakes |
| **KPI Winner** | Convierte pero no escala | **Diagnóstico**, sesgado a hook y claims |
| **Breakthrough** | Gana y sostiene el gasto | **Multiplicación.** NO se diagnostica: se replica por ejes |

**Consecuencia arquitectónica:** este ruteo depende de la Etapa 4 (Feedback). Sin la data que
etiqueta cada anuncio en uno de esos 4 estados, la iteración es adivinanza. Ver §5.

---

## 2. Las palancas de diagnóstico (Losers y Winners)

Cada palanca es un modo de falla concreto. En un bache de iteración se nombra la palanca por su
número y se cambia **solo esa**, para poder atribuir el resultado.

| # | Palanca | Falla típica |
|---|---|---|
| 1 | **Hook** | Es una opinión sin curiosidad. No hay yuxtaposición ni tensión que frene el scroll |
| 2 | **Sub-avatar del hook** | Interpela a un sub-avatar más chico que el disponible (jerga que solo entiende un nicho) |
| 3 | **Valence e intensidad** | Está en la zona emocional equivocada. Ver §2.1 |
| 4 | *(sin usar en el deck de ejemplos)* | — |
| 5 | **Empty claims** | Afirma directo en un mercado sofisticado ("logra X con nuestro producto"). El ganador lo afirma **indirecto**, vía autoridad |
| 6 | **Bridge** | El puente entre hook y oferta es opinión, o no existe: clips sueltos sin contexto. El ganador puentea con **hecho** o con relato |
| 7 | **Belief** | No hay autoridad que sostenga la creencia. El ganador introduce a alguien creíble aunque sea de refilón |
| 8 | **Oferta** | Se comunica de frente y vacía ("hasta 25% off"). El ganador insinúa y muestra **vulnerabilidad** ("aunque nos duela el margen") |
| 9 | **Urgencia** | Vende sin construir consecuencia. El ganador encadena **hecho → hecho** hasta que no actuar duele |
| 10 | **Stakes** | Lo que está en juego es bajo. Subir la apuesta (arrepentirse de una compra ≪ que te roben la tarjeta) |
| 11 | **Congruencia de funnel** | El ad promete un ángulo y la página entrega otro. **Es la palanca que más veces convierte un Spend Winner en Breakthrough** |
| 12 | **Misleading** | El ad atrae clics por algo que no es lo que vendés. Gasta y no convierte |
| 13 | **Fácil de replicar** | *(Time issue)* El ad es tan copiable que la competencia lo clona y te come el margen |
| 14 | **Diferenciación de producto** | *(Time issue)* Si el producto no es difícil de copiar, ningún ad sostiene el ganar en el tiempo |

**#13 y #14 no se arreglan en el ad.** Son las que deciden si un Breakthrough dura meses o
semanas. Van al informe, no al bache.

### 2.1 Zonas de valence (palanca #3)

La emoción se mueve en 4 zonas, de positiva a negativa. Un anuncio que no rinde muchas veces está
en la zona equivocada, no con el mensaje equivocado:

- **Zona 1** — positiva y suave (transformación, "casi listo")
- **Zona 4** — negativa e intensa (el problema crudo, el villano nombrado)

Mover de Zona 1 a Zona 4 (o al revés) es una iteración legítima y barata. Esto engancha directo con
el campo `valence` del bache (ver [01 — Bache]) y con el `trigger_emocional` por pieza.

---

## 3. Los ejes de multiplicación (Breakthroughs)

Con un Breakthrough **no se diagnostica: se ordeña.** El esqueleto (hook, claim, emoción, mecanismo,
prueba) se conserva y se rota **un solo eje** por variante:

| Eje | Qué cambia | Qué se conserva |
|---|---|---|
| **Formato** | Live action → claymation IA / Pixar IA / podcast / estático | Guion y hook idénticos |
| **Autoridad** | Quién lo dice (vecino → especialista; abuelo → técnico) | Guion y ángulo |
| **Creador** | Otra persona entrega el mismo hook, casi palabra por palabra | Todo lo demás |
| **Demografía** | Mismo estilo, creador de otro género/edad | Estructura y estilo |
| **Historia** | Mismo estilo narrativo ("post event debrief"), historia nueva | Formato y tono |
| **Nivel de conciencia** | Problem Aware → Unaware, o → Solution Aware | Mecanismo y prueba |
| **Deseo** | Se re-apunta a otro deseo masivo (p. ej. de salud a estatus) | Autoridad y formato |
| **Remake de hook** | Solo el hook, subiendo autoridad o yuxtaposición | Cuerpo entero |
| **Ejecución visual** | Misma idea, ejecución distinta | Ángulo y mensaje |

**El eje de Autoridad/Creador es el perspective-shift** que ya conocíamos: misma verdad, otro
narrador, otro circuito de confianza, misma venta.

**Regla de oro:** una variante = un eje. Si movés dos, perdés la atribución y ya no es iteración.

> **Excepción documentada:** un hook **solo visual, sin mensaje**, puede ganar cuando lo visual es
> lo bastante raro como para sostener la curiosidad sin explicación. Solo funciona si la imagen es
> genuinamente anómala; si es una escena legible, el relato con voz en off rinde más.

---

## 4. Cómo entra al motor

- El bache de iteración lleva `classification: "Iteration"` ([01 — Bache]).
- La `nota` de cada pieza **debe** nombrar la palanca (`#9 Urgencia`) o el eje (`Eje: Autoridad`)
  y el `ad_id` del anuncio de origen. Sin eso no hay atribución posible al leer el reporte.
- El resto del pipeline es idéntico: persist → export ClickUp → briefs → Drive
  ([08 — Entregable ClickUp], [04 — Brief]).
- El gate de compliance ([05]) aplica igual. Subir stakes y urgencia empuja hacia el léxico
  prohibido del Spine: es el error más fácil de cometer con este método.

---

## 5. Lo que falta para que esto corra solo

El ruteo de §1 necesita saber el estado real de cada anuncio, y eso hoy no lo produce ningún motor:
es la **Etapa 4 (Feedback)** del pipeline, declarada como hueco. Mientras no exista, el estado se
carga a mano desde la Growth Guide antes de generar el bache.
