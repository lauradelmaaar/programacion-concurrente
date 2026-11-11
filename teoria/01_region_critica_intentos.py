# ================================================================
# Título: 4 Intentos de solución al problema de la Región Crítica
# Autor: Laura del Mar
# Fecha: [23/09/2025]
# Descripción: Implementación de los intentos 1, 2, 3 y 4 para la
# sección crítica.
# ================================================================

import threading, time, random

# =========================
# Intento 1: variable turn
# =========================

turn = random.choice([1, 2])  # empieza con un turno al azar para cumplir con el requisito de solución simétrica de Dijkstra
wantp = False
wantq = False
counter = 0
awaitp = False
awaitq = False
p_cede = False
q_cede = False

def intento1():
    
    def p():
        global turn, counter
        while True:
            
            # REGIÓN NO CRÍTICA
            time.sleep(0.5)
            
            # PREPROTOCOLO, espera hasta que turno sea de p
            while turn != 1: # AWAIT: p solo puede entrar si turn == 1
                pass  # busy-wait
            
            # REGIÓN CRÍTICA
            print("[+] P ENTRA A LA REGIÓN CRÍTICA")
            counter += 1
            time.sleep(0.1)  # simula trabajo en RC
            print("[!] El contador vale: ", counter)
            print("[+] P SALE")
            
            # POSTPROTOCOLO
            turn = 2 # cede  el turno a q1

    def q():
        global turn, counter
        while True:
            
            # REGIÓN NO CRÍTICA
            time.sleep(8)
            
            # PREPROTOCOLO, espera hasta que turno sea de q
            while turn != 2: # AWAIT: q solo puede entrar si turn == 2
                pass # busy-wait 
               
            # REGIÓN CRÍTICA
            print("[-] Q ENTRA A LA REGIÓN CRÍTICA")
            counter += 1
            time.sleep(0.1)
            print("[!] El contador vale: ", counter) 
            print("[-] Q SALE ")
            
            # POSTPROTOCOLO
            turn = 1 # cede el turno a p

    tp = threading.Thread(target=p)        
    tq = threading.Thread(target=q)       
    tp.start(); tq.start()
    
    
# =====================================================================================
#                              CONCLUSIÓN INTENTO 1
# =====================================================================================
# - Garantiza alternancia y exclusión mutua.
# - Problema: La RC está libre, P quiere entrar pero es el turno de Q.
#   Como Q está ocupado nadie entra a la RC a pesar de estar libre y P querer entrar
# - Resultado: recurso desaprovechado, se rompe entrada inmediata
# =====================================================================================


# =========================
# Intento 2: wantp, wantq
# =========================

def intento2():

    def p():
        global wantp, wantq, counter
        while True:
        
            # REGIÓN NO CRÍTICA
            time.sleep(0.002) # time.sleep corto  para favorecer la aparición de condicion de carrera

            # PREPROTOCOLO
            while wantq:
                time.sleep(0) # sugiere al SO cambiar de hilo (para favorecer que ambos entren al mismo tiempo en la RC)

            # pequeñas pausas para aumentar el intercambio de procesos
            time.sleep(random.uniform(0, 0.001)) # pausa aleatoria y muy corta para que P llegue un poco antes o un poco después que Q
            wantp = True # P marca su intención de entrar en la región crítica.
            time.sleep(0)                 
            time.sleep(random.uniform(0, 0.001)) # pausa aleatoria corta después de poner la bandera

            # REGIÓN CRÍTICA
            # [!] Problema del 2º intento: Si ambas banderas están en True, P y Q pueden entrar a la vez.
            if wantp:
                if wantp and wantq: # si ambas banderas estan con valor True hay solapamiento
                    print("[!] SOLAPAMIENTO: P y Q señalizados a la vez")
                    break
                counter += 1 
                print("P entra e incrementa a:", counter)
                time.sleep(0.001) 

            # POSTPROTOCOLO
            wantp = False # P anula su intencinó de entrar
                
    # Función muy similar (pero inversa) a la funcion del hilo P
    def q():
        global wantq, wantp, counter
        while True:
            # REGIÓN NO CRÍTICA
            time.sleep(0.002)

            # PREPROTOCOLO
            while wantp:
                time.sleep(0)            

            time.sleep(random.uniform(0, 0.001))
            wantq = True                 
            time.sleep(0)                 
            time.sleep(random.uniform(0, 0.001))

            # REGIÓN CRÍTICA
            if wantq:
                if wantp and wantq:
                    print(" [!] SOLAPAMIENTO: P y Q señalizados a la vez")
                    break
                counter += 1
                print("Q entra e incrementa a:", counter)
                time.sleep(0.001)

            # POSTPROTOCOLO
            wantq = False
            

    tp = threading.Thread(target=p)
    tq = threading.Thread(target=q)
    tp.start(); tq.start()
    
# =====================================================================================
#                              CONCLUSIÓN INTENTO 2
# =====================================================================================
# - Este intento usa banderas (wantp / wantq) para indicar la intención de entrar.
# - Sí permite que un proceso entre si el otro no ha mostrado interés.
# - Problema: si ambos leen "el otro no quiere" casi al mismo tiempo,
#   los dos ponen su bandera en True y entran a la vez en la RC.
# - Resultado: se rompe la exclusión mutua, el recurso puede ser usado
#   simultáneamente por P y Q → algoritmo incorrecto.
# =====================================================================================    

