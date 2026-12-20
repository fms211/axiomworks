![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Español** · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

AxiomWorks ayuda a redactar en Codex instrucciones que los lectores puedan seguir y los revisores puedan contrastar con el código fuente, las especificaciones del equipo y los objetivos didácticos. Sirve para documentar software, hardware, prácticas de robótica, API y SDK.

Esta versión de desarrollo se ejecuta desde el directorio local `axiomworks`. Para los ejemplos sin conexión basta con Python 3.11 o posterior y su biblioteca estándar. Puedes probarlos sin cuenta ni credenciales.

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## Prueba desde el repositorio

Ejecuta estos comandos en la raíz del repositorio. El ejemplo usa un SDK ficticio para sensores.

```sh
python tools/aw.py doctor
python tools/aw.py plan "Revisar la primera lectura de la guía de inicio del SDK" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` comprueba el entorno. `plan` genera en local un plan de trabajo para un capítulo. Entrega el plan y los materiales a Codex para iniciar la tarea. Tras ejecutar `demo`, abre `output/demo/review.html` para revisar el ejemplo. `verify` ejecuta las comprobaciones del repositorio.

`demo` siempre lee el [informe de Kestrel](examples/review.json). Selecciona un problema, añade una nota y pulsa **Exportar decisiones** (导出决策) para guardar un archivo JSON.

![Panel de revisión sin conexión en chino](assets/review.png)

**Ejemplos locales** · [Ensayo de frecuencia](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [Componentes bilingües](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [Guía de mantenimiento](CONTRIBUTING.md)

## Elige un escenario

| Escenario | Ejemplo de solicitud para una nueva tarea en Codex |
| --- | --- |
| **S1** Crear desde cero | `$axiomworks Diseña una práctica a partir de la ficha del sensor simulado. Incluye una lectura esperada y un ejercicio sobre un fallo de conexión.` |
| **S2** Ampliar una familia de productos | `$axiomworks Compara las dos revisiones de la placa didáctica. Agrupa los pasos comunes e indica el adaptador que requiere la revisión B.` |
| **S3** Mejorar material existente | `$axiomworks Contrasta la guía de inicio con el código del SDK. Modifica solo la sección de la primera lectura y justifica cada corrección.` |

Para revisar un ejemplo del SDK, usa `$sdk-documentation-expert Comprueba las rutas de importación y el tipo de retorno en la versión indicada del código. Señala qué pasos quedan por probar.`

| Opción | Valores |
| --- | --- |
| Colaboración | **I** creación conjunta · **II** revisión por etapas · **III** autonomía dentro del alcance acordado |
| Investigación | **A** según la necesidad · **B** fuentes representativas · **C** estudio en profundidad |
| Evidencia técnica | **T1** documentos · **T2** código fuente · **T3** entregables y validaciones autorizadas |
| Redacción | **W1** dar formato · **W2** pulir el texto · **W3** ampliar detalles · **W4** reestructurar · **W5** investigar y desarrollar desde cero |
| Recursos visuales | **V1** anotaciones · **V2** planos técnicos · **V3** animación · **V4** interacción · **V5** simulación |

## Cómo se reparte el trabajo

La habilidad principal `$axiomworks` (CORE) selecciona entre 18 habilidades especializadas en seis grupos. Hay 16 funciones, con A00 a cargo de la coordinación y A01-A15 como especialistas. A14 prueba las instrucciones desde la perspectiva del lector y A15 se encarga de la revisión final. El entorno de ejecución determina cuántas funciones trabajan en paralelo.

| Grupo | Resultado habitual |
| --- | --- |
| A · Investigación | Relación de fuentes, versiones y afirmaciones que respaldan |
| B · Ingeniería | Firmas de funciones, interfaces y restricciones de hardware comprobadas |
| C · Redacción y enseñanza | Procedimientos, ejercicios y resultados esperados |
| D · Diagramas e interfaces | Diagramas anotados o una explicación interactiva |
| E · Calidad | Registro de la prueba de lectura y puntos que requieren otra comprobación |
| F · Conocimiento, entrega e informes | Archivos aprobados, resumen de cambios y ficha para la base de conocimiento |

## Instala en Codex

### Prueba en un entorno aislado

Comprueba las rutas propuestas, instala en un directorio aparte y revisa el estado.

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

Al completar la instalación individual, el estado debe mostrar ambos grupos con cero conflictos.

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

Prueba las siguientes operaciones por separado. La restauración requiere una versión anterior disponible. Si la versión y el contenido coinciden, repetir `upgrade` no crea otro punto de restauración.

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### Instalación personal

Al omitir `--home`, el instalador utiliza el directorio personal del usuario actual. Por defecto, coloca 19 habilidades en `~/.agents/skills/` y 15 funciones especializadas en `~/.codex/agents/`. Revisa el plan antes de instalar.

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### Instalación como complemento local

Elige un único método de instalación de las habilidades. En una versión de Codex CLI compatible con complementos, registra el [catálogo local](.agents/plugins/marketplace.json), instala el complemento y añade las funciones por separado.

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

Si instalaste las habilidades por separado, usa `$axiomworks` o `$sdk-documentation-expert`. Para el complemento, busca **AxiomWorks** en el selector o usa `$axiomworks:axiomworks` o `$axiomworks:sdk-documentation-expert`.

## Inicia tu primera tarea

Abre una nueva tarea en Codex. Indica las rutas de entrada, la versión del producto, el público, los cambios permitidos y un resultado comprobable. El ejemplo usa la habilidad instalada por separado.

> $axiomworks Compara las dos versiones de examples/mica/request.md. Explica por qué una lectura es diez veces mayor que la otra y dame un comando para comprobar la corrección.

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## Aceptación y archivo

1. Pide a A14 que siga las instrucciones desde un entorno limpio. Registra el entorno, el resultado esperado, el observado y las pruebas que lo respaldan.
2. A15 revisa los conflictos entre versiones y los problemas pendientes. Tras corregirlos, repite los ejemplos afectados y ejecuta `python tools/aw.py verify`. El ensayo sin conexión utiliza datos de muestra. Documenta aparte las pruebas con equipos reales.
3. Archiva los documentos aprobados, las fuentes, el registro de pruebas y la versión. SiYuan es opcional. La persona responsable habilita el acceso, confirma el destino y los permisos y vuelve a leer la entrada guardada para comprobarla. La escritura y la publicación requieren autorización.

## Actualizar, restaurar y desinstalar

Comprueba `status` antes de hacer cambios. Para actualizar, abre el directorio de la versión deseada, revisa `plan` y ejecuta `upgrade`. Usa `rollback` para recuperar una versión anterior o `uninstall` para desinstalar. Ejecuta solo el comando que necesites.

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

Después de cada cambio, comprueba `status` y abre una nueva tarea en Codex. Para actualizar el complemento, actualiza el origen local en Codex y vuelve a instalarlo. Para quitarlo, ejecuta `codex plugin remove axiomworks@axiomworks-local`. Añade `--only agents` al gestionar las funciones que instalaste por separado.
