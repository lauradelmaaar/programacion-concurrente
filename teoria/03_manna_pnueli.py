# ================================================================
# Título: Simulación del algoritmo de Manna-Pnueli
# Autor: Laura del Mar
# Fecha: [30/09/2025]
# Descripción: Implementación del algoritmo de Manna-Pnueli para dos
# procesos (P y Q). Se utiliza un contador compartido (en_rc) para 
# detectar cuándo ambos procesos entran a la región crítica ya que
# el algoritmo no garantiza la exclusión mutua.
# ================================================================

import threading, time

# variables
want_p, want_q = 0, 0
en_rc = 0 # numero de procesos en la región critica 
conflict = False # indica si se ha detectado conflicto

def p():
    global want_p, want_q, en_rc, conflict
    while not conflict:
        # REGION NO CRITICA
        time.sleep(0.0003)

        # PREPROTOCOLO
        if want_q == -1: 
            want_p = -1 
        else:
            time.sleep(0.0006)  # retraso para forzar solapamiento con q
            want_p = 1

        while not conflict and (want_q == want_p): # busy waiting hasta que no haya conflicto
            time.sleep(0)

        # REGION CRITICA
        en_rc += 1
        if en_rc > 1 and not conflict:
            print("CONFLICTO: exclusión mutua incumplida (P y Q en RC a la vez).")
            conflict = True
        else:
            print("Entrada de P")
        time.sleep(0.0008)
        en_rc -= 1

        # POSTPROTOCOLO
        want_p = 0 # p libera su intención de entrar

def q():
    global want_p, want_q, en_rc, conflict
    while not conflict:
        # REGION NO CRITICA
        time.sleep(0.0003)

        # PREPROTOCOLO
        if want_p == -1:
            want_q = 1
        else:
            time.sleep(0.0001)  # q es ligeramente más rapido que p, por lo que escribe antes que p
            want_q = -1

        while not conflict and (want_p == -want_q):
            time.sleep(0)

        # REGION CRITICA
        en_rc += 1
        if en_rc > 1 and not conflict:
            print("CONFLICTO: exclusión mutua incumplida (P y Q en RC a la vez).")
            conflict = True
        else:
            print("Entrada de Q")
        time.sleep(0.0008)
        en_rc -= 1

        # POSTPROTOCOLO
        want_q = 0

# creacion e inicio de los hilos
t0 = threading.Thread(target=p)
t1 = threading.Thread(target=q)
t0.start(); t1.start()
t0.join(); t1.join()


# =====================================================================================
#                              CONCLUSIÓN MANNA-PNUELI
# =====================================================================================
# El algoritmo de Manna-Pnueli fue diseñado como alternativa a los primeros 
# intentos de sincronización, pero es funcional ya que el `if` del preprotocolo no es 
# atómico y produce una situación en la que ambos procesos evalúan condiciones 
# que son inconsistentes y terminan accediendo a la región crítica a la vez.
#
# La simulación muestra el conflicto cuando se imprime:
#   "CONFLICTO: exclusión mutua incumplida (P y Q en RC a la vez)."
#
# Con ello se demuestra que este algoritmo NO satisface la exclusión mutua 
# y por tanto no resuelve el problema de la sección crítica.
# =====================================================================================