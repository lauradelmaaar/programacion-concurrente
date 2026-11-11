# ================================================================
# Título: Simulación de entradas en un parque
# Autor: Laura del Mar
# Fecha: [29/09/2025]
# Descripción: Implementación del algoritmo de Peterson para 
# sincronizar dos procesos (Puerta 0 y Puerta 1) que representan
# dos entradas de un parque. Cada vez que alguien entra por una 
# puerta se registra la hora exacta. Se contabilizan 10 entradas 
# por cada puerta (20 en total) y se calcula el tiempo medio entre 
# entradas de cada una
# ================================================================

import threading, time, random
from statistics import mean

# variables 
last = 0  # variable de turno
want_0, want_1 = False, False # banderas de intención de entrar
counter_0, counter_1, total_counter = 0, 0, 0 # contadores de entradas
tiempos_0, tiempos_1 = [], []   # guarda las horas de cada entrada por cada puerta

def Puerta_0():
    
    global want_0, want_1, last, counter_0, total_counter
    
    while counter_0 < 10: # cada puerta hace 10 entradas
        # REGIÓN NO CRÍTICA
        time.sleep(random.uniform(0, 5)) # simulacion de espera aleatoria antes de entrar
        
        # PREPROTOCOLO
        want_0 = True # marca su intencion de entrar
        last = 1 # cede el turno a lapuerta 1
        while want_1==True and last==1: # busy waiting (espera mientras la otra puerta quiera y sea su turno)
            time.sleep(0) 
        
        # REGIÓN CRÍTICA
        counter_0+=1 
        total_counter+=1
        t = time.time() # registro del momento exacto de la entrada, usado luego para calcular promedios.
        tiempos_0.append(t)
        ms = int((t - int(t)) * 1000)  # milisengundos
        print(f"Puerta 0: entrada {counter_0} a las {time.strftime('%H:%M:%S', time.localtime(t))}:{ms:03d}")
        
        # POSTPROTOCOLO
        want_0=False # anula su intención de entrar

def Puerta_1():
    
    global want_0, want_1, last, counter_1, total_counter
    
    while counter_1 < 10:
        # REGIÓN NO CRÍTICA
        time.sleep(random.uniform(0, 5))
        
        # PREPROTOCOLO
        want_1 = True 
        last = 0 
        while want_0==True and last==0:
            time.sleep(0)
        
        # REGIÓN CRÍTICA
        counter_1+=1
        total_counter+=1
        t = time.time()
        tiempos_1.append(t)
        ms = int((t - int(t)) * 1000)
        print(f"Puerta 1: entrada {counter_1} a las {time.strftime('%H:%M:%S', time.localtime(t))}:{ms:03d}")
        
        # POSTPROTOCOLO
        want_1=False


# creación e inicio de los dos hilos (cada puerta es un hilo)
t0 = threading.Thread(target=Puerta_0)        
t1 = threading.Thread(target=Puerta_1)       
t0.start(); t1.start()
t0.join(); t1.join()


# funcion que calcula el tiempo medio entre entradas
def tiempo_medio(tiempos):
    if len(tiempos) < 2:
        return 0
    diferencias = []
    for i in range(1, len(tiempos)):
        diferencias.append(tiempos[i] - tiempos[i-1])
    return mean(diferencias)

print("\nEntradas totales:", total_counter)
print("\nTiempo medio entre entradas de la Puerta 0:", round(tiempo_medio(tiempos_0), 3), "segundos")
print("Tiempo medio entre entradas de la Puerta 1:", round(tiempo_medio(tiempos_1), 3), "segundos")

# comparacion de velocidad entre puertas
if tiempo_medio(tiempos_0) < tiempo_medio(tiempos_1):
    print("\nPuerta 0 ha sido más veloz.")
elif tiempo_medio(tiempos_1) < tiempo_medio(tiempos_0):
    print("\nPuerta 1 ha sido más veloz.")
else:
    print("\nAmbas puertas han tenido la misma velocidad media.") # bastante improbable que ocurra pero no imposible                    
        
        
# =====================================================================================
#                              CONCLUSIÓN PETERSON
# =====================================================================================
# El algoritmo de Peterson permite resolver el problema de la sección crítica entre 
# dos procesos (en este caso, las dos puertas). Con él se asegura que nunca se abran 
# a la vez (exclusión mutua), que si una puerta no quiere entrar la otra pueda hacerlo 
# sin quedar bloqueada (progreso), y que cuando ambas compiten se repartan el acceso 
# de forma justa sin esperar indefinidamente (espera limitada).
#
# En la práctica, el programa registra las horas de cada entrada y calcula el tiempo 
# medio entre accesos de cada puerta.
# De esta manera se obtiene una solución correcta, sin problemas de interbloqueo 
# (deadlock) ni de bloqueo activo (livelock)
# =====================================================================================