with Ada.Text_IO; use Ada.Text_IO;
with Ada.Numerics.Discrete_Random;
with Montaje;

---------------------------------------------------------------------------------
--  Título: Simulación de montaje de mesas con tareas
--  Autor:  Laura del Mar
--  Fecha:  19/11/2025
--
--  Descripción general:
--  - Se simulan varios fabricantes de patas, fabricantes de tableros
--    y montadores de mesas que trabajan a la vez a traves del monitor
--  - El nummero de tareas de cada tipo (patas, tableros, montadores)
--    y el numero de mesas objetivo se genera de forma aleatoria entre 1 y 5
--  - Cada mesa necesita 4 patas y 1 tablero. Cuando se llega al objetivo
--    de mesas, se marca fin de jornada y todas las tareas terminan
--
--  Notas:
--  - El objetivo de num de mesas a montar se genera una sola vez al inicio
--  - El monitor controla el stock y decide cuándo se puede montar
--  - Las tareas hacen un pequeño delay para simular tiempo de trabajo
--
-- Suposiciones:
-- - No estaba segura, pero he supuesto que el numero max de patas y de tableros 
--  que se genera de manera aleatoria es EL MISMO para ambos casos, por lo que 
--  comparten la variable MAX :) 
----------------------------------------------------------------------------------


procedure Main is
   subtype Rango is -- tipo entero limitado para los valores aleatorios (1..5)
      Positive range 1 .. 5; -- crea tipo Rango nums aleatorios 1-5

   package Rand is 
      new Ada.Numerics.Discrete_Random (Rango); -- paquete aleatorio especializaod en generar valores del tipo Rango
   
   Gen : Rand.Generator; -- variable generadora de numeros aleatorios
   
   -- variables para almacenar los nums aleatorios generados
   X : Rango; -- num aleatorio de fabricantes de patas
   Y : Rango; -- num aleatorio de fabricantes de tableros
   Z : Rango; -- num aleatorio de montadores de mesas
   W : Rango; -- num aleatorio de mesas objetivo

   Fab : aliased Montaje.Fabrica; -- instancia del monitor Fabrica, aliased es para poder pasar 'Access


begin 
   Rand.Reset(Gen); -- inicilizar el generador

   X := Rand.Random(Gen); -- genera valor random y lo almacena en var X
   Y := Rand.Random(Gen);
   Z := Rand.Random(Gen);
   W := Rand.Random(Gen);
   
   Put_Line("SIMULACIÓN DEL MONTAJE DE MESAS");
   Put_Line("En la simulación hay " & Rango'Image(X) & " fabricantes de patas.");
   Put_Line("En la simulación hay " & Rango'Image(Y) & " fabricantes de tableros.");
   Put_Line("En la simulación hay " & Rango'Image(Z) & " montadores de mesas.");
   Put_Line("Se tienen que fabricar " & Rango'Image(W) & " mesas.");
   New_Line;

   Fab.Fijar_Objetivo (W); -- le pasa al monitor el número de mesas fijandolo

   declare 

      -- punteros a las tareas,son necesarios para poder crear los arrays dinamiocs
      type Ptr_Fabricante_Patas is access Montaje.Fabricante_Patas;
      type Ptr_Fabricante_Tableros is access Montaje.Fabricante_Tableros;
      type Ptr_Montador_Mesas is access Montaje.Montador_Mesas;

      -- arrays de tareas según X, Y, Z
      Fab_Patas : array (1 .. X) of Ptr_Fabricante_Patas;
      Fab_Tableros : array (1 .. Y) of Ptr_Fabricante_Tableros;
      Monts : array (1 .. Z) of Ptr_Montador_Mesas;
   
   begin 
      -- crea alos fabricantes de patas
      for I in Fab_Patas'Range loop
         Fab_Patas(I) := new Montaje.Fabricante_Patas
           (Id  => I,   -- identificador del fabricante
            Fab => Fab'Access); -- referencia al monitor Fabrica
      end loop;

      -- crea a los fabricantes de tableros
      for I in Fab_Tableros'Range loop
         Fab_Tableros(I) := new Montaje.Fabricante_Tableros
           (Id  => I,
            Fab => Fab'Access);
      end loop;

      -- crea a los montadores de mesas
      for I in Monts'Range loop
         Monts(I) := new Montaje.Montador_Mesas
           (Id  => I,
            Fab => Fab'Access);
      end loop;

      null; -- no hace falta mas codigo aquí poruqe las tareas se ejecutan en paralelo
   end;


end Main;


