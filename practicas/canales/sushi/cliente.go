// ---------------------------------------------------------------------------------
//  Título: Cliente 
//  Autor: Laura del Mar
//  Fecha:  10/12/2025
//
//  Descripción general:
//  - Simula la lógica de un cliente que consume piezas de sushi (mensajes de la cola q_sushi)
//  - El objetivo de piezas a comer se decide aleatoriamente al inicio (entre 5 y 15)
//  - Usa ch.Get para intentar coger sushi de forma no bloqueante
//  - Si el plato está vacío, se queda bloqueado esperando un aviso del cocinero (a traves de ex_plato_listo)
//  - Utiliza un timeout de 2 minutos para evitar esperas infinitas
//  - Se comunica con el cocinero cuando el plato de sushi se queda a cero (q_plato_vacio)
//  - Debe atender los avisos de expulsión del Encargado ex_expulsar
//
//  Notas:
//  - Usé una cola  temporal y para recibir los avisos asíncronos (expulsión y plato listo)
//  - El delay de 600ms simula el tiempo que tarda en comer cada pieza
//
// Suposiciones:
// - Si la conexion o el canal falla al intentar coger sushi ch.Get, asumí que el restaurante ha cerrado y el cliente debe salir.
// ----------------------------------------------------------------------------------

package main

import (
	"context"
	"fmt"
	"log"
	"math/rand"
	"time"

	amqp "github.com/rabbitmq/amqp091-go"
)

const urlRabbit = "amqp://guest:guest@localhost:5672/"

// función para gestión basica de errores
func failOnError(err error, msg string) {
	if err != nil {
		log.Panicf("%s: %s", msg, err)
	}
}

func main() {
	// inicializar la semilla para que la elección de piezas sea diferente cada vez que se ejecuta
	rand.Seed(time.Now().UnixNano())

	fmt.Println("CLIENTE: Hola, vengo a cenar.")
	// genera un nuemro aleatorio entre 5 y 15
	aComer := rand.Intn(11) + 5 
	fmt.Printf("Decisión tomada: Hoy tengo hambre de %d piezas.\n", aComer)

	conn, err := amqp.Dial(urlRabbit)
	failOnError(err, "Error conexion") 
	defer conn.Close() 

	ch, err := conn.Channel()
	failOnError(err, "Error canal")
	defer ch.Close()

	// ccola principal de sushi Durable=true por si el cocinero está antes
	ch.QueueDeclare("q_sushi", true, false, false, false, nil)
	
	// con auto-delete true se borra al cerrar la conexión.
	qPrivada, err := ch.QueueDeclare("", false, true, true, false, nil)
	failOnError(err, "Error cola privada")

	// enlaza al exchange de plato_listo, el fanout avisa a todos los clientes
	ch.ExchangeDeclare("ex_plato_listo", "fanout", true, false, false, false, nil)
	ch.QueueBind(qPrivada.Name, "", "ex_plato_listo", false, nil) 

	// enlaza al exchange de expulsar
	ch.ExchangeDeclare("ex_expulsar", "fanout", true, false, false, false, nil)
	ch.QueueBind(qPrivada.Name, "", "ex_expulsar", false, nil)

	// consumidor asincrono para recibir los avisos en la cola privada
	msgsAvisos, _ := ch.Consume(qPrivada.Name, "", true, false, false, false, nil)

	piezasComidas := 0
	// genera un canal que envía un valor después de 2 minutos
	finTimeout := time.After(2 * time.Minute)

	fmt.Printf("CLIENTE: Intentando comer %d piezas.\n", aComer)

	// Bucle principal para comer
	for piezasComidas < aComer {
		
		// primero revisamos si lo están echando. select con default para que no bloquee
		select {
		case msg := <-msgsAvisos:
			if string(msg.Exchange) == "ex_expulsar" {
				fmt.Println("CLIENTE: ¡El encargado nos echa! Adios.")
				return // salida forzada por el encargado
			}
		default:
		}

		// intenta coger sushi con get (no bloquea) y  auto-ack a true para no gestionar el ack
		msg, ok, err := ch.Get("q_sushi", true) 
		if err != nil {
			// si el canal da error al get, es porque la cola fue borrada
			fmt.Println("CLIENTE: El restaurante ha cerrado (Error conexión). Me voy.")
			return
		}

		if ok {
			// si hay sushi la come
			piezasComidas++
			fmt.Printf("(%d/%d) Ha comido: %s\n", piezasComidas, aComer, string(msg.Body))

			// Simulación de tiempo de masticación
			fmt.Print("Masticando ")
			for i := 0; i < 3; i++ {
				time.Sleep(600 * time.Millisecond)
				fmt.Print(".")
			}
			fmt.Println("")

			// comprueba  si esa era la última pieza
			if msg.MessageCount == 0 {
				fmt.Println("CLIENTE: Plato vacío. Avisando.")
				// avisa de que el plato está vacío
				ch.PublishWithContext(context.Background(), "", "q_plato_vacio", false, false, amqp.Publishing{
					ContentType: "text/plain", Body: []byte("VACIO"),
				})
			}
		} else {
			// no hay sushi por lo que entram en bucle de espera
			fmt.Println("CLIENTE: Plato vacío. Esperando...")
			esperando := true
			for esperando {
				// espera uno de los tres eventos: timeout, expulsión o plato listo
				select {
				case <-finTimeout:
					fmt.Println("CLIENTE: Timeout. Me voy.")
					return // salida por timeout
				case msg := <-msgsAvisos:
					tipo := string(msg.Exchange)
					if tipo == "ex_expulsar" {
						fmt.Println("CLIENTE: ¡El encargado nos echa!")
						return // salida por expulsión
					} else if tipo == "ex_plato_listo" {
						fmt.Println("CLIENTE: ¡Plato listo!")
						esperando = false // salir del bucle de espera para intentar coger sushi de nuevo
					}
				}
			}
		}
	}
	// objetivo alcanzado.
	fmt.Println("CLIENTE: Estoy lleno. Buenas noches.")
}