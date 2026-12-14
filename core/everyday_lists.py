# Curated "everyday" sample lists — the four lists of about 50 words offered in the app's
# Essentials screen (Common Words, Common Verbs, Irregular Verbs, Food) —
# as static, hand-written tables. Nothing here is generated at request time:
# adding one of these lists is instant, free, and identical for every user, and
# the content can be reviewed once instead of changing on every generation.
#
# Each row is one concept written in the four supported languages, in the
# order (English, Spanish, French, Portuguese). Any language pair is assembled from the
# matching two columns (see everyday_pairs), so a Spanish -> French list pairs
# the Spanish and French columns directly.
#
# A cell is a plain word, or "word|note". A note only appears in the English
# column, where one English word can stand for several (to be -> ser / estar),
# and it is shown only when English is the SOURCE side ("to be (permanent)");
# when English is the target the answer is just "to be". Verbs are infinitives
# ("to speak" in English; the bare infinitive otherwise). No article on nouns.
#
# Common Verbs holds only verbs that are regular in all four languages (so
# one table serves any pair): predictable spelling changes such as -ger or -car
# are fine, but no stem-changing or irregular verb. The irregular ones live in
# IRREGULAR_VERBS.
#
# Two concepts can share a word in another language (ser and estar are both
# "être"); everyday_pairs keeps only the first, so a list never repeats a
# target word.
#
# Spanish is Spain Spanish throughout: where the two varieties differ the Spain
# form is used (coche, ordenador, zumo, ternera, patata, melocotón, gamba,
# plátano, tarta), as chosen by the reviewer. Portuguese is European
# Portuguese (sumo, gelado, bolacha, ananás, partilhar, pequeno-almoço).

COMMON_WORDS = [
    ("house", "casa", "maison", "casa"),
    ("dog", "perro", "chien", "cão"),
    ("cat", "gato", "chat", "gato"),
    ("book", "libro", "livre", "livro"),
    ("table", "mesa", "table", "mesa"),
    ("chair", "silla", "chaise", "cadeira"),
    ("water", "agua", "eau", "água"),
    ("food", "comida", "nourriture", "comida"),
    ("school", "escuela", "école", "escola"),
    ("friend", "amigo", "ami", "amigo"),
    ("family", "familia", "famille", "família"),
    ("car", "coche", "voiture", "carro"),
    ("city", "ciudad", "ville", "cidade"),
    ("country", "país", "pays", "país"),
    ("day", "día", "jour", "dia"),
    ("night", "noche", "nuit", "noite"),
    ("week", "semana", "semaine", "semana"),
    ("month", "mes", "mois", "mês"),
    ("year", "año", "an", "ano"),
    ("money", "dinero", "argent", "dinheiro"),
    ("job", "trabajo", "emploi", "emprego"),
    ("door", "puerta", "porte", "porta"),
    ("window", "ventana", "fenêtre", "janela"),
    ("street", "calle", "rue", "rua"),
    ("park", "parque", "parc", "parque"),
    ("beach", "playa", "plage", "praia"),
    ("mountain", "montaña", "montagne", "montanha"),
    ("river", "río", "rivière", "rio"),
    ("sea", "mar", "mer", "mar"),
    ("sky", "cielo", "ciel", "céu"),
    ("sun", "sol", "soleil", "sol"),
    ("moon", "luna", "lune", "lua"),
    ("star", "estrella", "étoile", "estrela"),
    ("tree", "árbol", "arbre", "árvore"),
    ("flower", "flor", "fleur", "flor"),
    ("fruit", "fruta", "fruit", "fruta"),
    ("phone", "teléfono", "téléphone", "telefone"),
    ("computer", "ordenador", "ordinateur", "computador"),
    ("music", "música", "musique", "música"),
    ("movie", "película", "film", "filme"),
    ("letter", "carta", "lettre", "carta"),
    ("picture", "imagen", "image", "imagem"),
    ("key", "llave", "clé", "chave"),
    ("clothing", "ropa", "vêtements", "roupa"),
    ("shoe", "zapato", "chaussure", "sapato"),
    ("hat", "sombrero", "chapeau", "chapéu"),
    ("shirt", "camisa", "chemise", "camisa"),
    ("clock", "reloj", "horloge", "relógio"),
    ("bridge", "puente", "pont", "ponte"),
    ("garden", "jardín", "jardin", "jardim"),
]

