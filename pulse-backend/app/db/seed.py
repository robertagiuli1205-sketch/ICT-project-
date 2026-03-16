from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.db import Contract


def seed_contracts(db: Session) -> None:
    """Seed the contracts registry with predefined suppliers if empty."""

    if db.query(Contract).count() > 0:
        return

    base_entries = [
        # ICT — Critical
        {
            "supplier_name": "Core banking provider",
            "service_type": "Core banking system per gestione portafogli e operatività",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28", "Art. 30"],
            "actions": [
                "Verificare SLA e RTO/RPO per funzioni critiche.",
                "Prevedere audit e ispezioni periodiche sul fornitore.",
            ],
            "notes": "Sistema centrale per l'operatività bancaria.",
        },
        {
            "supplier_name": "Bloomberg / Reuters",
            "service_type": "Terminale dati di mercato in tempo reale",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Valutare impatto sull'operatività in caso di indisponibilità.",
                "Assicurare misure di continuità operativa adeguate.",
            ],
            "notes": "Dati real-time fondamentali per decisioni di investimento.",
        },
        {
            "supplier_name": "Trading platform provider",
            "service_type": "Piattaforma di trading e order management",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28", "Art. 30"],
            "actions": [
                "Definire responsabilità su esecuzione ordini e incidenti.",
                "Prevedere test periodici di continuità operativa.",
            ],
            "notes": "Gestisce il flusso ordini verso i mercati.",
        },
        {
            "supplier_name": "Digital signature provider",
            "service_type": "Firma digitale e archiviazione documentale",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Verificare requisiti di conservazione a norma.",
                "Assicurare sicurezza dei certificati di firma.",
            ],
            "notes": "Coinvolge documentazione contrattuale e dati clienti.",
        },
        {
            "supplier_name": "Wealth CRM provider",
            "service_type": "CRM per la clientela wealth management",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Definire chiaramente accessi ai dati sensibili dei clienti.",
                "Verificare misure di sicurezza applicativa.",
            ],
            "notes": "Cuore della relazione con la clientela private.",
        },
        {
            "supplier_name": "Portfolio reporting provider",
            "service_type": "Reportistica e rendicontazione portafogli clienti",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 28"],
            "actions": [
                "Assicurare correttezza dei dati esposti ai clienti.",
                "Definire controlli di qualità sui report.",
            ],
            "notes": "Impatti diretti sulla trasparenza verso la clientela.",
        },
        {
            "supplier_name": "On-premise IT outsourcing provider",
            "service_type": "Gestione server e infrastruttura IT on-premise",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 28", "Art. 30"],
            "actions": [
                "Verificare misure di sicurezza fisica e logica.",
                "Definire chiaramente i piani di DR e continuità.",
            ],
            "notes": "Fornitore chiave per infrastruttura centrale.",
        },
        {
            "supplier_name": "AML compliance system provider",
            "service_type": "Sistema di compliance e antiriciclaggio (AML)",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Allineare i flussi dati con i requisiti normativi AML.",
                "Definire SLA per gestione alert e incidenti.",
            ],
            "notes": "Supporta obblighi normativi fondamentali.",
        },
        {
            "supplier_name": "TIM rete aziendale",
            "service_type": "Connettività Internet e rete aziendale",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Prevedere ridondanze e linee di backup ove possibile.",
                "Definire tempi massimi di ripristino.",
            ],
            "notes": "Infrastruttura di rete primaria della banca.",
        },
        {
            "supplier_name": "On-premise data center provider",
            "service_type": "Data center on-premise per sistemi critici",
            "classification": "ICT",
            "level": "critico",
            "dora_refs": ["Art. 3(19)", "Art. 28", "Art. 30"],
            "actions": [
                "Verificare standard di resilienza e certificazioni.",
                "Definire piani di uscita ed exit strategy.",
            ],
            "notes": "Ospita sistemi core della banca.",
        },
        # ICT — Standard
        {
            "supplier_name": "HR software provider",
            "service_type": "Software gestionale HR (Zucchetti / SAP HR)",
            "classification": "ICT",
            "level": "standard",
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Verificare misure su dati personali dei dipendenti.",
                "Definire chiaramente responsabilità di data processor.",
            ],
            "notes": "",
        },
        {
            "supplier_name": "Video conferencing provider",
            "service_type": "Soluzione di videoconferenza gestita on-premise",
            "classification": "ICT",
            "level": "standard",
            "dora_refs": ["Art. 28"],
            "actions": [
                "Definire requisiti minimi di sicurezza per accessi remoti.",
            ],
            "notes": "",
        },
        {
            "supplier_name": "PC maintenance provider",
            "service_type": "Manutenzione e supporto su PC e dispositivi aziendali",
            "classification": "ICT",
            "level": "standard",
            "dora_refs": ["Art. 28"],
            "actions": [
                "Regolare accessi remoti ai dispositivi della banca.",
            ],
            "notes": "",
        },
        {
            "supplier_name": "Email and PEC provider",
            "service_type": "Servizi di email e posta elettronica certificata (PEC)",
            "classification": "ICT",
            "level": "standard",
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Verificare sicurezza dei canali e retention dei messaggi.",
            ],
            "notes": "",
        },
        {
            "supplier_name": "Backup and DR provider",
            "service_type": "Backup e disaster recovery on-premise",
            "classification": "ICT",
            "level": "standard",
            "dora_refs": ["Art. 28", "Art. 30"],
            "actions": [
                "Definire chiaramente i test di ripristino periodici.",
            ],
            "notes": "",
        },
        {
            "supplier_name": "Accounting software provider",
            "service_type": "Software di contabilità e bilancio",
            "classification": "ICT",
            "level": "standard",
            "dora_refs": ["Art. 28"],
            "actions": [
                "Coordinare con funzione amministrazione e bilancio.",
            ],
            "notes": "",
        },
        {
            "supplier_name": "Audit firm with system access",
            "service_type": "Società di revisione con accesso ai sistemi contabili interni",
            "classification": "ICT",
            "level": "standard",
            "dora_refs": ["Art. 28"],
            "actions": [
                "Regolare accessi temporanei ai sistemi e segregazione dei ruoli.",
            ],
            "notes": "",
        },
        # NON-ICT
        {
            "supplier_name": "Physical security company",
            "service_type": "Vigilanza fisica degli uffici (senza videosorveglianza cloud)",
            "classification": "NON-ICT",
            "level": None,
            "dora_refs": [],
            "actions": [],
            "notes": "",
        },
        {
            "supplier_name": "Catering services",
            "service_type": "Catering e servizi mensa",
            "classification": "NON-ICT",
            "level": None,
            "dora_refs": [],
            "actions": [],
            "notes": "",
        },
        {
            "supplier_name": "Communication agency",
            "service_type": "Agenzia di comunicazione e grafica senza accesso ai sistemi interni",
            "classification": "NON-ICT",
            "level": None,
            "dora_refs": [],
            "actions": [],
            "notes": "",
        },
        {
            "supplier_name": "Stationery supplier",
            "service_type": "Fornitore di cancelleria e materiali d'ufficio",
            "classification": "NON-ICT",
            "level": None,
            "dora_refs": [],
            "actions": [],
            "notes": "",
        },
        {
            "supplier_name": "Offline legal consultants",
            "service_type": "Avvocati e consulenti legali esterni che lavorano offline",
            "classification": "NON-ICT",
            "level": None,
            "dora_refs": [],
            "actions": [],
            "notes": "",
        },
        {
            "supplier_name": "Cleaning services",
            "service_type": "Società di pulizie",
            "classification": "NON-ICT",
            "level": None,
            "dora_refs": [],
            "actions": [],
            "notes": "",
        },
        {
            "supplier_name": "Couriers without API",
            "service_type": "Corrieri e spedizioni senza integrazione API con sistemi interni",
            "classification": "NON-ICT",
            "level": None,
            "dora_refs": [],
            "actions": [],
            "notes": "",
        },
        # Zona grigia
        {
            "supplier_name": "Strategic consulting with data access",
            "service_type": "Società di consulenza strategica con accesso a dati finanziari",
            "classification": "ICT",
            "level": None,
            "dora_refs": ["Art. 3(19)"],
            "actions": [
                "Valutare caso per caso il livello di criticità.",
            ],
            "notes": "Zona grigia: richiede analisi approfondita.",
        },
        {
            "supplier_name": "Managed multifunction printers",
            "service_type": "Fornitore di stampanti multifunzione con gestione remota",
            "classification": "ICT",
            "level": None,
            "dora_refs": ["Art. 3(19)"],
            "actions": [
                "Verificare accessi remoti ai dispositivi in rete.",
            ],
            "notes": "Zona grigia.",
        },
        {
            "supplier_name": "Recruitment agency with HR portal",
            "service_type": "Agenzia di selezione del personale con accesso al portale HR",
            "classification": "ICT",
            "level": None,
            "dora_refs": ["Art. 3(19)", "Art. 28"],
            "actions": [
                "Regolare accessi e permessi sul portale HR.",
            ],
            "notes": "Zona grigia.",
        },
        {
            "supplier_name": "Training company with intranet access",
            "service_type": "Società di formazione con accesso alla intranet aziendale",
            "classification": "ICT",
            "level": None,
            "dora_refs": ["Art. 3(19)"],
            "actions": [
                "Limitare accessi ai soli contenuti necessari.",
            ],
            "notes": "Zona grigia.",
        },
    ]

    for entry in base_entries:
        contract = Contract(
            supplier_name=entry["supplier_name"],
            service_type=entry["service_type"],
            classification=entry["classification"],
            level=entry["level"],
            dora_refs=entry["dora_refs"],
            actions=entry["actions"],
            notes=entry["notes"],
            confirmed=True,
        )
        db.add(contract)

    db.commit()

