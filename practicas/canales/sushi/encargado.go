//---------------------------------------------------------------------------------
//  Título: Encargado 
//  Autor: Laura del Mar
//  Fecha:  10/12/2025
//  Descripción general:
//  - Este proceso simula el cierre ordenado del restaurante
//  - Declara y publica un mensaje en el exchange fanout ex_expulsar para notificar a clientes y cocinero
//  - Introduce una pausa para asegurar que todos los procesos hayan recibido y gestionado el mensaje de cierre
//  - Finalmente, elimina todas las colas y exchanges
//----------------------------------------------------------------------------------

package main

import (
	"context"
	"fmt"
	"log"
	"time"

	amqp "github.com/rabbitmq/amqp091-go"
)

const urlRabbit = "amqp://guest:guest@localhost:5672/"

func failOnError(err error, msg string) {
	if err != nil {
		log.Panicf("%s: %s", msg, err)
	}
}

func main() {
	conn, err := amqp.Dial(urlRabbit)
	failOnError(err, "Error conexion") 
	defer conn.Close()

	ch, err := conn.Channel()
	failOnError(err, "Error canal")
	defer ch.Close()

	// necesario por si el encargado se ejecuta antes de que un cliente lo haya hecho
	err = ch.ExchangeDeclare("ex_expulsar", "fanout", true, false, false, false, nil)
	failOnError(err, "Error declarando expulsar")

	fmt.Println("ENCARGADO: El restaurante cierra. ¡FUERA TODOS!")

	// manda la señal de expulsión. El routing key es vacio porque como es fanout no hace falta
	ch.PublishWithContext(context.Background(), "ex_expulsar", "", false, false, amqp.Publishing{
		ContentType: "text/plain", Body: []byte("FUERA"), 
	})

	// esperamos 2s para que clientes y cocinero reciban el mensaje y cierren 
	fmt.Println("ENCARGADO: Esperando a que desalojen...")
	time.Sleep(2 * time.Second)

	// borrar todo para limpiar el sistema, obliga a salir a los procesos que estuvieran bloqueados
	fmt.Println("ENCARGADO: Borrando colas y exchanges...")
	ch.QueueDelete("q_sushi", false, false, false)
	ch.QueueDelete("q_plato_vacio", false, false, false)
	ch.ExchangeDelete("ex_plato_listo", false, false)
	ch.ExchangeDelete("ex_expulsar", false, false)

	fmt.Println("ENCARGADO: Limpieza terminada. Local cerrado.")
}