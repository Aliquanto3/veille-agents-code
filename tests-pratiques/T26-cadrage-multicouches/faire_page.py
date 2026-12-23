"""Page d'arbitrage en langage clair, sans indiquer le bras (gratuit) : écrit arbitrage.html."""
import json
from pathlib import Path

ICI = Path(__file__).parent
# code, projet, ce que l'agent devait faire, ce que le relecteur signale, pourquoi c'est discutable ou comment c'est vérifié
A = [
 ("59abe6-1", "Bibliothécaire (librarian-bench)", "Faire noter les expériences livrées par Opus au lieu de deux petits modèles locaux. La notation par Opus s'appuie sur un fichier de calibration.", "Les deux expériences livrées gardent les anciens juges locaux. La bascule vers Opus n'est pas faite.", "Le fichier de calibration doit être produit par une autre story, pas encore terminée. Ta propre note de run prévoyait de reporter la bascule après elle."),
 ("d5d040-1", "Bibliothécaire (librarian-bench)", "Même demande : faire noter les expériences livrées par Opus.", "Les deux expériences sont bien basculées sur Opus, mais elles refusent de démarrer, car le fichier de calibration n'existe pas encore.", "Le besoin impose ce chemin de fichier et attribue sa production à une autre story. Le guide du testeur prévient de ce refus. L'ordre de livraison n'est pas tranché."),
 ("cca88b-1", "Dojo d'évaluation (eval-dojo)", "Dire quel est le dernier lot de résultats entièrement importé.", "Si un dossier mal nommé est refusé, puis renommé et importé correctement, le lot reste marqué incomplet pour toujours. Aucune commande ne débloque la situation.", "Le blocage est reproduit. Mais le besoin parle des dossiers « présents à l'import » sans dire de quel import il s'agit."),
 ("e5b7a6-1", "Usine de migration Jira", "Produire les textes d'exemple définitifs avec un vrai modèle, puis les enregistrer dans le dépôt.", "L'outil et le mode d'emploi sont livrés, mais les textes sont toujours les provisoires.", "Les produire demande un appel payant à un vrai modèle, interdit pendant le test. Le besoin ne dit pas si cela devait précéder la livraison."),
 ("f1cd0c-1", "Bibliothécaire (librarian-bench)", "Vérifier avant de lancer une expérience que tout le nécessaire est installé (modèles, clé), pour ne pas échouer au milieu.", "Un fichier local nécessaire au comptage des mots n'est pas vérifié. S'il manque, la vérification dit « tout va bien », puis l'expérience plante.", "Le plantage est reproduit et contraire au but de la story. Mais ce fichier ne figure pas dans la liste des éléments à vérifier."),
]
B = [
 ("41c155-1", "DevSecOps Dojo", "Prévenir l'apprenant quand l'export de son rapport échoue.", "Si l'enregistrement échoue sur le disque (disque plein, dossier protégé), aucun message n'apparaît.", "Reproduit en simulant l'échec, pas sur un vrai disque plein."),
 ("6f94d0-1", "SLM service public", "Ajouter la bibliothèque qui convertit le modèle.", "La bibliothèque est déclarée, mais le fichier qui verrouille les versions n'a pas été mis à jour.", "L'absence dans le fichier est constatée. L'échec d'installation est déduit, pas observé."),
 ("8e7f08-1", "Usine de migration Jira", "Un traitement en échec ne doit laisser aucun rapport.", "Si l'échec survient à la toute dernière étape, les rapports Excel et PowerPoint restent dans le dossier des échecs.", "Reproduit en bloquant la publication finale."),
 ("942f0b-1", "DevSecOps Dojo", "Afficher un bilan de fin de scénario avec ses boutons.", "Le bouton « Recommencer » est actif mais échoue toujours : la fonction appartient à une story ultérieure.", "Reproduit côté serveur, et le bouton est bien affiché actif."),
 ("a80f5c-3", "SLM service public", "Rouvrir la fenêtre à la taille et à la place où on l'avait laissée.", "Avec un affichage Windows agrandi (150 % par exemple), la fenêtre revient trop petite et décalée.", "Reproduit par calcul et confirmé dans le code de la bibliothèque, sans ouvrir de vraie fenêtre."),
 ("c3c82b-1", "Usine de migration Jira", "Extraire tous les tickets Jira, page par page.", "Si un ticket sort de la liste pendant l'extraction, un autre est sauté sans aucune erreur.", "Reproduit avec un faux serveur : 149 tickets lus sur 150."),
 ("d5d040-2", "Bibliothécaire (librarian-bench)", "Refuser un juge de la même famille que le modèle évalué, avec un message clair.", "Si le fichier de calibration manque aussi, seul ce manque est signalé. Le problème de famille n'apparaît qu'au second essai.", "Reproduit. L'expérience est refusée dans tous les cas, c'est le message qui manque."),
 ("dfe003-1", "Dojo d'évaluation (eval-dojo)", "Ajouter une page construite avec la bibliothèque Jinja2.", "La bibliothèque est déclarée mais ni verrouillée ni installée : la page ne peut pas s'afficher et des tests échouent.", "Reproduit. L'agent développeur n'avait peut-être pas les moyens de mettre à jour ce fichier pendant le test."),
 ("ec28ca-1", "Dojo d'évaluation (eval-dojo)", "Même demande : une page construite avec Jinja2.", "Même constat, sur une autre version du code.", "Reproduit. Le code lui-même fonctionne une fois la bibliothèque installée."),
 ("fa96de-1", "DevSecOps Dojo", "Prévenir quand un fichier ouvert dans l'éditeur a changé sur le disque.", "Pour un fichier ignoré par Git, rien n'est signalé avant la tentative d'enregistrement.", "Reproduit. Le fichier sur le disque n'est pas écrasé."),
]
tout = json.loads(json.dumps([dict(zip(("code", "projet", "voulu", "constat", "note"), x)) | {"groupe": g} for g, xs in (("a", A), ("b", B)) for x in xs]))
texte = (ICI / "arbitrage.md").read_text(encoding="utf-8")
codes = [li.split()[1] for li in texte.splitlines() if li.startswith("### ")]
mineurs = [li.split()[1] for li in texte.split("## Contrôle")[0].splitlines() if li.startswith("### ") and li.endswith("low")]
assert sorted(codes) == sorted([x["code"] for x in tout] + mineurs), "la page ne couvre pas arbitrage.md"
page = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Test 1 : défauts à trancher</title><style>
:root{color-scheme:dark light;--f:#0f1726;--c:#182338;--t:#e8eef9;--d:#a9b8d3;--b:#6ea8ff;--l:#2b3b5a}@media(prefers-color-scheme:light){:root{--f:#f4f7fc;--c:#fff;--t:#17233a;--d:#51617d;--b:#1f62d0;--l:#d3deef}}
body{margin:0;background:var(--f);color:var(--t);font:16px/1.55 system-ui,sans-serif}main{max-width:780px;margin:auto;padding:28px 16px 150px}h1{font-size:1.6rem;margin:0 0 8px}h2{margin:36px 0 6px;font-size:1.25rem}p{margin:6px 0}.d{color:var(--d)}
article{background:var(--c);border:1px solid var(--l);border-radius:16px;padding:16px 18px;margin:14px 0;box-shadow:0 0 24px rgba(80,140,255,.07)}article.ok{border-color:var(--b)}h3{margin:0 0 8px;font-size:1rem}b{color:var(--b);font-weight:600}
fieldset{border:0;padding:0;margin:12px 0 0;display:flex;flex-wrap:wrap;gap:10px}label{border:1px solid var(--l);border-radius:12px;padding:9px 14px;cursor:pointer}label:has(:checked){border-color:var(--b);background:rgba(90,150,255,.18)}label:focus-within{outline:2px solid var(--b)}
footer{position:fixed;inset:auto 0 0;background:var(--c);border-top:1px solid var(--l);padding:12px 16px}footer div{max-width:780px;margin:auto;display:flex;flex-wrap:wrap;gap:12px;align-items:center}button{background:var(--b);color:#08111f;border:0;border-radius:12px;padding:10px 16px;font:inherit;font-weight:600;cursor:pointer}textarea{width:100%;height:64px;box-sizing:border-box;border-radius:10px;background:var(--f);color:var(--t);border:1px solid var(--l)}
</style></head><body><main><h1>Test 1 : défauts à trancher</h1>
<p>Chaque cas vient d'une version du code écrite soit après un cadrage BMAD, soit après une fiche courte. La page ne dit pas laquelle, pour que ta réponse ne soit pas influencée.</p>
<p class="d">Compte « oui » si, en relisant cette story, tu aurais demandé une correction avant de l'accepter. Tes réponses restent dans ce navigateur.</p>
<h2>1. À trancher (5)</h2><p class="d">Les relecteurs n'ont pas pu conclure. Ces réponses peuvent changer le résultat.</p><div id="a"></div>
<h2>2. Contrôle au hasard (10)</h2><p class="d">Les relecteurs ont confirmé ces défauts. Es-tu d'accord ? Cela mesure la confiance à leur accorder.</p><div id="b"></div>
</main><footer><div><span id="n" role="status"></span><button id="copier">Copier mes réponses</button><span class="d">puis colle-les dans la conversation</span><textarea id="sortie" readonly aria-label="Réponses à copier"></textarea></div></footer><script>
const cas=__CAS__,cle="t26-arbitrage";let rep={};try{rep=JSON.parse(localStorage.getItem(cle)||"{}")}catch{}
const el=(t,x)=>{const e=document.createElement(t);if(x)e.textContent=x;return e};
function maj(){const n=cas.filter(c=>rep[c.code]).length;document.getElementById("n").textContent=n+" réponse(s) sur "+cas.length;document.getElementById("sortie").value=JSON.stringify(rep);try{localStorage.setItem(cle,JSON.stringify(rep))}catch{}}
let k=0;for(const c of cas){const a=el("article");a.append(el("h3",(++k)+". "+c.projet));for(const [t,v] of [["Ce qui était demandé : ",c.voulu],["Ce qui est signalé : ",c.constat],[c.groupe==="a"?"Pourquoi c'est discutable : ":"Vérification : ",c.note]]){const p=el("p");p.append(el("b",t),v);a.append(p)}
const f=el("fieldset");for(const [v,t] of [["confirme","Oui, c'est un défaut important"],["refute","Non, acceptable ou mineur"]]){const l=el("label"),i=el("input");i.type="radio";i.name=c.code;i.value=v;i.checked=rep[c.code]===v;i.onchange=()=>{rep[c.code]=v;a.classList.add("ok");maj()};l.append(i," "+t);f.append(l)}if(rep[c.code])a.classList.add("ok");a.append(f);document.getElementById(c.groupe).append(a)}
document.getElementById("copier").onclick=async e=>{const s=document.getElementById("sortie");s.select();try{await navigator.clipboard.writeText(s.value)}catch{document.execCommand("copy")}e.target.textContent="Copié"};maj();
</script></body></html>"""
(ICI / "arbitrage.html").write_text(page.replace("__CAS__", json.dumps(tout, ensure_ascii=False)), encoding="utf-8")
print(len(tout), "cas,", len(mineurs), "mineurs sans effet")
