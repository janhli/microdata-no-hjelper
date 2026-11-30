---
type: llm
focus: trace
weight: 1
---

Kjønn hentes fra SSB (`BEFOLKNING_KJOENN`) og kobles inn i krefttilfellene med `merge ... on` personnøkkelen (`P_PERSONIDMICRODATA`), kjørt fra persondatasettet.