COMMON_VERBS = [
    ("to speak", "hablar", "parler", "falar"),
    ("to eat", "comer", "manger", "comer"),
    ("to arrive", "llegar", "arriver", "chegar"),
    ("to look for", "buscar", "chercher", "procurar"),
    ("to carry", "llevar", "porter", "levar"),
    ("to leave|behind", "dejar", "laisser", "deixar"),
    ("to call", "llamar", "appeler", "chamar"),
    ("to create", "crear", "créer", "criar"),
    ("to work", "trabajar", "travailler", "trabalhar"),
    ("to study", "estudiar", "étudier", "estudar"),
    ("to walk", "caminar", "marcher", "caminhar"),
    ("to finish", "terminar", "finir", "terminar"),
    ("to sell", "vender", "vendre", "vender"),
    ("to love", "amar", "aimer", "amar"),
    ("to sing", "cantar", "chanter", "cantar"),
    ("to dance", "bailar", "danser", "dançar"),
    ("to watch", "mirar", "regarder", "olhar"),
    ("to listen", "escuchar", "écouter", "escutar"),
    ("to use", "utilizar", "utiliser", "utilizar"),
    ("to visit", "visitar", "visiter", "visitar"),
    ("to cook", "cocinar", "cuisiner", "cozinhar"),
    ("to swim", "nadar", "nager", "nadar"),
    ("to travel", "viajar", "voyager", "viajar"),
    ("to forget", "olvidar", "oublier", "esquecer"),
    ("to help", "ayudar", "aider", "ajudar"),
    ("to wait", "esperar", "attendre", "esperar"),
    ("to answer", "responder", "répondre", "responder"),
    ("to enter", "entrar", "entrer", "entrar"),
    ("to change", "cambiar", "changer", "mudar"),
    ("to explain", "explicar", "expliquer", "explicar"),
    ("to prepare", "preparar", "préparer", "preparar"),
    ("to wash", "lavar", "laver", "lavar"),
    ("to decide", "decidir", "décider", "decidir"),
    ("to teach", "enseñar", "enseigner", "ensinar"),
    ("to ask|a question", "preguntar", "demander", "perguntar"),
    ("to spend|time", "pasar", "passer", "passar"),
    ("to cry", "llorar", "pleurer", "chorar"),
    ("to cut", "cortar", "couper", "cortar"),
    ("to share", "compartir", "partager", "partilhar"),
    ("to fill", "llenar", "remplir", "encher"),
]

IRREGULAR_VERBS = [
    ("to be|permanent", "ser", "être", "ser"),
    ("to be|state or location", "estar", "être", "estar"),
    ("to have", "tener", "avoir", "ter"),
    ("to obtain", "obtener", "obtenir", "obter"),
    ("to go", "ir", "aller", "ir"),
    ("to do|or to make", "hacer", "faire", "fazer"),
    ("to be able to", "poder", "pouvoir", "poder"),
    ("to want", "querer", "vouloir", "querer"),
    ("to know|a fact", "saber", "savoir", "saber"),
    ("to know|a person", "conocer", "connaître", "conhecer"),
    ("to say|or to tell", "decir", "dire", "dizer"),
    ("to see", "ver", "voir", "ver"),
    ("to come", "venir", "venir", "vir"),
    ("to put", "poner", "mettre", "pôr"),
    ("to leave|go out", "salir", "sortir", "sair"),
    ("to sleep", "dormir", "dormir", "dormir"),
    ("to feel", "sentir", "sentir", "sentir"),
    ("to serve", "servir", "servir", "servir"),
    ("to write", "escribir", "écrire", "escrever"),
    ("to read", "leer", "lire", "ler"),
    ("to drive", "conducir", "conduire", "conduzir"),
    ("to be born", "nacer", "naître", "nascer"),
    ("to die", "morir", "mourir", "morrer"),
    ("to run", "correr", "courir", "correr"),
    ("to drink", "beber", "boire", "beber"),
    ("to believe", "creer", "croire", "crer"),
    ("to live", "vivir", "vivre", "viver"),
    ("to follow", "seguir", "suivre", "seguir"),
    ("to laugh", "reír", "rire", "rir"),
    ("to fear", "temer", "craindre", "temer"),
    ("to paint", "pintar", "peindre", "pintar"),
    ("to reach", "alcanzar", "atteindre", "alcançar"),
    ("to solve", "resolver", "résoudre", "resolver"),
    ("to sew", "coser", "coudre", "coser"),
    ("to defeat", "vencer", "vaincre", "vencer"),
    ("to convince", "convencer", "convaincre", "convencer"),
    ("to receive", "recibir", "recevoir", "receber"),
    ("to offer", "ofrecer", "offrir", "oferecer"),
    ("to be worth", "valer", "valoir", "valer"),
    ("to send", "enviar", "envoyer", "enviar"),
    ("to build", "construir", "construire", "construir"),
    ("to destroy", "destruir", "détruire", "destruir"),
    ("to produce", "producir", "produire", "produzir"),
    ("to translate", "traducir", "traduire", "traduzir"),
    ("to bring", "traer", "apporter", "trazer"),
    ("to fall", "caer", "tomber", "cair"),
    ("to hear", "oír", "entendre", "ouvir"),
    ("to choose", "elegir", "choisir", "escolher"),
    ("to ask for", "pedir", "demander", "pedir"),
    ("to repeat", "repetir", "répéter", "repetir"),
]