# =========================
# Intento 3:  deadlock
# =========================

def intento3():
    
    def p():
        global wantp, wantq, counter, awaitp, awaitq
        
        while True:
            
            # PREPROTOCOLO
            wantp = True # decalra intención de entrar
            awaitp =  True
            
            while wantq:
                # si ambos quieren entrar y ambos están esperando se produce DEADLOCK
                if awaitq and wantp and wantq:
                    print("[!] DEADLOCK detectado por P")
                    return
                time.sleep(0) # favorece cambio de proceso
            awaitp = False # P sale de la espera
                
            # REGIÓN CRÍTICA
            # solo entra P si Q ya no quiere entrar.
            counter += 1
            print("[+] P entra e incrementa a:", counter)
            
            # POSTPROTOCOLO
            wantp = False # P libera la sección crítica
    
    def q():
        global wantp, wantq, counter, awaitp, awaitq
        
        while True:
            
            # PREPROTOCOLO
            wantq = True # decalra intención de entrar
            awaitq =  True # Q está en la espera
            
            while wantp:
                if awaitp and wantq and wantp:
                    print("[!] DEADLOCK detectado por Q")
                    return
                time.sleep(0)
                
                
            awaitq = False # Q sale de la espera
                
            # REGIÓN CRÍTICA
            if wantq:
                counter += 1
                print("[+] Q entra e incrementa a:", counter)
            
            # POSTPROTOCOLO
            wantq = False
                
    tp = threading.Thread(target=p)
    tq = threading.Thread(target=q)
    tp.start(); tq.start()        
            
# =====================================================================================
#                              CONCLUSIÓN INTENTO 3
# =====================================================================================
# - En este intento se asegura la exclusión mutua: nunca entran P y Q a la vez en la RC.
# - El problema aparece si los dos procesos levantan su bandera casi a la vez.
#   En ese caso, ambos se quedan esperando a que el otro libere y ninguno progresa.
# - Resultado: se produce interbloqueo (deadlock). La sección crítica está libre,
#   pero ningún proceso consigue entrar.
# =====================================================================================


# =========================
# Intento 3:  livelock
# =========================

def intento4():
    def p():
        global wantp, wantq, counter, p_cede, q_cede
        while True:
            time.sleep(random.uniform(0, 0.01))
            # PREPROTOCOLO
            wantp = True
            # Mientras Q quiera entrar, P cede y vuelve a intentar
            while wantq:
                p_cede = True
                if q_cede and wantp and wantq:
                    print("[!] LIVELOCK detectado: P y Q ceden a la vez")
                    return  # <- NO entres en la RC tras detectar

                wantp = False           # P cede
                time.sleep(random.uniform(0, 0.001))
                wantp = True            # vuelve a intentar
            p_cede = False

            # REGIÓN CRÍTICA
            counter += 1
            print("[+] P entra e incrementa a:", counter)

            # POSTPROTOCOLO
            wantp = False

    def q():
        global wantp, wantq, counter, p_cede, q_cede
        while True:
            time.sleep(random.uniform(0, 0.01))
            wantq = True
            while wantp:
                q_cede = True
                if p_cede and wantp and wantq:
                    print("[!] LIVELOCK detectado: P y Q ceden a la vez")
                    return

                wantq = False
                time.sleep(random.uniform(0, 0.001))
                wantq = True
            q_cede = False

            # REGIÓN CRÍTICA
            counter += 1
            print("[+] Q entra e incrementa a:", counter)

            wantq = False

    tp = threading.Thread(target=p)
    tq = threading.Thread(target=q)
    tp.start(); tq.start()
    
    
# =====================================================================================
#                              CONCLUSIÓN INTENTO 4
# =====================================================================================
# - Este intento mejora al anterior porque introduce la idea de ceder cuando detecta
#   que el otro proceso también quiere entrar, evitando asi el deadlock
# - Se sigue cumpliendo la exclusión mutua, nunca entran P y Q a la vez en la RC.
# - Problema: ahora puede producirse un nuevo fallo, el livelock. Los dos procesos
#   ceden y reintentan al mismo tiempo sin que ninguno consiga llegar a la región
#   crítica aunque estén activos
# - Resultado: no hay deadlock  pero aparece el livelock en el que ambos procesos
#   están vivos pero el sistema no avanza
# =====================================================================================

    
# =================
# Menú principal
# =================
def main():
    print("=============================  Menú  =============================")
    print("\n1. Primer intento (turn)")
    print("2. Segundo intento (banderas)")
    print("3. Tercer intento (deadlock)")
    print("4. Cuarto intento (livelock)")
    print("\n[!] PARA DETENER LA EJECUCIÓN EN CUALQUIER MOMENTO PULSAR CTRL + C")

    opcion = input("\nElige una opción (1-4): ")

    if opcion == "1":
        intento1()
    elif opcion == "2":
        intento2()
    elif opcion == "3":
        intento3()
    elif opcion == "4":
        intento4()
    else:
        print("Opción no válida.")

if __name__ == "__main__":
    main()
