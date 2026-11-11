-------------------------------------------------------------------
--  Especificación del paquete Montaje
--
--  Contiene:
--  - El objeto protegido Fabrica (el monitor) que guarda el estado
--    compartido: número de patas, tableros y mesas
--  - Las entries para producir patas, tableros y montar mesas.
--  - Una operación para fijar el objetivo de mesas y otra para
--    consultar si ha terminado la jornada.
--
--  Cada mesa requiere:
--  - 4 patas
--  - 1 tablero
-------------------------------------------------------------------
package Montaje is

   MAX : constant Natural := 5;

   --------------------------
   --        Monitor       --
   --------------------------
   protected type Fabrica is
      -------------------------------------
      -- Entries, Procedure and Function --
      -------------------------------------
      entry Producir_Pata(Id : Positive); -- un fabricante de patas pide producir una unidad
      entry Producir_Tablero(Id : Positive);
      entry Montar_Mesa(Id : Positive);
      procedure Fijar_Objetivo(N : Positive); -- fija el número de mesas objetivo para la jornada
      function Jornada_Terminada return Boolean; -- devuelve True si ya se han montado todas las mesas objetivo

   private
      -----------------------
      --    VARIABLES      --
      -----------------------
      num_patas       : Natural := 0;
      num_tableros    : Natural := 0;
      num_mesas       : Natural := 0;
      objetivo_mesas  : Natural := 0;
      fin_jornada     : Boolean := False;
   end Fabrica;

   -- Tareas
   task type Fabricante_Patas (Id : Positive; Fab : access Fabrica);
   task type Fabricante_Tableros (Id : Positive; Fab : access Fabrica);
   task type Montador_Mesas (Id : Positive; Fab : access Fabrica);
   
end Montaje;


