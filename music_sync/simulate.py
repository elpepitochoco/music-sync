from collections import Counter
import sys

from .sync import Approval, Entry, Inventory, Reading, Session


LABELS = {
    "add": "Ajouter · source disponible",
    "keep": "Conserver · copie valide",
    "wait_absence": "Confirmer plus tard · absence à confirmer",
    "blocked": "Suspendre · accord nécessaire",
    "propose_removal": "Proposer le retrait · absence confirmée",
    "wait_source": "Attendre · source manquante",
}


REFUSALS = {
    "playlist_changed": "Changement de playlist",
    "partial": "Relevé partiel",
    "unavailable": "Accès impossible",
    "inconsistent": "Relevé incohérent",
    "already_seen": "Cycle déjà traité",
    "conflict": "Conflit de cycle",
}


def show(session, reading, inventory, approval=None):
    report = session.step(reading, inventory, approval=approval)
    if report.reason in REFUSALS:
        print(f"{REFUSALS[report.reason]} · aucune action")
        return
    titles = len(session.tracking.counts)
    print(f"\n{reading.at} s · {reading.total} occurrence{'s' if reading.total > 1 else ''}, "
          f"{titles} titre{'s' if titles > 1 else ''}")
    reasons = {"mass": "Pertes massives", "empty": "Sélection vide", "approved": "Accord confirmé"}
    if report.reason in reasons:
        count = len(report.losses)
        summary = f"{reasons[report.reason]} · {count} perte{'s' if count > 1 else ''}"
        print(f"{summary} · {', '.join(report.losses)}" if count else summary)
    for key, action in report.decisions.items():
        label = LABELS[action]
        if inventory.copies.get(key) == "protected":
            label = "Conserver · cible protégée"
        elif action == "keep" and key not in inventory.copies:
            label = "Conserver · aucune copie à retirer"
        print(f"  {key} · {label}")
    for action, count in sorted(Counter(report.decisions.values()).items()):
        print(f"  {LABELS[action].split(' ·')[0]} = {count}")


def main(args):
    if args:
        print("Simulation sans argument attendue.", file=sys.stderr)
        return 2

    print("Simulation hors ligne · Doublons et sources")
    session = Session()
    entries = tuple(Entry(key, "Exemple") for key in "AAB")
    show(session, Reading("one", "P", 0, "complete", 3, entries), Inventory({"A"}))
    show(session, Reading("two", "P", 1800, "complete", 3, entries),
         Inventory({"A", "B"}, {"A": "managed"}))
    print("\nSimulation hors ligne · Protection des retraits")
    session = Session()
    copies = Inventory(copies=dict.fromkeys("ABCDE", "managed"))
    initial = tuple(Entry(key) for key in "ABCDE")
    session.step(Reading("start", "P", 0, "complete", 5, initial), copies)
    show(session, Reading("loss", "P", 0, "complete", 1, (Entry("E"),)), copies)
    show(session, Reading("review", "P", 1800, "complete", 1, (Entry("E"),)), copies,
         Approval("P", set("ABCD"), "loss"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
