"""Agent status copy. PCM requires native review before its cohort is enabled."""

STATUS_COPY = {
    "none": (
        "Aucun signalement à afficher.",
        "No reports to show.",
        "No report for show.",
    ),  # needs native review
    "draft": (
        "Brouillon : pas encore envoyé.",
        "Draft: not submitted yet.",
        "Draft: you never send am yet.",  # needs native review
    ),
    "pending": (
        "En attente de relecture.",
        "Waiting for review.",
        "E dey wait for review.",
    ),  # needs native review
    "needs_info": (
        "Un complément est demandé.",
        "More information requested.",
        "Dem need more information.",  # needs native review
    ),
    "approved": (
        "Signalement accepté après relecture.",
        "Report accepted after review.",
        "Dem don review and accept report.",  # needs native review
    ),
    "rejected": (
        "Signalement non retenu.",
        "Report not accepted.",
        "Dem no accept report.",
    ),  # needs native review
    "merged": (
        "Signalement regroupé avec un autre.",
        "Report merged with another.",
        "Dem join report with another one.",  # needs native review
    ),
    "withdrawn": (
        "Signalement retiré.",
        "Report withdrawn.",
        "Report don withdraw.",
    ),  # needs native review
}

AGENT_COPY = {
    f"agent.status.{code}": dict(zip(("fr", "en", "pcm"), texts, strict=True))
    for code, texts in STATUS_COPY.items()
}

AGENT_COPY.update(
    {
        "agent.image.purpose": {
            "fr": "Que souhaitez-vous vérifier dans cette image ? Dites-moi ce que vous cherchez (un numéro à lire, un produit à vérifier), ou si c’est pour signaler une arnaque.",
            "en": "What would you like to check in this image? Tell me what you're after (a number to read, a product to check), or whether it's to report a scam.",
            "pcm": "Wetin you wan check for dis image? Tell me wetin you dey look for (number to read, product to check), or if na to report scam.",  # needs native review
        },
        "agent.image.confirm": {
            "fr": "J’ai lu : {values}. Vérifiez ces valeurs dans l’original, puis retapez-les pour continuer. Aucune valeur n’a été envoyée comme signalement.",
            "en": "I read: {values}. Check these values against the original, then type them to continue. No values have been submitted as a report.",
            "pcm": "I read: {values}. Check dem for di original, then type dem make we continue. We never submit any value as report.",  # needs native review
        },
        "agent.name.found": {
            "fr": "Le nom masqué {name} apparaît dans des signalements relus. Un nom ne suffit pas à identifier une personne. Vérifiez aussi le numéro ; dites-moi si vous voulez contester votre propre numéro.",
            "en": "The masked name {name} appears in reviewed reports. A name alone does not identify a person. Check the phone number too; tell me if you want to contest your own number.",
            "pcm": "Di masked name {name} dey for reports wey dem don review. Name alone no fit identify person. Check di phone number too; tell me if you wan contest your own number.",  # needs native review
        },
        "agent.name.none": {
            "fr": "Aucun résultat relu pour le nom masqué {name}. Cela ne garantit pas une transaction. Vérifiez aussi le numéro et le nom du destinataire avant tout paiement.",
            "en": "No reviewed match for the masked name {name}. This does not guarantee a transaction. Also check the phone number and recipient name before paying.",
            "pcm": "No reviewed match for di masked name {name}. Dis no guarantee transaction. Check di phone number and receiver name before you pay.",  # needs native review
        },
    }
)
