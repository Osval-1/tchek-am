"""User-facing copy. Every key has fr, en and pcm; t() falls back to French for anything missing.

Copy rules: never label a person as a scammer or fraudster (see tests/i18n/test_catalog.py).
Each pcm entry must carry a trailing "# needs native review" marker, enforced by a test.
"""

from .catalog_agent import AGENT_COPY
from .catalog_appeals import APPEAL_COPY
from .catalog_message import MESSAGE_CHECK_COPY

_PICKER = (
    "Bonjour, hello, how far ! Quelle langue préférez-vous ? / Which language do you prefer? / "
    "Which language you wan use?\nFrançais, English, Pidgin"
)

CATALOG: dict[str, dict[str, str]] = {
    "lang.picker": {
        "fr": _PICKER,
        "en": _PICKER,
        "pcm": _PICKER,  # needs native review
    },
    "menu.main": {
        "fr": (
            "Envoyez-moi un numéro, une photo, une note vocale ou un message à vérifier. "
            "Si vous avez été arnaqué, dites-le-moi et je vous aide à le signaler. "
            "(LANG pour changer de langue)"
        ),
        "en": (
            "Send me a number, a photo, a voice note or a message to check. "
            "If you've been scammed, tell me and I'll help you report it. "
            "(LANG to change language)"
        ),
        "pcm": (
            "Send me number, photo, voice note or message make I check am. "
            "If dem scam you, tell me and I go help you report am. "
            "(LANG for change language)"
        ),  # needs native review
    },
    "menu.welcome": {
        "fr": "Bienvenue sur Tchek-Am !",
        "en": "Welcome to Tchek-Am!",
        "pcm": "Welcome to Tchek-Am!",  # needs native review
    },
    "menu.terms": {
        "fr": "Confidentialité et conditions : {url}",
        "en": "Privacy and terms: {url}",
        "pcm": "Privacy and terms: {url}",  # needs native review
    },
    "prompt.send_number": {
        "fr": "Envoyez le numéro à vérifier (exemple : 6 77 12 34 56).",
        "en": "Send the number you want to check (example: 6 77 12 34 56).",
        "pcm": "Send di number wey you want check (example: 6 77 12 34 56).",  # needs native review
    },
    "prompt.send_photo": {
        "fr": "Envoyez la photo du produit à vérifier.",
        "en": "Send the photo of the product you want to check.",
        "pcm": "Send di photo of di product wey you want check.",  # needs native review
    },
    "prompt.send_message": {
        "fr": "Collez ici le message à vérifier.",
        "en": "Paste the message you want to check here.",
        "pcm": "Paste di message wey you want check for here.",  # needs native review
    },
    "prompt.no_number": {
        "fr": "Je ne trouve pas de numéro camerounais valide. Réessayez, ou dites « menu ».",
        "en": "I can't find a valid Cameroonian number. Try again, or say “menu”.",
        "pcm": "I no see correct Cameroon number. Try again, or talk “menu”.",  # needs native review
    },
    "prompt.expected_photo": {
        "fr": "J'attends une photo. Envoyez-la, ou dites « menu ».",
        "en": "I'm waiting for a photo. Send it, or say “menu”.",
        "pcm": "I dey wait for photo. Send am, or talk “menu”.",  # needs native review
    },
    "prompt.expected_message": {
        "fr": "J'attends le texte du message. Collez-le, ou dites « menu ».",
        "en": "I'm waiting for the message text. Paste it, or say “menu”.",
        "pcm": "I dey wait for di message text. Paste am, or talk “menu”.",  # needs native review
    },
    "image.choice": {
        "fr": "Cette image, c'est la photo d'un produit à vérifier, ou une preuve d'arnaque à signaler ?",
        "en": "Is this a photo of a product you want checked, or evidence of a scam you want to report?",
        "pcm": "Dis image na photo of product wey you wan check, or proof of scam wey you wan report?",  # needs native review
    },
    "help.main": {
        "fr": (
            "Tchek-Am vous aide à vérifier un numéro, une photo ou un message avant de payer.\n"
            "Envoyez simplement un numéro, une photo ou un message.\n"
            "LANG = langue, STOP GROUPE = ne plus être pris en compte dans les groupes partenaires."
        ),
        "en": (
            "Tchek-Am helps you check a number, a photo or a message before you pay.\n"
            "Just send a number, a photo or a message.\n"
            "LANG = language, STOP GROUP = stop being included in partner groups."
        ),
        "pcm": (
            "Tchek-Am dey help you check number, photo or message before you pay.\n"
            "Just send number, photo or message.\n"
            "LANG = language, STOP GROUP = make una no put me for partner groups again."
        ),  # needs native review
    },
    "common.coming_soon": {
        "fr": "Cette fonction arrive bientôt. Dites « menu » pour revenir au début.",
        "en": "This feature is coming soon. Say “menu” to start over.",
        "pcm": "Dis thing de come soon. Talk “menu” to start again.",  # needs native review
    },
    "common.unsupported": {
        "fr": "Je ne peux pas lire ce type de message. Dites « menu » pour revenir au début.",
        "en": "I can't read this kind of message. Say “menu” to start over.",
        "pcm": "I no fit read dis kind message. Talk “menu” to start again.",  # needs native review
    },
    "check.number.header": {
        "fr": "📞 {number} ({operator})",
        "en": "📞 {number} ({operator})",
        "pcm": "📞 {number} ({operator})",  # needs native review
    },
    "check.number.header_no_operator": {
        "fr": "📞 {number}",
        "en": "📞 {number}",
        "pcm": "📞 {number}",  # needs native review
    },
    "check.number.green": {
        "fr": "🟢 Aucun signalement pour ce numéro.\nCela ne prouve pas que le vendeur est honnête.",
        "en": "🟢 No reports for this number.\nThat doesn't prove the seller is honest.",
        "pcm": "🟢 No report dey for dis number.\nDat no mean say di seller dey honest.",  # needs native review
    },
    "check.number.yellow_one": {
        "fr": "🟡 1 signalement en attente de vérification.",
        "en": "🟡 1 report waiting for review.",
        "pcm": "🟡 1 report dey wait for review.",  # needs native review
    },
    "check.number.yellow": {
        "fr": "🟡 {n} signalements en attente de vérification.",
        "en": "🟡 {n} reports waiting for review.",
        "pcm": "🟡 {n} reports dey wait for review.",  # needs native review
    },
    "check.number.orange_one": {
        "fr": "🟠 Signalé par 1 personne, preuves examinées. Pas assez pour un avertissement de risque élevé. Soyez prudent.",
        "en": "🟠 Reported by 1 person, evidence reviewed. Not enough for a high-risk warning. Be careful.",
        "pcm": "🟠 1 person report am, we don check di evidence. E no reach high-risk warning. Be careful.",  # needs native review
    },
    "check.number.orange": {
        "fr": "🟠 Signalé par {k} personnes, preuves examinées. Pas assez pour un avertissement de risque élevé. Soyez prudent.",
        "en": "🟠 Reported by {k} people, evidence reviewed. Not enough for a high-risk warning. Be careful.",
        "pcm": "🟠 {k} people report am, we don check di evidence. E no reach high-risk warning. Be careful.",  # needs native review
    },
    "check.number.orange_reviewed": {
        "fr": "🟠 Des signalements examinés existent. Pas assez pour un avertissement de risque élevé. Soyez prudent.",
        "en": "🟠 Reviewed reports exist. Not enough for a high-risk warning. Be careful.",
        "pcm": "🟠 Reviewed reports dey. E no reach high-risk warning. Be careful.",  # needs native review
    },
    "check.number.red": {
        "fr": "🔴 Risque élevé : signalé par {k} personnes différentes. Preuves examinées.",
        "en": "🔴 High risk: reported by {k} different people. Evidence reviewed.",
        "pcm": "🔴 High risk: {k} different people report am. We don check di evidence.",  # needs native review
    },
    "check.number.red_proof": {
        "fr": "🔴 Risque élevé : 1 signalement examiné avec preuve de paiement.",
        "en": "🔴 High risk: 1 reviewed report with payment proof.",
        "pcm": "🔴 High risk: 1 reviewed report wey get payment proof.",  # needs native review
    },
    "check.number.last_report": {
        "fr": "Dernier signalement : {when}",
        "en": "Last report: {when}",
        "pcm": "Last report: {when}",  # needs native review
    },
    "check.number.under_appeal": {
        "fr": "⚖️ En cours de contestation : le titulaire de ce numéro conteste les signalements.",
        "en": "⚖️ Under appeal: the owner of this number is contesting the reports.",
        "pcm": "⚖️ Appeal dey: di owner of dis number dey contest di reports.",  # needs native review
    },
    "check.number.names": {
        "fr": "Noms vus sur des paiements : {names}",
        "en": "Names seen on payments: {names}",
        "pcm": "Names wey show for payments: {names}",  # needs native review
    },
    "check.number.checked_times": {
        "fr": "Vérifié {n} fois ce mois-ci.",
        "en": "Checked {n} times this month.",
        "pcm": "Dem don check am {n} times dis month.",  # needs native review
    },
    "check.number.tips": {
        "fr": "Conseils : préférez le paiement à la livraison, rencontrez-vous dans un lieu public, et vérifiez que le nom affiché sur MoMo/OM correspond au vendeur.",
        "en": "Tips: prefer cash on delivery, meet in a public place, and check that the name shown on MoMo/OM matches the seller.",
        "pcm": "Tips: better pay when dem deliver, meet for public place, and check say di name wey show for MoMo/OM na di seller own.",  # needs native review
    },
    "check.number.footer": {
        "fr": "Pour signaler ce numéro, dites-le-moi. Si c'est votre numéro et que vous n'êtes pas d'accord, dites que vous voulez contester.",
        "en": "To report this number, just tell me. If this is your number and you disagree, say you want to contest it.",
        "pcm": "To report dis number, just tell me. If na your number and you no agree, talk say you wan contest am.",  # needs native review
    },
    "check.number.too_many": {
        "fr": "Vous avez envoyé plus de 3 numéros : j'ai vérifié les 3 premiers.",
        "en": "You sent more than 3 numbers: I checked the first 3.",
        "pcm": "You send more than 3 numbers: I check di first 3.",  # needs native review
    },
    "check.photo.checking": {
        "fr": "Je vérifie votre photo, un instant…",
        "en": "Checking your photo, one moment…",
        "pcm": "I dey check your photo, wait small…",  # needs native review
    },
    "check.photo.no_match": {
        "fr": "Aucune correspondance dans notre base pour l'instant. Cela ne prouve pas que l'offre est honnête.",
        "en": "No matches in our database yet. That does not prove the offer is genuine.",
        "pcm": "No match for our database yet. Dat no mean say di offer dey correct.",  # needs native review
    },
    "check.photo.match": {
        "fr": "Cette photo a été publiée par {n} numéros différents, vue pour la première fois en {when}.",
        "en": "This photo was posted by {n} different numbers, first seen {when}.",
        "pcm": "Dem don post dis photo from {n} different numbers, first time dem see am na {when}.",  # needs native review
    },
    "check.photo.match_one": {
        "fr": "Cette photo a été publiée par 1 numéro, vue pour la première fois en {when}.",
        "en": "This photo was posted by 1 number, first seen {when}.",
        "pcm": "Dem don post dis photo from 1 number, first time dem see am na {when}.",  # needs native review
    },
    "check.photo.seen_no_number": {
        "fr": "Cette photo est déjà dans notre base (vue pour la première fois en {when}), sans numéro associé.",
        "en": "This photo is already in our database (first seen {when}), with no number linked to it.",
        "pcm": "Dis photo dey our database already (first seen {when}), but no number dey with am.",  # needs native review
    },
    "check.photo.flagged": {
        "fr": "⚠ L'un de ces numéros a des signalements examinés.",
        "en": "⚠ One of these numbers has reviewed reports.",
        "pcm": "⚠ One of dis numbers get reports wey dem don review.",  # needs native review
    },
    "check.photo.tips": {
        "fr": "Conseils : une photo trouvée en ligne n'est pas le vrai produit. Demandez une photo ou une vidéo récente, préférez le paiement à la livraison, et envoyez-moi le numéro du vendeur pour le vérifier.",
        "en": "Tips: a photo found online may not be the real product. Ask for a fresh photo or video, prefer cash on delivery, and send me the seller's number to check it.",
        "pcm": "Tips: photo wey dey online fit no be di real product. Ask for fresh photo or video, better pay when dem deliver, and send me di seller number make I check am.",  # needs native review
    },
    "check.photo.online": {
        "fr": "🔎 Cette photo apparaît aussi en ligne : {domains}",
        "en": "🔎 This photo also appears online: {domains}",
        "pcm": "🔎 Dis photo dey online too: {domains}",  # needs native review
    },
    "check.photo.failed": {
        "fr": "Je n'ai pas pu traiter cette photo. Renvoyez-la, ou dites « menu ».",
        "en": "I could not process this photo. Please send it again, or say “menu”.",
        "pcm": "I no fit process dis photo. Abeg send am again, or talk “menu”.",  # needs native review
    },
    "check.photo.rejected": {
        "fr": "Ce fichier n'est pas une photo que je peux lire. Envoyez une image JPEG ou PNG.",
        "en": "That file is not a photo I can read. Please send a JPEG or PNG image.",
        "pcm": "Dat file no be photo wey I fit read. Abeg send JPEG or PNG image.",  # needs native review
    },
    "check.limit_reached": {
        "fr": "Vous avez atteint la limite de vérifications pour aujourd'hui. Revenez demain, merci de votre patience.",
        "en": "You've reached today's limit of checks. Please come back tomorrow, and thank you for your patience.",
        "pcm": "You don reach di limit of checks for today. Abeg come back tomorrow, tank you for patience.",  # needs native review
    },
    "error.generic": {
        "fr": "Désolé, un problème est survenu. Réessayez dans un instant.",
        "en": "Sorry, something went wrong. Please try again in a moment.",
        "pcm": "Sorry, wahala happen. Try again small time.",  # needs native review
    },
    "report.instructions": {
        "fr": (
            "Signaler une arnaque : envoyez-moi vos preuves, une par message.\n"
            "• captures d'écran de la discussion avec le vendeur\n"
            "• capture du SMS MoMo / Orange Money du paiement\n"
            "• capture de l'annonce du produit\n"
            "• une note vocale ou un texte qui raconte ce qui s'est passé\n"
            "Quand vous avez tout envoyé, dites-le-moi simplement (« c'est tout »). Dites « annuler » pour arrêter."
        ),
        "en": (
            "Report a scam: send me your evidence, one item per message.\n"
            "• screenshots of the chat with the seller\n"
            "• a screenshot of the MoMo / Orange Money payment SMS\n"
            "• a screenshot of the product post\n"
            "• a voice note or a text telling what happened\n"
            "When you have finished, just tell me you're done. Say cancel to stop."
        ),
        "pcm": (
            "Report scam: send me your evidence, one by one.\n"
            "• screenshot of di chat with di seller\n"
            "• screenshot of di MoMo / Orange Money SMS for di payment\n"
            "• screenshot of di product post\n"
            "• voice note or text wey talk wetin happen\n"
            "When you finish, just tell me you're done. Say cancel to stop."
        ),  # needs native review
    },
    "report.count.image_one": {
        "fr": "1 image",
        "en": "1 image",
        "pcm": "1 image",  # needs native review
    },
    "report.count.image": {
        "fr": "{n} images",
        "en": "{n} images",
        "pcm": "{n} images",  # needs native review
    },
    "report.count.voice_one": {
        "fr": "1 note vocale",
        "en": "1 voice note",
        "pcm": "1 voice note",  # needs native review
    },
    "report.count.voice": {
        "fr": "{n} notes vocales",
        "en": "{n} voice notes",
        "pcm": "{n} voice notes",  # needs native review
    },
    "report.count.none": {
        "fr": "aucun fichier",
        "en": "no files",
        "pcm": "no file",  # needs native review
    },
    "report.ack": {
        "fr": "✅ Reçu : {items}. Envoyez la suite, ou dites-moi quand vous avez terminé.",
        "en": "✅ Received: {items}. Send more, or tell me when you're done.",
        "pcm": "✅ I don receive: {items}. Send more, or tell me when you finish.",  # needs native review
    },
    "report.story_noted": {
        "fr": "📝 Noté. Envoyez la suite, ou dites-moi quand vous avez terminé.",
        "en": "📝 Noted. Send more, or tell me when you're done.",
        "pcm": "📝 I don note am. Send more, or tell me when you finish.",  # needs native review
    },
    "report.story_full": {
        "fr": "Votre récit est déjà long, merci. Envoyez des captures d'écran, ou dites que c'est fini pour continuer.",
        "en": "Your account of events is already long, thank you. Send screenshots, or say you're done to continue.",
        "pcm": "Your story don long well, tank you. Send screenshot, or say you're done to continue.",  # needs native review
    },
    "report.limit_items": {
        "fr": "Merci, vous avez déjà envoyé 10 fichiers, c'est le maximum. Dites-moi que c'est fini pour continuer.",
        "en": "Thank you, you have already sent 10 files, which is the maximum. Tell me you're done to continue.",
        "pcm": "Tank you, you don send 10 files, na di maximum. Tell me you're done to continue.",  # needs native review
    },
    "report.limit_size": {
        "fr": "Désolé, ce fichier dépasse la taille totale autorisée (15 Mo). Il n'a pas été ajouté. Dites-moi que c'est fini pour continuer.",
        "en": "Sorry, this file goes over the total size allowed (15 MB). It was not added. Tell me you're done to continue.",
        "pcm": "Sorry, dis file pass di total size wey we allow (15 MB). I no add am. Tell me you're done to continue.",  # needs native review
    },
    "report.file_failed": {
        "fr": "Désolé, je n'ai pas pu lire ce fichier. Merci de le renvoyer.",
        "en": "Sorry, I could not read that file. Please send it again.",
        "pcm": "Sorry, I no fit read dat file. Abeg send am again.",  # needs native review
    },
    "report.unsupported_item": {
        "fr": "Je ne peux pas utiliser ce type de fichier. Envoyez des images, des notes vocales ou du texte.",
        "en": "I can't use this kind of file. Send images, voice notes or text.",
        "pcm": "I no fit use dis kind file. Send images, voice notes or text.",  # needs native review
    },
    "report.need_one_item": {
        "fr": "Envoyez au moins une capture d'écran, une note vocale ou un texte avant de me dire que c'est fini.",
        "en": "Send at least one screenshot, voice note or text before telling me you're done.",
        "pcm": "Send at least one screenshot, voice note or text before you tell me you're done.",  # needs native review
    },
    "report.still_processing": {
        "fr": "Je traite encore vos fichiers. Redites-moi que c'est fini dans un instant.",
        "en": "I'm still processing your files. Tell me you're done again in a moment.",
        "pcm": "I still dey work on your files. Tell me you're done again small time.",  # needs native review
    },
    "report.analysing": {
        "fr": "🔎 J'analyse vos preuves, cela peut prendre une minute…",
        "en": "🔎 Analysing your evidence, this can take a minute…",
        "pcm": "🔎 I dey check your evidence, e fit take one minute…",  # needs native review
    },
    "report.analysis_wait": {
        "fr": "J'analyse encore vos preuves. Merci de patienter un instant.",
        "en": "I'm still analysing your evidence. Please wait a moment.",
        "pcm": "I still dey check your evidence. Abeg wait small.",  # needs native review
    },
    "report.analysis_failed": {
        "fr": "Désolé, l'analyse n'a pas abouti. Dites-moi que c'est fini pour réessayer.",
        "en": "Sorry, the analysis did not finish. Tell me you're done to try again.",
        "pcm": "Sorry, di check no finish. Tell me you're done to try again.",  # needs native review
    },
    "report.cancelled": {
        "fr": "Votre signalement est annulé. Dites « menu » pour revenir au début.",
        "en": "Your report has been cancelled. Say “menu” to start over.",
        "pcm": "Your report don cancel. Talk “menu” to start again.",  # needs native review
    },
    "report.ask_details": {
        "fr": "Je n'ai pas bien compris certains détails. Tapez le numéro du vendeur et le montant payé (exemple : 677123456 25000).",
        "en": "I couldn't make out some details. Type the seller's number and the amount paid (example: 677123456 25000).",
        "pcm": "I no understand some details well. Type di seller number and di money wey you pay (example: 677123456 25000).",  # needs native review
    },
    "report.ask_details_again": {
        "fr": "Je ne trouve pas de numéro camerounais valide. Tapez le numéro du vendeur (exemple : 677123456 25000).",
        "en": "I can't find a valid Cameroonian number. Type the seller's number (example: 677123456 25000).",
        "pcm": "I no see correct Cameroon number. Type di seller number (example: 677123456 25000).",  # needs native review
    },
    "report.resume_choice": {
        "fr": "Vous avez un signalement commencé ({items}).\n1. Continuer ce signalement\n2. En commencer un nouveau",
        "en": "You have a report in progress ({items}).\n1. Continue that report\n2. Start a new one",
        "pcm": "You get one report wey you don start ({items}).\n1. Continue dat report\n2. Start new one",  # needs native review
    },
    "report.resumed": {
        "fr": "D'accord, on continue ({items}). Envoyez la suite, ou dites-moi quand vous avez terminé.",
        "en": "OK, let's continue ({items}). Send more, or tell me when you're done.",
        "pcm": "OK, make we continue ({items}). Send more, or tell me when you finish.",  # needs native review
    },
    "report.summary_neutral": {
        "fr": "Signalement d'un problème avec un vendeur, avec les preuves jointes.",
        "en": "Report of a problem with a seller, with the attached evidence.",
        "pcm": "Report of one wahala with one seller, with di evidence wey dey attached.",  # needs native review
    },
    "report.files_lost_one": {
        "fr": "Désolé, 1 fichier n'a pas pu être lu. Merci de le renvoyer, puis dites-moi que c'est fini.",
        "en": "Sorry, 1 file could not be read. Please resend it, then tell me you're done.",
        "pcm": "Sorry, I no fit read 1 file. Abeg send am again, then tell me you're done.",  # needs native review
    },
    "report.files_lost": {
        "fr": "Désolé, {n} fichiers n'ont pas pu être lus. Merci de les renvoyer, puis dites-moi que c'est fini.",
        "en": "Sorry, {n} files could not be read. Please resend them, then tell me you're done.",
        "pcm": "Sorry, I no fit read {n} files. Abeg send dem again, then tell me you're done.",  # needs native review
    },
    "report.confirm.list": {
        "fr": (
            "📋 Voici ce que j'ai compris :\n"
            "• Numéro(s) du vendeur : {sellers}\n"
            "• Nom(s) MoMo / Orange Money : {payees}\n"
            "• Montant : {amount}\n"
            "• Date : {date}\n"
            "• Résumé : {summary}\n"
            "Fichiers reçus : {items}\n\n"
            "Est-ce correct ? Dites « oui » pour continuer, ou dites-moi simplement ce qu'il faut "
            "corriger (par exemple « le montant était 25 000 » ou « le numéro du vendeur est le "
            "677 12 34 56 »). Dites « annuler » pour arrêter ; avec « menu », votre brouillon "
            "est gardé."
        ),
        "en": (
            "📋 Here's what I understood:\n"
            "• Seller number(s): {sellers}\n"
            "• MoMo / Orange Money name(s): {payees}\n"
            "• Amount: {amount}\n"
            "• Date: {date}\n"
            "• Summary: {summary}\n"
            "Files received: {items}\n\n"
            "Is that right? Say “yes” to continue, or just tell me what to change (for example "
            "“the amount was 25 000” or “the seller's number is 677 12 34 56”). Say “cancel” to "
            "stop; if you say “menu”, your draft is kept."
        ),
        "pcm": (
            "📋 Na wetin I understand be dis:\n"
            "• Seller number(s): {sellers}\n"
            "• MoMo / Orange Money name(s): {payees}\n"
            "• Money: {amount}\n"
            "• Date: {date}\n"
            "• Summary: {summary}\n"
            "Files wey I receive: {items}\n\n"
            "E correct? Talk “yes” make we continue, or just tell me wetin you want change (for "
            "example “di money na 25 000” or “di seller number na 677 12 34 56”). Talk “cancel” "
            "to stop; if you talk “menu”, I go keep your draft."
        ),  # needs native review
    },
    "report.confirm.updated": {
        "fr": "C'est noté, j'ai mis à jour.",
        "en": "Got it, I've updated that.",
        "pcm": "I don hear, I don update am.",  # needs native review
    },
    "report.confirm.help": {
        "fr": "Je n'ai pas compris ce qu'il faut changer. Dites-moi par exemple « le montant était 25 000 », « c'était le 12 mars 2026 » ou « le numéro du vendeur est le 677 12 34 56 ». Si tout est correct, dites « oui ».",
        "en": "I didn't catch what to change. You can say things like “the amount was 25 000”, “it happened on 12 March 2026” or “the seller's number is 677 12 34 56”. If everything is right, say “yes”.",
        "pcm": "I no catch wetin you want change. You fit talk like “di money na 25 000”, “e happen for 12 March 2026” or “di seller number na 677 12 34 56”. If everything correct, talk “yes”.",  # needs native review
    },
    "report.confirm.bad_number": {
        "fr": "Je ne trouve pas de numéro camerounais valide là-dedans. Donnez-moi le numéro du vendeur, par exemple 677 12 34 56 (jusqu'à 3 numéros).",
        "en": "I can't find a valid Cameroonian number in that. Give me the seller's number, for example 677 12 34 56 (up to 3 numbers).",
        "pcm": "I no see correct Cameroon number for dat one. Give me di seller number, for example 677 12 34 56 (up to 3 numbers).",  # needs native review
    },
    "report.confirm.bad_name": {
        "fr": "Je n'ai pas pu lire ce nom (60 caractères maximum chacun). Dites-moi le nom du compte MoMo / Orange Money, par exemple « le nom est Jean Dupont ». Dites « pas de nom » pour l'effacer.",
        "en": "I couldn't read that name (60 characters at most each). Tell me the name on the MoMo / Orange Money account, for example “the name was Jean Dupont”. Say “no name” to remove it.",
        "pcm": "I no fit read dat name (60 letters at most for each). Tell me di name for di MoMo / Orange Money account, for example “di name na Jean Dupont”. Talk “no name” to remove am.",  # needs native review
    },
    "report.confirm.bad_amount": {
        "fr": "Je n'ai pas pu lire ce montant. Dites-moi le montant en FCFA, par exemple « le montant était 25 000 » (100 000 000 au maximum). Dites « pas de montant » pour l'effacer.",
        "en": "I couldn't read that amount. Tell me the amount in FCFA, for example “the amount was 25 000” (100,000,000 at most). Say “no amount” to remove it.",
        "pcm": "I no fit read dat amount. Tell me di money for FCFA, for example “di money na 25 000” (100,000,000 at most). Talk “no amount” to remove am.",  # needs native review
    },
    "report.confirm.bad_date": {
        "fr": "Cette date ne convient pas (pas dans le futur, pas plus de 5 ans). Essayez « c'était le 20/11/2026 », « le 12 mars 2026 » ou « hier ». Dites « pas de date » pour l'effacer.",
        "en": "That date doesn't work (not in the future, not older than 5 years). Try “it was on 20/11/2026”, “on 12 March 2026” or “yesterday”. Say “no date” to remove it.",
        "pcm": "Dat date no work (no future date, no pass 5 years). Try “e happen for 20/11/2026”, “for 12 March 2026” or “yesterday”. Talk “no date” to remove am.",  # needs native review
    },
    "report.confirm.bad_summary": {
        "fr": "Le résumé doit faire entre 1 et 500 caractères. Dites-moi en une ou deux phrases ce qui s'est passé, par exemple « résumé : j'ai payé le téléphone mais il n'a jamais été livré ».",
        "en": "The summary has to be between 1 and 500 characters. Tell me in a sentence or two what happened, for example “summary: I paid for the phone but it was never delivered”.",
        "pcm": "Di summary must be 1 to 500 letters. Tell me for one or two sentences wetin happen, for example “summary: I pay for di phone but dem never deliver am”.",  # needs native review
    },
    "report.confirm.need_seller": {
        "fr": "Il me faut au moins un numéro de vendeur valide pour envoyer le signalement. Donnez-moi le numéro du vendeur.",
        "en": "I need at least one valid seller number to send the report. Give me the seller's number.",
        "pcm": "I need at least one correct seller number to send di report. Give me di seller number.",  # needs native review
    },
    # legal review: wording must be checked by the lawyer
    "report.false_warning": {
        "fr": "Attention : un signalement sciemment faux peut constituer une infraction et donner lieu à des poursuites.",
        "en": "Warning: knowingly false reports can be an offence and lead to legal action.",
        "pcm": "Warning: if person knowingly send false report, e fit be offence and e fit lead to legal action.",  # needs native review
    },
    "report.consent.terms": {
        "fr": (
            "Avant d'envoyer, merci de confirmer :\n"
            "• ce que je déclare est vrai, à ma connaissance ;\n"
            "• mes preuves sont examinées par le modérateur de Tchek-Am et traitées par des "
            "prestataires techniques (analyse par IA et transcription des notes vocales) qui "
            "agissent pour le compte de Tchek-Am ;\n"
            "• elles ne sont jamais montrées aux acheteurs et mon identité n'est jamais rendue "
            "publique.\n\n"
            "{warning}\n\n"
            "Conditions complètes : {url}\n\n"
            "Répondez « j'accepte » pour envoyer, ou « j'annule » pour arrêter."
        ),
        "en": (
            "Before sending, please confirm:\n"
            "• what I say is true to the best of my knowledge;\n"
            "• my evidence is reviewed by the Tchek-Am moderator and processed by technical "
            "service providers (AI analysis and voice-note transcription) that handle it on "
            "Tchek-Am's behalf;\n"
            "• it is never shown to buyers and my identity is never made public.\n\n"
            "{warning}\n\n"
            "Full terms: {url}\n\n"
            "Reply “I agree” to send it, or “cancel” to stop."
        ),
        "pcm": (
            "Before I send am, abeg confirm:\n"
            "• wetin I talk na true as far as I know;\n"
            "• Tchek-Am moderator go check my evidence, and technical service providers "
            "(AI analysis and voice-note transcription) go handle am for Tchek-Am;\n"
            "• dem no go ever show am to buyers, and dem no go ever show my identity to people.\n\n"
            "{warning}\n\n"
            "Full terms: {url}\n\n"
            "Reply “I agree” to send am, or “cancel” to stop."
        ),  # needs native review
    },
    "report.consent.declined": {
        "fr": "Pas de problème, rien n'est envoyé et votre signalement est annulé. Merci de votre temps. Dites « menu » pour revenir au début.",
        "en": "No problem, nothing is sent and your report is cancelled. Thank you for your time. Say “menu” to start over.",
        "pcm": "No wahala, we no send anything and your report don cancel. Thank you for your time. Talk “menu” to start again.",  # needs native review
    },
    "report.optin.ask": {
        "fr": "Pouvons-nous utiliser vos notes vocales et vos corrections pour améliorer la reconnaissance vocale ? C'est indépendant de votre signalement. Répondez oui ou non.",
        "en": "May we use your voice notes and your corrections to improve speech recognition? This is separate from your report. Reply yes or no.",
        "pcm": "We fit use your voice notes and your corrections to make speech recognition better? Dis one no concern your report. Reply yes or no.",  # needs native review
    },
    "report.limit_reached": {
        "fr": "Vous avez atteint la limite de {n} signalements par jour. Merci de réessayer demain.",
        "en": "You have reached the limit of {n} reports per day. Please try again tomorrow.",
        "pcm": "You don reach di limit of {n} reports for one day. Abeg try again tomorrow.",  # needs native review
    },
    "report.limit_reached_weekly": {
        "fr": "Pour le moment, vous pouvez envoyer un seul signalement par semaine. Merci de réessayer plus tard.",
        "en": "For now you can send one report per week. Please try again later.",
        "pcm": "For now you fit send only one report for one week. Abeg try again later.",  # needs native review
    },
    "report.submitted": {
        "fr": "✅ Merci, votre signalement est enregistré. Référence : {reference}\nIl attend la relecture du modérateur (en général sous {hours} h). Nous vous écrirons ici dès qu'il y aura une décision.",
        "en": "✅ Thank you, your report is recorded. Reference: {reference}\nIt is waiting for review by the moderator (usually within {hours} hours). We will message you here as soon as there is an outcome.",
        "pcm": "✅ Thank you, your report don enter. Reference: {reference}\nE dey wait for moderator to check am (usually inside {hours} hours). We go message you here when decision dey.",  # needs native review
    },
    "notify.approved": {
        "fr": "✅ Votre signalement ({reference}) a été examiné et accepté. Il compte désormais dans ce que voient les acheteurs lorsqu'ils vérifient ce numéro. Merci de votre aide.",
        "en": "✅ Your report ({reference}) was reviewed and accepted. It now counts toward what buyers see when they check this number. Thank you for your help.",
        "pcm": "✅ We don check your report ({reference}) and we accept am. E don count for wetin buyers go see when dem check dis number. Thank you for your help.",  # needs native review
    },
    "notify.rejected.insufficient_evidence": {
        "fr": "Votre signalement ({reference}) n'a pas pu être accepté : les preuves ne suffisent pas pour le moment. Vous pouvez faire un nouveau signalement avec des preuves plus claires (captures d'écran, SMS de paiement, notes vocales).",
        "en": "Your report ({reference}) could not be accepted: the evidence was not enough for now. You can start a new report with clearer evidence (screenshots, payment SMS, voice notes).",
        "pcm": "We no fit accept your report ({reference}): di evidence no reach for now. You fit start new report with evidence wey clear pass (screenshots, payment SMS, voice notes).",  # needs native review
    },
    "notify.rejected.duplicate": {
        "fr": "Votre signalement ({reference}) n'a pas été retenu séparément : un autre signalement couvre déjà cette situation. Merci d'avoir pris le temps de nous écrire.",
        "en": "Your report ({reference}) was not kept separately: another report already covers this. Thank you for taking the time to write to us.",
        "pcm": "We no keep your report ({reference}) for e own: another report don already cover dis matter. Thank you say you take time write us.",  # needs native review
    },
    "notify.rejected.cannot_verify": {
        "fr": "Votre signalement ({reference}) n'a pas pu être accepté : nous n'avons pas pu le vérifier. Si vous avez d'autres preuves, vous pouvez faire un nouveau signalement.",
        "en": "Your report ({reference}) could not be accepted: we were not able to verify it. If you have more evidence, you can start a new report.",
        "pcm": "We no fit accept your report ({reference}): we no fit verify am. If you get more evidence, you fit start new report.",  # needs native review
    },
    "notify.rejected.generic": {
        "fr": "Nous n'avons pas pu accepter votre signalement ({reference}). Merci d'avoir pris le temps de nous écrire.",
        "en": "We could not accept your report ({reference}). Thank you for taking the time to write to us.",
        "pcm": "We no fit accept your report ({reference}). Thank you say you take time write us.",  # needs native review
    },
    "notify.need_info.intro": {
        "fr": "Nous avons besoin d'un complément pour votre signalement ({reference}). Le modérateur demande :",
        "en": "We need a bit more information for your report ({reference}). The moderator asks:",
        "pcm": "We need small more information for your report ({reference}). Di moderator ask:",  # needs native review
    },
    "notify.need_info.reply": {
        "fr": "Répondez ici avec d'autres preuves ou détails, puis dites que c'est fini.",
        "en": "Reply here with more evidence or details, then tell me you're done.",
        "pcm": "Reply here with more evidence or details, then tell me you're done.",  # needs native review
    },
    "notify.need_info.reply_busy": {
        "fr": "Pour répondre, envoyez le mot « signaler », puis vos preuves ou détails, et dites-moi quand c'est fini.",
        "en": "To answer, send the word “report”, then your evidence or details, and tell me when you're done.",
        "pcm": "To answer, send the word “report”, then your evidence or details, and tell me when you're done.",  # needs native review
    },
    "notify.need_info.generic_question": {
        "fr": "Merci d'ajouter des preuves ou des détails supplémentaires.",
        "en": "Please add more evidence or details.",
        "pcm": "Abeg add more evidence or details.",  # needs native review
    },
    "notify.merged_pending": {
        "fr": "Votre signalement ({reference}) a été rattaché à un signalement existant, encore en cours d'examen.",
        "en": "Your report ({reference}) was linked to an existing report that is under review.",
        "pcm": "We join your report ({reference}) to one report wey dey already and dem still dey check am.",  # needs native review
    },
    "notify.reopened": {
        "fr": "Votre signalement ({reference}) est de nouveau en cours d'examen.",
        "en": "Your report ({reference}) is being reviewed again.",
        "pcm": "Dem dey check your report ({reference}) again.",  # needs native review
    },
    # verify: confirm contacts before launch (operator lines, police/gendarmerie, ANTIC contact)
    "notify.next_steps": {
        "fr": (
            "Que faire maintenant :\n"
            "- Contactez le service client de votre opérateur de mobile money pour signaler la transaction.\n"
            "- Déposez une plainte au commissariat de police ou à la brigade de gendarmerie le plus proche.\n"
            "- Vous pouvez aussi signaler les faits à l'ANTIC (Agence Nationale des Technologies de l'Information et de la Communication)."
        ),
        "en": (
            "What you can do now:\n"
            "- Contact your mobile-money operator's customer service to report the transaction.\n"
            "- File a complaint at the nearest police or gendarmerie station.\n"
            "- You can also report to ANTIC (Agence Nationale des Technologies de l'Information et de la Communication)."
        ),
        "pcm": (
            "Wetin you fit do now:\n"
            "- Call your mobile-money operator customer service make you report di transaction.\n"
            "- Go file complaint for di nearest police or gendarmerie station.\n"
            "- You fit also report am to ANTIC (Agence Nationale des Technologies de l'Information et de la Communication)."
        ),  # needs native review
    },
    "notify.more_help": {
        "fr": "Plus d'aide : {url}",
        "en": "More help: {url}",
        "pcm": "More help: {url}",  # needs native review
    },
    "report.needs_info.resume": {
        "fr": "Votre signalement ({reference}) attend un complément. Le modérateur demande :\n{question}\n\nEnvoyez vos preuves ou détails, puis dites-moi que c'est fini. Dites « annuler » pour répondre plus tard.",
        "en": "Your report ({reference}) is waiting for more information. The moderator asks:\n{question}\n\nSend your evidence or details, then tell me you're done. Say “cancel” to reply later.",
        "pcm": "Your report ({reference}) dey wait for more information. Di moderator ask:\n{question}\n\nSend your evidence or details, then tell me say you don finish. Talk “cancel” if you wan reply later.",  # needs native review
    },
    "report.needs_info.resubmitted": {
        "fr": "Merci, votre signalement est de nouveau dans la file de relecture (référence : {reference}). Nous vous écrirons ici dès qu'il y aura une décision.",
        "en": "Thanks, your report is back in the review queue (ref {reference}). We will message you here when there is an outcome.",
        "pcm": "Thanks, your report don go back for review queue (ref {reference}). We go message you here when decision dey.",  # needs native review
    },
    "report.needs_info.need_content": {
        "fr": "Ajoutez d'abord au moins une preuve (photo, note vocale) ou un message avec les détails demandés, puis dites que c'est fini.",
        "en": "Please add at least one new piece of evidence (photo, voice note) or a message with the details asked for, then tell me you're done.",
        "pcm": "Abeg add at least one new evidence (photo, voice note) or message with di details dem ask for, then tell me you're done.",  # needs native review
    },
    "report.needs_info.cancelled": {
        "fr": "D'accord, votre signalement reste en attente de complément. Vous pourrez répondre plus tard en tapant 4. Dites « menu » pour revenir au début.",
        "en": "OK, your report stays on hold for more information. You can reply later by typing 4. Say “menu” to start over.",
        "pcm": "OK, your report go stay dey wait for more information. You fit reply later, just tell me. Talk “menu” to start again.",  # needs native review
    },
    "report.needs_info.not_waiting": {
        "fr": "Ce signalement n'attend plus de complément. Dites « menu » pour revenir au début.",
        "en": "This report is no longer waiting for more information. Say “menu” to start over.",
        "pcm": "Dis report no dey wait for more information again. Talk “menu” to start again.",  # needs native review
    },
    "groups.opt_out.done": {
        "fr": "C'est fait : les photos que vous avez publiées dans les groupes partenaires ont été supprimées de notre base, et vos photos de groupe ne seront plus enregistrées.",
        "en": "Done: the photos you posted in partner groups have been deleted from our database, and your group photos will no longer be collected.",
        "pcm": "E don do: we don delete di photos wey you post for partner groups from our database, and we no go collect your group photos again.",  # needs native review
    },
    "groups.opt_out.nothing": {
        "fr": "Nous n'avions aucune photo de groupe de votre part. C'est noté : vos photos de groupe ne seront pas enregistrées.",
        "en": "We had no group photos from you. Noted: your group photos will not be collected.",
        "pcm": "We no get any group photo from you. We don note am: we no go collect your group photos.",  # needs native review
    },
    "training.opt_out.done": {
        "fr": "C'est noté : vos notes vocales ne serviront plus à améliorer la reconnaissance vocale, et les copies que nous avions gardées pour cela sont supprimées.",
        "en": "Noted: your voice notes will no longer be used to improve speech recognition, and the copies we kept for that are being deleted.",
        "pcm": "We don note am: we no go use your voice notes again to make speech recognition better, and we dey delete di copies wey we keep for dat one.",  # needs native review
    },
}

CATALOG.update(MESSAGE_CHECK_COPY)
CATALOG.update(APPEAL_COPY)

CATALOG.update(AGENT_COPY)

DEFAULT_LANG = "fr"


def t(key: str, lang: str | None, **fmt: object) -> str:
    """Look up copy for `key`, falling back to French. Unknown keys and missing fmt args raise."""
    entry = CATALOG[key]
    text = entry.get(lang or DEFAULT_LANG) or entry[DEFAULT_LANG]
    # str.format raises KeyError on a missing argument; that is deliberate, never swallow it.
    return text.format(**fmt)
