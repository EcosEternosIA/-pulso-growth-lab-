# PULSO Growth Lab | Documento de presentación

**Caso especulativo independiente de Growth Design, Creative Operations e IA aplicada.**

PULSO es un prototipo funcional que conecta diseño de anuncios, experimentación A/B, métricas de adquisición, adaptación de mensajes para Latinoamérica y revisión humana.

**La marca ORBE Business, el público objetivo, las campañas, los costos, los clientes y las conversiones son ficticios.** El motor de cálculo, la API local, la interfaz, el importador CSV, el registro de auditoría y las pruebas sí son software desarrollado para este proyecto.

## Problema

Un equipo creativo puede producir decenas de variantes sin comprender qué mensaje mejora las conversiones relevantes para el negocio. Se necesita comparar hipótesis, controlar la calidad del lead, detectar cuando CTR y CPA cuentan historias distintas y dejar documentado el aprendizaje.

## Solución

1. **Panel de adquisición:** inversión ilustrativa, CTR, CVR, CPA, funnel y tendencia diaria.
2. **Laboratorio A/B:** control y challenger, lift, estadísticas exploratorias y control de calidad.
3. **Creative Studio:** composiciones de anuncios, prompts con contexto y restricciones, revisión manual.
4. **Localización:** mensajes ES-MX, ES-CO y PT-BR, con una landing por mercado y variante.
5. **Operaciones:** validación de CSV, alertas con poco ruido, revisiones auditables y conexiones opcionales con credenciales.

## Identidad y recorrido

El símbolo de PULSO toma la forma de una señal que termina en un punto de lectura. La interfaz usa ciruela, papel y un acento naranja. El verde identifica a ORBE Business dentro del Creative Studio y su landing. Desde la vista general se puede abrir directamente el EXP-103 y seguir la decisión hasta la revisión humana.

[Identidad gráfica](docs/brand/IDENTIDAD.md) · [Caso y textos de publicación](docs/PORTAFOLIO.es.md)

## Evidencia del producto

![Dashboard PULSO](docs/screenshots/dashboard.png)

### Ejemplo de aprendizaje

El EXP-103 **simula** un aumento de CTR de aproximadamente 23%, pero también un incremento cercano al 25.5% en CPA. Esto demuestra una decisión metodológica: **no escalar una variante solo porque genera más clicks**.

No hay evidencia de resultados reales ni debe presentarse como campaña ejecutada para un cliente.

## Ejecutar

```bash
python backend/generate_demo.py
python scripts/export_static.py
python -m backend.server --port 8765
```

Abre `http://127.0.0.1:8765` y ejecuta `python -m unittest discover -s tests -v` para comprobar el motor y la API.

## Cómo presentarlo en entrevistas

> «PULSO es un proyecto independiente que diseñé y prototipé con apoyo de herramientas de IA para demostrar cómo conectaría producción creativa, medición de campañas, localización y decisiones humanas. El dataset es totalmente sintético, pero las funcionalidades y métricas son calculadas por la aplicación. No lo presento como una campaña real ni afirmo que esos resultados ocurrieron en una empresa».

Para una presentación más extensa: [Caso de estudio](docs/CASE_STUDY.md), [Recorrido de entrevista](docs/INTERVIEW_WALKTHROUGH.md) y [Arquitectura](docs/ARCHITECTURE.md).
