# =========================================================================================
# Título: Montaña rusa con semáforos
# Autor: Laura del Mar
# Fecha: [27/10/2025]
# Descripción: Simulación concurrente de un vagón con capacidad fija de 4 pasajeros que
# realiza tantos viajes completos como grupos de 4 haya entre N pasajeros.
# Suposiciones:
# - Se ha supuesto que llegan como maximo 20 pasajeros por ejecución
# - Vuelta solo cuando el vagón está lleno
# - Desembarque ordenado y señal al final
# - Pasajeros sobrantes bloqueados hasta el final
# Además se fuerza que el vagón no “arranque” antes de que todos saluden.
# =========================================================================================

import threading, time, random

class rollerCoaster:
    def __init__(self):
        self.capacidad = 4                      # capacidad fija del vagón
        self.N = random.randint(0, 20)           # número de pasajeros aleatorio
            
        self.viajes = self.N // self.capacidad   # número de veces que el vagón se llenará completamente
        self.asignados = 0                       # número de pasajeros que han sido aceptados para viajar
        
        self.sobran = self.N % self.capacidad    # pasajeros que no podrán viajar
        self.total_viajeros = self.viajes * self.capacidad
        print(f"En esta simulación hay {self.N} "f"{'pasajero' if self.N == 1 else 'pasajeros'}")
        print(f"Viajes: {self.viajes} | Viajeros: {self.total_viajeros} | Sobrantes: {self.sobran}")

        # Variables compartidas del ciclo actual
        self.subidos = 0                         # pasajeros que han subido en el viaje actual
        self.bajados = 0                         # pasajeros que han bajado en el viaje actual
        self.saludos = 0                         # pasajeros que han saludado
        self.pasajeros_vagon = []                # lista de los pasajeros del viaje actual

        # Semáforos de control
        self.mtx = threading.Lock()              # mutex general para proteger variables compartidas
        self.mtx_print = threading.Lock()        # mutex exclusivo para evitar que los prints se mezclen cuando varios hilos imprimen al mismo tiempo
        self.cnt_plazas = threading.Semaphore(0) # semaforo de recurso, empieza en 0 para mantener puertas bloqueadas hasta qye se
                                                 # generen todos los pasajeros y suban a la vez, se desbloquea en la funcion "abrir_puertas"

        # Barreras de sincronización
        self.bar_embarque = threading.Semaphore(0)     # barrera de sincronización que indica que el vagón está lleno. Bloquea al vagón hasta que se llenen todas las plazas
        self.bar_desembarque = threading.Semaphore(0)  # controla el momento exacto en que los pasajeros pueden comenzar a bajar bloqueando a los pasajeros hasta que termine el viaje
        self.bar_finViaje = threading.Semaphore(0)     # se utiliza en vagon para saber cuándo TODOS los pasajeros han bajado, el último en bajar avisa al vagón
        self.bar_sobrantes = threading.Semaphore(0)    # mantiene bloqueados a los pasajeros que NO van a viajar
        self.bar_saludados = threading.Semaphore(0)    # bloquea al vagón hasta que todos los pasajeros hayan llegado e impreso su saludo
        
        if self.N == 0: # si no llega ningun pasajero, no hay hilos que vayan a liberar bar_saludados
            self.bar_saludados.release()
            
        
        
        
    def abrir_puertas(self):
        print("El vagón inicia el embarque.")
        self.cnt_plazas.release(self.capacidad)    # libera 4 asientos
    
    #  sleep aleatorio para simular tiempos de acción   
    @staticmethod        
    def random_sleep(a=0.005, b=0.25):
        time.sleep(random.uniform(a, b))
            
    # -------------------------------------------------
    # HILO PASAJERO
    # -------------------------------------------------
    def pasajero(self, nombre):
        # REGIÓN NO CRÍTICA: saludo 
        print(f"\t - Hola, mi nombre es: {nombre}")
        self.random_sleep()
        
        # cuenta la cantidad de saludos para que el viaje no inicie hasta que todos saluden
        with self.mtx:
            self.saludos+=1
        if self.saludos==self.N: # cuando todos saludan avisa al vagon de que puede comenzar el viaje
            self.bar_saludados.release()
            
        # preselección para saber si es viajero o sobrante
        with self.mtx:
            if self.asignados < self.total_viajeros:
                self.asignados+=1
                viajare=True
            else:
                viajare=False
        # si NO viaja queda bloqueado hasta que el vagón termine todos los viajes
        if not viajare:
            self.bar_sobrantes.acquire()
            print(f"\t - {nombre}: Adiós. Volveré otro día")
            return
        
        # embarque
        self.cnt_plazas.acquire()       # espera a que haya plaza libre (vagón abrió puertas)
        self.random_sleep()
        
        with self.mtx:                  # mutex para exclusión mutua,  evitando que dos pasajeros suban a la vez
            self.subidos+=1
            self.pasajeros_vagon.append(nombre)
            print(f"\t{nombre} embarcando")
            # barrera de embarque: cuando sube el ultimo pasajero se libera el semáforo que esperaba el hilo del vagón
            if self.subidos==self.capacidad:
                self.bar_embarque.release() 
                
        # el pasajero espera a que el vagon autorice el desembarque      
        self.bar_desembarque.acquire()
        
        # prints agrupados para evitar que se intercalen entre hilos
        with self.mtx_print:
            print(f"\t{nombre} desembarcando")
            print(f"\t - {nombre}: Gracias, hasta pronto")
    
        # el ultimo en bajar avisa al vagon para cerrar el ciclo
        with self.mtx:
            self.bajados+=1
            if self.bajados==self.capacidad:
                self.bar_finViaje.release()

    # -------------------------------------------------
    # HILO VAGÓN
    # -------------------------------------------------
    def vagon(self):
        # caso N == 0 no hay pasajeros
        if self.N == 0:
            print("No ha llegado ningún pasajero. El vagón no realizará viajes.")
            return
        
        # caso 0 < N < capacidad, no se puede llenar, todos son sobrantes
        if self.N < self.capacidad:
            print(
                f"{'Ha llegado' if self.N == 1 else 'Han llegado'} {self.N} "
                f"{'pasajero' if self.N == 1 else 'pasajeros'} "
                f"y {'no es' if self.N == 1 else 'no son'} suficiente"
                f"{'' if self.N == 1 else 's'} para completar un vagón."
            )
            self.bar_sobrantes.release(self.N)  # libera a todos los sobrantes para que se despidan
            return
        
        self.bar_saludados.acquire() # espera a que TODOS los pasajeros hayan saludado antes de arrancar
        print("El vagón está en funcionamiento")
        for i in range(1, self.viajes +1):
            print(f"El vagón preparado para embarcar... (viaje {i}/{self.viajes})")
            self.abrir_puertas()            # PREPROTOCOLO DE EMBARQUE:libera 4 plazas
            self.bar_embarque.acquire()     # espera  a que el 4º pasajero de la señal de vagón lleno
            
            print(f"El vagón está en marcha. Vuelta {i} ........... ")
            self.random_sleep(3, 5)
            
            # POSTPROTOCOLO: autorizar desembarque de los 4
            print("El vagón ha terminado la vuelta, iniciando desembarque de los pasajeros")
            self.bar_desembarque.release(self.capacidad) # libera a todos los pasajeros
            
            self.bar_finViaje.acquire()  # espera la confirmacion de que ya han bajado los 4 pasajeros
            
            # reset de contadores del ciclo antes del siguiente embarque
            with self.mtx:
                self.subidos=0
                self.bajados=0
                self.pasajeros_vagon.clear()
                
            time.sleep(random.uniform(0.01, 0.05))
        
        # al terminar todos los viajes libera a los sobrantes
        print("El vagón ha terminado todos los viajes")
        if self.sobran > 0:
            print("Liberando sobrantes...")
            self.bar_sobrantes.release(self.sobran)


