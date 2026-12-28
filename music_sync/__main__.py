import logging
import os
import sys

from .config import settings
from .state import initialize

MESSAGES = {
    "checked": (0, "Réglages valides"),
    "created": (0, "État créé"),
    "ready": (0, "État reconnu"),
    "usage": (2, "Commande attendue"),
    "directory": (2, "Dossier privé invalide"),
    "interval": (2, "Intervalle invalide"),
    "invalid_state": (3, "État inconnu ou incompatible"),
    "storage": (3, "Stockage occupé ou inaccessible"),
}


def main(args):
    operation = "unknown"
    reason = "usage"
    if args in (["check"], ["init"]):
        operation = args[0]
        try:
            directory, interval = settings(os.environ)
        except ValueError as error:
            reason = error.args[0]
        else:
            reason = "checked" if operation == "check" else initialize(directory)

    code, label = MESSAGES[reason]
    if reason == "checked":
        label += " " + interval
    logging.basicConfig(format="%(message)s", level=logging.INFO)
    logging.log(logging.ERROR if code else logging.INFO, "%s %s %s %s",
                operation, "échec" if code else "succès", reason, label)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
