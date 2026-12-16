import json
import os
from datetime import date


def load_scores():
    if not os.path.exists("scores.json"):
        return []
    try:
        with open("scores.json", "r") as file:
            return json.load(file)
    except:
        return []
def save_scores(name,score):
    scores = load_scores()

    found = False
    for entry in scores:
        if entry["name"] == name:
            entry["score"] = score
            found = True
            break
    if not found:
        new_entry = {
            "name" : name,
            "score": score,
            "date" : str(date.today())
        }
        scores.append(new_entry)

        #sort by score have top 5
    scores = sorted(scores, key=lambda x: x["score"], reverse=True)[:5]

    for i, entry in enumerate(scores):
        entry["rank"] = f"{i+1}"

        with open("scores.json", "w") as file:
            json.dump(scores, file, indent=4)