FOOD = [
    ("apple", "manzana", "pomme", "maçã"),
    ("bread", "pan", "pain", "pão"),
    ("milk", "leche", "lait", "leite"),
    ("coffee", "café", "café", "café"),
    ("egg", "huevo", "œuf", "ovo"),
    ("meat", "carne", "viande", "carne"),
    ("fish", "pescado", "poisson", "peixe"),
    ("fruit", "fruta", "fruit", "fruta"),
    ("vegetable", "verdura", "légume", "legume"),
    ("juice", "zumo", "jus", "sumo"),
    ("rice", "arroz", "riz", "arroz"),
    ("pasta", "pasta", "pâtes", "massa"),
    ("cheese", "queso", "fromage", "queijo"),
    ("butter", "mantequilla", "beurre", "manteiga"),
    ("sugar", "azúcar", "sucre", "açúcar"),
    ("salt", "sal", "sel", "sal"),
    ("pepper", "pimienta", "poivre", "pimenta"),
    ("oil", "aceite", "huile", "óleo"),
    ("soup", "sopa", "soupe", "sopa"),
    ("salad", "ensalada", "salade", "salada"),
    ("chicken", "pollo", "poulet", "frango"),
    ("beef", "ternera", "bœuf", "carne de vaca"),
    ("pork", "cerdo", "porc", "carne de porco"),
    ("ham", "jamón", "jambon", "presunto"),
    ("sausage", "salchicha", "saucisse", "salsicha"),
    ("shrimp", "gamba", "crevette", "camarão"),
    ("potato", "patata", "pomme de terre", "batata"),
    ("tomato", "tomate", "tomate", "tomate"),
    ("onion", "cebolla", "oignon", "cebola"),
    ("garlic", "ajo", "ail", "alho"),
    ("carrot", "zanahoria", "carotte", "cenoura"),
    ("lettuce", "lechuga", "laitue", "alface"),
    ("banana", "plátano", "banane", "banana"),
    ("orange", "naranja", "orange", "laranja"),
    ("lemon", "limón", "citron", "limão"),
    ("strawberry", "fresa", "fraise", "morango"),
    ("grape", "uva", "raisin", "uva"),
    ("watermelon", "sandía", "pastèque", "melancia"),
    ("pineapple", "piña", "ananas", "ananás"),
    ("peach", "melocotón", "pêche", "pêssego"),
    ("nut", "nuez", "noix", "noz"),
    ("honey", "miel", "miel", "mel"),
    ("jam", "mermelada", "confiture", "compota"),
    ("cake", "tarta", "gâteau", "bolo"),
    ("cookie", "galleta", "biscuit", "bolacha"),
    ("chocolate", "chocolate", "chocolat", "chocolate"),
    ("ice cream", "helado", "glace", "gelado"),
    ("wine", "vino", "vin", "vinho"),
    ("beer", "cerveza", "bière", "cerveja"),
    ("tea", "té", "thé", "chá"),
]

EVERYDAY_CATEGORIES = {
    "common_words": COMMON_WORDS,
    "common_verbs": COMMON_VERBS,
    "irregular_verbs": IRREGULAR_VERBS,
    "food": FOOD,
}

_COLUMN = {"English": 0, "Spanish": 1, "French": 2, "Portuguese": 3}


def _split(cell):
    word, _, note = cell.partition("|")
    return word, note or None


def is_everyday_category(category_key):
    return category_key in EVERYDAY_CATEGORIES


def everyday_pairs(category_key, source_language, target_language):
    """
    One everyday list in the app's own pair shape, for any pair of the four
    supported languages. The target is the bare word; the source is the word,
    with its note in parentheses when it has one ("to be (permanent)").
    Rows whose target word repeats an earlier row's are dropped, so a list
    never asks for the same answer twice. Returns None for an unknown category
    or an unsupported language.
    """
    rows = EVERYDAY_CATEGORIES.get(category_key)
    if rows is None or source_language not in _COLUMN or target_language not in _COLUMN:
        return None
    s, t = _COLUMN[source_language], _COLUMN[target_language]
    seen, pairs = set(), []
    for row in rows:
        source_word, source_note = _split(row[s])
        target_word, _ = _split(row[t])
        key = target_word.lower()
        if key in seen:
            continue
        seen.add(key)
        source = f"{source_word} ({source_note})" if source_note else source_word
        pairs.append({"source word": source, "target word": target_word})
    return pairs
