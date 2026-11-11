# Programación Concurrente

Ejercicios y prácticas de la asignatura **Programación Concurrente** (curso 2025-2026): desde los primeros algoritmos de exclusión mutua con espera activa hasta semáforos, monitores en Ada y paso de mensajes con RabbitMQ en Go.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Ada](https://img.shields.io/badge/Ada-GNAT-02f88c)
![Go](https://img.shields.io/badge/Go-1.18+-00ADD8?logo=go&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-AMQP-FF6600?logo=rabbitmq&logoColor=white)

## Contenido

| Tema | Archivo | Lenguaje | Qué hace |
|---|---|---|---|
| Región crítica | [`teoria/01_region_critica_intentos.py`](teoria/01_region_critica_intentos.py) | Python | Los cuatro intentos clásicos de Dijkstra (variable `turn`, banderas `want`, *deadlock* y *livelock*), elegibles desde un menú |
| Algoritmo de Peterson | [`teoria/02_peterson.py`](teoria/02_peterson.py) | Python | Dos puertas de un parque sincronizadas con Peterson; registra la hora de cada entrada y calcula el tiempo medio entre entradas |
| Algoritmo de Manna-Pnueli | [`teoria/03_manna_pnueli.py`](teoria/03_manna_pnueli.py) | Python | Simulación que fuerza el solapamiento para **demostrar** que el algoritmo no garantiza la exclusión mutua |
| Semáforos | [`practicas/semaforos/roller_coaster.py`](practicas/semaforos/roller_coaster.py) | Python | Problema de la montaña rusa: vagón de 4 plazas, embarque, viaje y desembarque coordinados con semáforos y barreras |
| Monitores | [`practicas/monitores/mesas`](practicas/monitores/mesas) | Ada | Fábrica de mesas: fabricantes de patas y tableros y montadores sincronizados mediante un objeto protegido (monitor) |
| Canales / mensajes | [`practicas/canales/sushi`](practicas/canales/sushi) | Go + RabbitMQ | Restaurante de sushi: cocinero, clientes y encargado comunicados por colas y *exchanges fanout* |

## Estructura

```
.
├── teoria/                         # Exclusión mutua con espera activa
│   ├── 01_region_critica_intentos.py
│   ├── 02_peterson.py
│   └── 03_manna_pnueli.py
└── practicas/
    ├── semaforos/roller_coaster.py # Montaña rusa
    ├── monitores/mesas/            # Proyecto GNAT (mesas.gpr + src/)
    └── canales/sushi/              # Módulo Go + memoria.pdf
```

## Cómo ejecutarlo

### Python (teoría y semáforos)
Solo usan la biblioteca estándar (`threading`, `time`, `random`, `statistics`).

```bash
python teoria/01_region_critica_intentos.py     # menú para elegir el intento 1-4
python teoria/02_peterson.py
python teoria/03_manna_pnueli.py
python practicas/semaforos/roller_coaster.py
```

### Ada (monitores)
Requiere el compilador **GNAT** (incluido en Alire o en GNAT Community).

```bash
cd practicas/monitores/mesas
gprbuild -P mesas.gpr
./main
```

### Go + RabbitMQ (canales)
Requiere **Go 1.18+** y un servidor **RabbitMQ** en `localhost:5672` (usuario `guest`). La forma más rápida de tenerlo:

```bash
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

Cada archivo es un programa independiente; lánzalos en terminales distintas:

```bash
cd practicas/canales/sushi
go mod download
go run cocinero.go     # terminal 1
go run cliente.go      # terminal 2 (puedes abrir varios clientes)
go run encargado.go    # terminal 3: cierra el restaurante y limpia colas
```

La memoria de la práctica está en [`practicas/canales/sushi/memoria.pdf`](practicas/canales/sushi/memoria.pdf).

## Conceptos trabajados

- Región crítica, exclusión mutua, *deadlock*, *livelock* e inanición
- Espera activa (*busy waiting*) y sus limitaciones
- Semáforos generales y binarios, barreras de sincronización
- Monitores y objetos protegidos con *entries* y guardas (Ada)
- Paso de mensajes asíncrono: colas, *exchanges fanout* y cierre ordenado (AMQP)

## Autora

**Laura del Mar** — proyecto académico.
