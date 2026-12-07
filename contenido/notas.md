---
titulo: Las notas
resumen: La segunda capa guarda la información privada y la del propio equipo, con un índice que se lee al empezar.
---
La segunda capa está formada por notas cortas, una por tema, con **un índice que el agente lee al empezar** y que le dice de qué trata cada una. El resto de las notas se abre solo cuando hace falta.

Aquí va la información privada y la del propio equipo: los servidores que hay, las particularidades de cada herramienta o el lugar donde están las credenciales. Las contraseñas no se escriben nunca en una nota.

## Las tareas pendientes

Algunos trabajos quedan a medias o dependen de una fecha. Para cada uno se escribe un archivo breve con los datos necesarios para retomarlo, y un programa comprueba al abrir cada sesión si toca recordar alguno:

- **Si la tarea es de la persona**, el agente se la recuerda una vez al día como mucho.
- **Si es trabajo del agente**, la hace sin preguntar y solo cuenta el resultado.

Cuando la tarea termina, el archivo se borra y el aviso desaparece.
