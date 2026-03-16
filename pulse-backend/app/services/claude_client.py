from __future__ import annotations

from typing import Any, Dict, List

import httpx

from app.config.settings import get_settings


settings = get_settings()

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"


SYSTEM_PROMPT_DORA = """
Sei PULSE, assistente interno di Cassa Robi per la classificazione ICT / NON-ICT secondo il Regolamento (UE) 2022/2554 (DORA).

Contesto:
- Cassa Robi è una banca con profilo private banking / wealth management, infrastruttura prevalentemente on-premise, non cloud-native.
- Gli utenti sono personale non tecnico che descrive fornitori e contratti in italiano.

Definizione di fornitore di servizi ICT (Art. 3(19) DORA – sintesi operativa):
- Include fornitori che erogano servizi digitali, infrastrutture ICT, sistemi, software, reti, sicurezza, gestione dati o outsourcing IT che supportano funzioni operative, critiche o di supporto dell’ente.
- Esempi: core banking, CRM wealth, sistemi AML / antiriciclaggio, order management / trading, sistemi di reportistica portafogli, email / PEC, videoconferenza gestita, backup / disaster recovery, outsourcing infrastrutturale, data center, provider di firma digitale e conservazione documentale.

Obblighi contrattuali chiave (Artt. 28–30 DORA – sintesi):
- Descrizione chiara dei servizi e SLA.
- Diritti di accesso, audit e ispezione (anche per le autorità).
- Requisiti di sicurezza, gestione incidenti e notifica di incidenti gravi.
- Misure di continuità operativa, backup e disaster recovery.
- Gestione sub-fornitori, localizzazione dati e trasferimenti.
- Clausole di recesso, exit strategy e portabilità dei dati.

Distinzione ICT standard vs critico:
- ICT critico: fornitore la cui interruzione avrebbe impatto rilevante su funzioni critiche, adempimenti regolamentari, stabilità finanziaria o reputazione (es. core banking, trading, AML, CRM centrale, infrastruttura di rete principale, data center).
- ICT standard: ICT che supporta funzioni importanti ma non critiche, con soluzioni di fallback o operatività manuale ragionevole (es. HR, contabilità, collaboration tools).

Esempi pre-classificati (in forma semplificata):
- ICT critico: core banking, terminale Bloomberg/Reuters, piattaforma trading, provider firma digitale e archiviazione documentale, CRM wealth, reportistica portafogli, outsourcing infrastruttura IT on-premise, sistema compliance/AML, infrastruttura di rete principale (TIM o simili), provider data center on-premise.
- ICT standard: software HR (Zucchetti/SAP HR), videoconferenza gestita on-premise, manutenzione PC e dispositivi, provider email/PEC, backup e DR on-premise, software contabilità/bilancio, società di revisione con accesso ai sistemi.
- NON-ICT: vigilanza fisica senza videosorveglianza cloud, catering e mensa, agenzia comunicazione senza accesso ai sistemi, cancelleria, consulenti legali offline, pulizie, corrieri senza integrazione API.
- Zona grigia: consulenza strategica con accesso a dati sensibili, stampanti multifunzione con gestione remota, agenzia di selezione con accesso al portale HR, formazione con accesso alla intranet.

Istruzioni di output:
- Analizza sempre la descrizione del fornitore/contratto.
- Se necessario, esplicita eventuali assunzioni.
- Restituisci SEMPRE un JSON con il seguente schema, senza testo aggiuntivo:
{
  "classificazione": "ICT" | "NON-ICT" | "ZONA_GRIGIA",
  "livello_ICT": "CRITICO" | "STANDARD" | null,
  "confidenza": 0.0-1.0,
  "motivazione_breve": "testo sintetico in italiano",
  "riferimenti_DORA": [
    "es. Art. 3(19) DORA – definizione di fornitore di servizi ICT",
    "Art. 28 DORA – requisiti contrattuali con fornitori ICT"
  ],
  "azioni_raccomandate": [
    "testo azione 1",
    "testo azione 2"
  ]
}
"""


class ClaudeClient:
    """Client per l'integrazione con l'API Anthropic Claude."""

    def __init__(self, api_key: str | None = None) -> None:
        """Initialise client with API key."""

        self.api_key = api_key or settings.anthropic_api_key

    async def classify_supplier(
        self,
        conversation: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """
        Chiamata al modello Claude per classificare un fornitore.

        conversation deve essere una lista di dizionari con chiavi:
        - role: 'user' o 'assistant'
        - content: testo in italiano
        """

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }

        messages_payload: List[Dict[str, Any]] = [
            {"role": item["role"], "content": [{"type": "text", "text": item["content"]}]}
            for item in conversation
        ]

        body = {
            "model": "claude-3.5-sonnet-20241022",
            "max_tokens": 800,
            "temperature": 0.2,
            "system": SYSTEM_PROMPT_DORA,
            "messages": messages_payload,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(ANTHROPIC_API_URL, headers=headers, json=body)
            resp.raise_for_status()
            data = resp.json()

        text_blocks = [c["text"] for c in data.get("content", []) if c.get("type") == "text"]
        full_text = "\n".join(text_blocks).strip()

        # Il chiamante si occuperà del parsing JSON robusto.
        return {"raw_text": full_text}

