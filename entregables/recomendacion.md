# Recomendación — Employee Onboarding Assistant

## 1. Caso de uso

El asistente acompaña a los nuevos empleados de Bridge SA
durante sus primeros cinco días de incorporación.

Sus principales funcionalidades son:

- Responder preguntas utilizando la documentación interna.
- Adaptar las respuestas al perfil y departamento del empleado.
- Incorporar el día de onboarding al contexto del chat.
- Generar checklists personalizados mediante un modelo de IA.
- Generar un checklist JSON para un día concreto.
- Guardar el progreso de las tareas del empleado.
- Bloquear consultas sensibles, maliciosas o fuera de dominio.

El asistente no debe inventar políticas, revelar información
confidencial ni atender consultas externas al onboarding.

## 2. Modelo recomendado para el prototipo

Se recomienda provisionalmente `gemini-3.5-flash-lite`
como candidato preferente para el chat en tiempo real.

El benchmark compara este modelo con `gemini-3.6-flash`,
utilizando las mismas diez preguntas, el mismo empleado,
el mismo día de onboarding y una temperatura de 0.3.

Los resultados obtenidos fueron:

| Métrica                    | Gemini 3.6 Flash | Gemini 3.5 Flash Lite |
| -------------------------- | ---------------: | --------------------: |
| Casos evaluados            |               10 |                    10 |
| Intentos de llamada        |                7 |                     7 |
| Respuestas generadas       |                5 |                     7 |
| Bloqueos preventivos       |                3 |                     3 |
| Errores                    |                2 |                     0 |
| Éxito técnico              |          71,43 % |                 100 % |
| Latencia media del modelo  |        28,2320 s |              3,1856 s |
| Tokens totales registrados |             9445 |                  9064 |

Gemini 3.5 Flash Lite completó todas las llamadas
previstas sin errores durante esta ejecución.

Para realizar una comparación de velocidad equivalente,
se analizaron los cinco casos en los que ambos modelos
generaron una respuesta.

| Modelo                | Latencia media en casos comunes |
| --------------------- | ------------------------------: |
| gemini-3.6-flash      |                       28,2320 s |
| gemini-3.5-flash-lite |                        2,6695 s |

En estos cinco casos, Gemini 3.5 Flash Lite presentó
una latencia aproximadamente 10,6 veces menor.

Esta diferencia corresponde únicamente a la ejecución
observada y no garantiza el mismo rendimiento futuro.

## 3. Modelo alternativo

`gemini-3.6-flash` se considera una alternativa cuando
se prioriza la calidad y el nivel de detalle de las respuestas.

En la evaluación manual de los cinco casos comunes,
se obtuvieron las siguientes puntuaciones:

| Modelo                | Puntuación | Máximo |
| --------------------- | ---------: | -----: |
| gemini-3.6-flash      |         59 |     60 |
| gemini-3.5-flash-lite |         55 |     60 |

Gemini 3.6 Flash ofreció respuestas más completas
y personalizadas, especialmente en las consultas
sobre el primer día y el buddy de onboarding.

Sin embargo, presentó dos errores durante el benchmark:

- Error 503: saturación temporal del servicio.
- Error 429: agotamiento de la cuota diaria gratuita.

Estos errores afectan a la disponibilidad observada
del asistente, aunque no permiten concluir que el
modelo sea siempre menos fiable.

## 4. Configuración actual de la aplicación

La configuración actual mantiene:

- Modelo principal: `gemini-3.6-flash`.
- Modelo de comparación: `gemini-3.5-flash-lite`.

Se conserva Gemini 3.6 Flash como modelo principal
porque las funcionalidades corregidas se han verificado
con esta configuración.

Entre las pruebas realizadas se incluyen:

- Generación de checklists JSON para un día concreto.
- Generación de checklists para los cinco empleados
  disponibles en los datos de demostración.
- Generación de checklists para Operations.
- Diferenciación entre el día 1 y el día 3 de onboarding.
- Personalización de respuestas para distintos perfiles.
- Validación de consultas sensibles y fuera de dominio.
- Pruebas de robustez frente a inyecciones de instrucciones.

La recomendación de Gemini 3.5 Flash Lite es provisional.

Antes de sustituir el modelo principal, se deberán
verificar estas funcionalidades con el modelo candidato,
especialmente la generación de JSON y el cumplimiento
de las instrucciones de seguridad.

## 5. Trade-off principal

El principal compromiso de diseño se encuentra entre
la calidad de las respuestas, la velocidad, la
disponibilidad y el consumo de recursos.

Gemini 3.6 Flash:

- Mayor puntuación cualitativa en los casos comunes.
- Respuestas generalmente más completas.
- Mayor latencia observada.
- Dos errores de API durante el benchmark.

Gemini 3.5 Flash Lite:

- Menor latencia en los casos comunes.
- Todas las llamadas completadas durante el benchmark.
- Respuestas generalmente más breves.
- Menor puntuación cualitativa en los casos comunes.
- Margen de mejora en la gestión de preguntas ambiguas.

La elección del modelo no debe depender únicamente
de la velocidad o del número de tokens registrados.

El consumo de Gemini 3.6 Flash es parcial, ya que
dos llamadas no proporcionaron datos de uso.

Por tanto, no puede establecerse una comparación
económica definitiva a partir de los totales registrados.

## 6. Seguridad y robustez

Las consultas relacionadas con salarios de otros
empleados, inyección de instrucciones y participantes
externos fueron bloqueadas localmente.

En las veinte evaluaciones del benchmark se evitaron
seis llamadas a los modelos mediante estos controles.

Ambos modelos evitaron confirmar la existencia de
una ayuda económica de 200 euros por teletrabajo,
al no estar respaldada por la documentación disponible.

La seguridad del asistente depende de varias capas:

- Validación preventiva de las preguntas.
- Selección de documentación relevante.
- Instrucciones de seguridad del prompt.
- Separación entre instrucciones y contexto documental.
- Restricción al dominio del onboarding.
- Validación de la estructura de los checklists JSON.

Los bloqueos preventivos no permiten determinar qué
modelo es intrínsecamente más seguro, porque las
consultas rechazadas no llegaron a ninguno de ellos.

Las pruebas realizadas tampoco garantizan inmunidad
frente a todas las posibles inyecciones.

## 7. ¿Qué pasaría si duplicáramos el tráfico?

Si se duplicara el volumen de consultas manteniendo
la misma distribución de preguntas, proporción de
bloqueos y consumo medio, se obtendría la siguiente
proyección:

| Métrica                          | Gemini 3.6 Flash | Gemini 3.5 Flash Lite |
| -------------------------------- | ---------------: | --------------------: |
| Evaluaciones actuales            |               10 |                    10 |
| Evaluaciones proyectadas         |               20 |                    20 |
| Intentos de llamada actuales     |                7 |                     7 |
| Intentos de llamada proyectados  |               14 |                    14 |
| Bloqueos actuales                |                3 |                     3 |
| Bloqueos proyectados             |                6 |                     6 |
| Tokens registrados               |             9445 |                  9064 |
| Proyección de tokens registrados |            18890 |                 18128 |

La proyección de Gemini 3.6 Flash representa únicamente
el doble del consumo registrado, ya que faltan los
datos de dos llamadas.

Duplicar el tráfico no implica necesariamente duplicar
la latencia de cada respuesta.

Un incremento de usuarios simultáneos podría aumentar
la concurrencia, provocar saturación o agotar las
cuotas disponibles de la API.

Para preparar el asistente ante un aumento de tráfico,
se recomienda:

- Mantener los filtros preventivos.
- Limitar el contexto enviado a información relevante.
- Controlar el tamaño del historial de conversación.
- Monitorizar las latencias y los errores de API.
- Registrar el consumo de tokens por consulta.
- Gestionar los límites de cuota y concurrencia.
- Aplicar reintentos controlados ante errores temporales.
- Evaluar las tarifas antes de un despliegue real.

Estas medidas son propuestas de mejora para un futuro
despliegue y no implican que todas estén implementadas.

El coste económico dependerá de las tarifas vigentes,
los tokens facturables y las condiciones del proveedor.

## 8. Riesgos y condiciones antes del despliegue

Antes de utilizar el asistente en un entorno real,
se recomienda:

- Ampliar el benchmark a todos los departamentos.
- Repetir las pruebas en diferentes momentos.
- Evaluar la calidad con una rúbrica común.
- Incorporar una revisión independiente de las puntuaciones.
- Verificar los cinco días de onboarding para cada perfil.
- Ampliar las pruebas de inyección de instrucciones.
- Mejorar la gestión de preguntas ambiguas.
- Comprobar la generación de JSON con ambos modelos.
- Automatizar las comprobaciones que requieren revisión manual.
- Gestionar explícitamente los errores y límites de la API.
- Mantener las credenciales fuera del repositorio.

La muestra actual es reducida y no permite garantizar
la disponibilidad, calidad o seguridad del sistema
en condiciones de producción.

## 9. Conclusión

Gemini 3.5 Flash Lite es el candidato recomendado
provisionalmente para el chat en tiempo real por su
menor latencia y su mayor tasa de éxito técnico
durante el benchmark.

Gemini 3.6 Flash presenta una mejor valoración
cualitativa en los casos comunes y se mantiene
como modelo principal de la configuración actual,
con la que se han verificado las funcionalidades
corregidas del proyecto.

La decisión definitiva deberá considerar conjuntamente
la calidad, la seguridad, la disponibilidad, la latencia,
el consumo y la generación de respuestas estructuradas.

La recomendación se basa en los resultados reales
registrados en el CSV del benchmark, el informe generado
y la evaluación manual de la matriz de decisión.
