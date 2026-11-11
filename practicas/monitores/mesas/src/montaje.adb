with Ada.Text_IO; use Ada.Text_IO;

package body Montaje is

   -----------------------------
   --    Objeto protegido     --
   -----------------------------
   protected body Fabrica is

   -----------------------
   --     ENTRIES       --
   -----------------------
   entry Producir_Pata (Id : Positive)
      when fin_jornada
           or (not fin_jornada and num_patas < MAX)
   is 
   begin
      if fin_jornada then
         return;
      end if;

      num_patas := num_patas + 1;

      Put_Line ("[-]  " & Integer'Image(Id) & 
                  " fabrica una pata. Num. patas = " & Integer'Image(num_patas));
   end Producir_Pata;


   entry Producir_Tablero (Id : Positive)
      when fin_jornada
           or (not fin_jornada and num_tableros < MAX)
   is
   begin
      if fin_jornada then
         return;
      end if;

      num_tableros := num_tableros + 1;
      Put_Line ("[+]  " & Integer'Image(Id) & 
                " fabrica un tablero. Num. tableros = " & Integer'Image(num_tableros));
   end Producir_Tablero;


   entry Montar_Mesa (Id : Positive)
         when fin_jornada
           or (not fin_jornada
               and num_mesas < objetivo_mesas
               and num_patas >= 4
               and num_tableros >= 1)
      is
      begin
         if fin_jornada then
            return;
         end if;

         num_patas    := num_patas - 4;
         num_tableros := num_tableros - 1;
         num_mesas    := num_mesas + 1;

         Put_Line ("----- " & Integer'Image(Id) &
                   " monta una mesa. Num. mesas = " &
                   Integer'Image(num_mesas));

         -- si hemos llegado al objetivo, marcar fin de jornada
         if num_mesas = objetivo_mesas then
            Put_Line ("----- Hemos terminado la jornada. Se detienen las tareas");
            fin_jornada := True;
         end if;
      end Montar_Mesa;

   -----------------------
   --    PROCEDURE      --
   -----------------------
   procedure Fijar_Objetivo(N : Positive) is
   begin
      objetivo_mesas := N;
   end Fijar_Objetivo;

   -----------------------
   --    FUNCTIONS      --
   -----------------------

   function Jornada_Terminada return Boolean is
   begin
      return fin_jornada;
   end Jornada_Terminada;


   end Fabrica;

   -----------------------------
   --         TASKS           --
   -----------------------------

   task body Fabricante_Patas is
   begin
      Put_Line ("[-]    " & Integer'Image(Id) & " fabricante patas.");
      loop
         exit when Fab.Jornada_Terminada;
         delay 0.2;
         Fab.Producir_Pata(Id); -- Pide al monitor que produzca una pata

      end loop;
      Put_Line ("[-]   " & Integer'Image(Id) & " acaba");
   end Fabricante_Patas;


   task body Fabricante_Tableros is
   begin
      Put_Line ("[+]    " & Integer'Image(Id) & " fabricante de tableros.");
      loop
         exit when Fab.Jornada_Terminada;
         delay 0.2;
         Fab.Producir_Tablero(Id); -- Pide al monitor que produzca un tblero
      end loop;
      Put_Line ("[+]   " & Integer'Image(Id) & " acaba");
   end Fabricante_Tableros;


   task body Montador_Mesas is
   begin
      Put_Line ("----- " & Integer'Image(Id) & " montando mesas.");
      loop
         exit when Fab.Jornada_Terminada;
         delay 0.2;
         Fab.Montar_Mesa(Id); 
      end loop;
      Put_Line ("----- " & Integer'Image(Id) & " acaba");
   end Montador_Mesas;

end Montaje;