# -------------------------------------------------
# MAIN
# -------------------------------------------------        
if __name__ == "__main__":
    sync = rollerCoaster()

    nombres = [
        "Adrian", "Alex", "Alicia", "Carla", "Cesar", "Cristo",
        "Diego", "Fer", "Ivan", "Javi", "Jonay", "Laia", "Laura",
        "Manu", "Marta", "Moises", "Noe", "Paula", "Rafa", "Rene"
    ]
    random.shuffle(nombres)

    # hilos de pasajeros
    hilos_pasajeros = []
    for i in range(sync.N):
        nombre = nombres[i % len(nombres)]
        t = threading.Thread(target=sync.pasajero, args=(nombre,))
        hilos_pasajeros.append(t)

    # hilo del vagón
    hilo_vagon = threading.Thread(target=sync.vagon)

    for t in hilos_pasajeros:
        t.start()
    hilo_vagon.start()

    for t in hilos_pasajeros:
        t.join()
    hilo_vagon.join()

    print("\nSimulación finalizada")

# =====================================================================================
#                                      CONCLUSIÓN 
# =====================================================================================
# La sincronización se basa en:
# - cnt_plazas: controla cuántos pueden embarcar (recurso plaza). El vagón lo abre.
# - bar_embarque: el 4º pasajero avisa "vagón lleno" para iniciar la vuelta
# - bar_desembarque: el vagón autoriza a los 4 a bajar al terminar la vuelta
# - bar_finViaje: el último en bajar avisa al vagón para cerrar el ciclo y resetar
# - bar_saludados: asegura que todos los hilos pasajero han saludado antes de que el
#   vagón empiece su ciclo de viajes
# - bar_sobrantes: mantiene bloqueados a los no viajeros hasta el final 
#
# Con estos mecanismos se garantiza:
# - Exclusión de fases (no se viaja sin estar lleno, no se desembarca antes de tiempo).
# - Progreso ordenado: cada recorrido se realiza con 4 pasajeros
# - No interbloqueo: cada fase va liberando a la siguiente
# =====================================================================================        
        