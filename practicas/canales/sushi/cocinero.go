//---------------------------------------------------------------------------------
//  Título: Cocinero
//  Autor:  Laura del Mar
//  Fecha:  10/12/2025
//  Descripción general:
//  - Simula la lógica del cocinero que produce piezas de sushi
//  - Trabaja en ciclos preparando 10 piezas por tanda y publicándolas en la cola q_sushi
//  - Al terminar la tanda notifica a los clientes con un mensaje en el exchange fanout ex_plato_listo
//  - El cocinero se bloquea esperando recibir un mensaje de plato vacio del cliente ('q_plato_vacio') antes de empezar una nueva ronda
//  - El cocinero termina si falla la publicación o si el canal de consumo se cierra por el encargado 
//----------------------------------------------------------------------------------

package main

import (
	"time"
	"log"
	"context"
	"fmt"
	"math/rand"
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
	failOnError(err, "Error conexion RabbitMQ") 
	defer conn.Close()

	ch, err := conn.Channel()
	failOnError(err, "Error abriendo canal")
	defer ch.Close()

	//  cola principal de sushi 
	_, err = ch.QueueDeclare("q_sushi", true, false, false, false, nil)
	failOnError(err, "Error declarando q_sushi")

	// cola de aviso de plato vacío 
	qVacio, err := ch.QueueDeclare("q_plato_vacio", false, false, false, false, nil)
	failOnError(err, "Error declarando q_plato_vacio")

	// exchange de aviso 
	err = ch.ExchangeDeclare("ex_plato_listo", "fanout", true, false, false, false, nil)
	failOnError(err, "Error declarando exchange plato listo")

	// consumidor bloqueante para la cola de plato vacio
	msgsVacio, err := ch.Consume(qVacio.Name, "", true, false, false, false, nil)
	failOnError(err, "Error consumiendo q_plato_vacio")

	sushis := []string{"Niguiri Salmón", "Sashimi Atún", "Maki Cangrejo"}
	fmt.Println("COCINERO: Hola, comienza mi turno.")

	// bucle principal de trabajo
	for {
		fmt.Println("COCINERO: Preparando 10 nuevas piezas...")
		
		// producción de 10 piezas
		for i := 1; i <= 10; i++ {
			pieza := sushis[rand.Intn(len(sushis))]
			time.Sleep(300 * time.Millisecond) // simulación de tiempo de trabajo

			// Intentamos publicar la pieza en q_sushi
			err = ch.PublishWithContext(context.Background(), "", "q_sushi", false, false, amqp.Publishing{
				ContentType: "text/plain", Body: []byte(pieza),
			})

			// si la publicación falla significa que la cola ha sido borrada por el encargdao
			if err != nil {
				return 
			}

			timestamp := time.Now().Format("15:04:05")
			fmt.Printf("%s [x] Pone en el plato: %s\n", timestamp, pieza)
		}

		// ronda terminada y avisamos a los clientes
		fmt.Println("COCINERO: Plato lleno. Avisando.")
		err = ch.PublishWithContext(context.Background(), "ex_plato_listo", "", false, false, amqp.Publishing{
			ContentType: "text/plain", Body: []byte("COMED"),
		})
		// si el exchange es borrado por el encargafo la publicacion falla y sale
		if err != nil { return } 

		fmt.Println("COCINERO: Esperando plato vacío...")
		
		// espera la señal de que un cliente ha terminado y bloeua
		msg, ok := <-msgsVacio
		if !ok {
			// si es falso indica que el canal se ha cerradoporque el encargado borra q_plato_vacio
			return
		}
		
		_ = msg 
		fmt.Println("COCINERO: Plato vacío. A cocinar.")
	}
}