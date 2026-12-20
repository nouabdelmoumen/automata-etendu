import json
from xml.etree import ElementTree as ET


class AnimationMixin:

    def animate(self, word: str) -> str:
        """
        Génère une animation HTML interactive de la lecture
        d'un mot par un automate fini déterministe.

        :param word: Mot à lire.

        Préconditions :
            - word est une chaîne de caractères.
            - Graphviz est installé et accessible.

        Postconditions :
            - Retourne un document HTML autonome.
            - L'automate original reste inchangé.

        Complexité temporelle : O(S + n + m).
        Complexité spatiale : O(S + n + m).

        Avec n le nombre d'états, m la longueur du mot
        et S la taille du SVG, hors coût de génération
        du SVG et de tri des états.
        """

        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne de caractères.")

        state_ids = self._visualisation_state_ids()
        trace = self.execution_trace(word)

        # 1. Construction des étapes de l'animation.

        steps = [{
            "state": state_ids[self.initial_state],
            "edge": None,
            "position": 0
        }]

        for index, (source, symbol, target) in enumerate(trace):
            steps.append({
                "state": state_ids[target],
                "edge": (
                    f"{state_ids[source]}->{state_ids[target]}"
                ),
                "position": index + 1
            })

        # 2. Détermination du résultat de la reconnaissance.

        current = trace[-1][2] if trace else self.initial_state

        accepted = (
            len(trace) == len(word)
            and current in self.final_states
        )

        # 3. Récupération du SVG.

        svg_root = ET.fromstring(self.svg())

        ET.register_namespace(
            "", "http://www.w3.org/2000/svg"
        )

        svg = ET.tostring(svg_root, encoding="unicode")

        # 4. Sérialisation des données.

        data = json.dumps({
            "word": word,
            "steps": steps,
            "accepted": accepted
        }, ensure_ascii=True).replace("<", "\\u003c")

        # 5. Construction du document HTML.

        return (
            """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Animation de l'automate</title>

<style>
    body {
        font-family: Arial, sans-serif;
        text-align: center;
        background: #f5f5f5;
        padding: 30px;
    }

    #automaton {
        background: white;
        padding: 30px;
        border-radius: 10px;
        overflow: auto;
    }

    #word {
        font-size: 24px;
        margin: 20px;
    }

    .symbol {
        display: inline-block;
        padding: 8px;
        margin: 3px;
        border: 1px solid #ccc;
        border-radius: 5px;
    }

    .read {
        background: #bbf7d0;
    }

    .current {
        background: #fde68a;
    }

    .active-node ellipse,
    .active-node polygon {
        fill: #bbf7d0;
        stroke: #15803d;
        stroke-width: 3;
    }

    .active-edge path {
        stroke: #2563eb;
        stroke-width: 3;
    }

    .active-edge polygon {
        fill: #2563eb;
        stroke: #2563eb;
    }

    button {
        padding: 10px 18px;
        margin: 5px;
        cursor: pointer;
    }

    #status {
        font-weight: bold;
        margin: 20px;
    }
</style>
</head>

<body>

<h1>Animation de l'automate</h1>
<div id="word"></div>
<div id="automaton">
"""
            + svg
            + """
</div>

<p id="progress"></p>
<p id="status"></p>

<button onclick="reset()">Recommencer</button>
<button onclick="previous()">Précédent</button>
<button onclick="next()">Suivant</button>
<button onclick="play()">Lecture</button>
<button onclick="pause()">Pause</button>

<script>
const data = """
            + data
            + """;

let position = 0;
let timer = null;

const nodes = document.querySelectorAll(
    "#automaton g.node"
);

const edges = document.querySelectorAll(
    "#automaton g.edge"
);

function update() {
    const step = data.steps[position];

    // Mise en évidence de l'état courant.

    nodes.forEach(node => {
        const title = node.querySelector("title");

        node.classList.toggle(
            "active-node",
            title.textContent === step.state
        );
    });

    // Mise en évidence de la transition empruntée.

    edges.forEach(edge => {
        const title = edge.querySelector("title");

        edge.classList.toggle(
            "active-edge",
            title.textContent === step.edge
        );
    });

    // Affichage des symboles du mot.

    const wordElement = document.getElementById("word");
    wordElement.replaceChildren();

    const symbols = Array.from(data.word);

    if (symbols.length === 0) {
        wordElement.textContent = "ε";
    }

    symbols.forEach((symbol, index) => {
        const span = document.createElement("span");

        span.textContent = symbol;
        span.classList.add("symbol");

        if (index < step.position) {
            span.classList.add("read");
        } else if (index === step.position) {
            span.classList.add("current");
        }

        wordElement.appendChild(span);
    });

    // Affichage de la progression.

    document.getElementById("progress").textContent =
        "Symboles lus : " + step.position
        + " / " + symbols.length;

    const status = document.getElementById("status");

    if (position === data.steps.length - 1) {
        status.textContent = data.accepted
            ? "Mot accepté"
            : "Mot rejeté";

        status.style.color = data.accepted
            ? "green"
            : "red";

        pause();
    } else {
        status.textContent = "Lecture en cours...";
        status.style.color = "black";
    }
}

function next() {
    if (position < data.steps.length - 1) {
        position++;
        update();
    }
}

function previous() {
    pause();

    if (position > 0) {
        position--;
        update();
    }
}

function reset() {
    pause();
    position = 0;
    update();
}

function play() {
    if (timer !== null) {
        return;
    }

    if (position === data.steps.length - 1) {
        reset();
    }

    if (data.steps.length > 1) {
        timer = setInterval(next, 800);
    }
}

function pause() {
    clearInterval(timer);
    timer = null;
}

update();
</script>

</body>
</html>
"""
        )