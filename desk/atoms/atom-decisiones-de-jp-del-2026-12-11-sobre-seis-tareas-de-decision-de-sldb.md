---
sldb:
  by: agent
  at: '2026-12-11T22:59:16Z'
  authority: generated
  via: create_document
id: atom-decisiones-de-jp-del-2026-12-11-sobre-seis-tareas-de-decision-de-sldb
title: Decisiones de JP del 2026-12-11 sobre seis tareas de decisión de sldb
five_wh_one_plus: what
tags:
- system:sldb
provenance: JP aprobó las recomendaciones de la revisión del desk (sala/2026-12-11-revision-desks/revision.md),
  2026-12-11
pointers: []
---

# Decisiones de JP del 2026-12-11 sobre seis tareas de decisión de sldb

## Answer

1) Entre stores solo se referencia por alias:Modelo/nombre; sldb no resuelve rutas que caen dentro de un store enlazado. 2) El hook que impide editar a mano los archivos trackeados vive en sldb y lo instala sldb stores init. 3) Cuando desaparece un símbolo de Python, su documento queda marcado como perdido y no se destrackea. 4) De las dos SpecDoc queda la integrada en sldb; la local de docs/models.py se borra o hereda de ella. 5) El AST intermedio entre marcador y campo quedó resuelto: el AST es recursivo y cada modelo declara su profundidad. 6) Quedan superadas la decisión 6 (paquete propio para el store), la pregunta de qué vistas H1-H8 de deskops expresa una ViewDoc (el board ya es una ViewDoc) y el merge driver que se instala solo (lo reemplazó el aviso merge-driver-missing de stores check).
