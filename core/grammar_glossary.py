# The shared vocabulary behind grammar-list labels. A grammar row stores a
# "kind" (subject pronoun, preposition, ...) and a few "tags" (1st person,
# singular, informal, ...) as English keys; this glossary says how each is
# written in every supported native language, so a learner reads the label in
# their own language. Row-specific meanings live on the row itself (they can't
# be shared). The Spanish, French and Portuguese entries are model-drafted and have not
# been reviewed by a native speaker yet.

GLOSSARY = {
    "subject pronoun": {"Spanish": "pronombre sujeto", "French": "pronom sujet", "Portuguese": "pronome pessoal sujeito"},
    "1st person": {"Spanish": "1.ª persona", "French": "1re personne", "Portuguese": "1.ª pessoa"},
    "2nd person": {"Spanish": "2.ª persona", "French": "2e personne", "Portuguese": "2.ª pessoa"},
    "3rd person": {"Spanish": "3.ª persona", "French": "3e personne", "Portuguese": "3.ª pessoa"},
    "singular": {"Spanish": "singular", "French": "singulier", "Portuguese": "singular"},
    "plural": {"Spanish": "plural", "French": "pluriel", "Portuguese": "plural"},
    "masculine": {"Spanish": "masculino", "French": "masculin", "Portuguese": "masculino"},
    "feminine": {"Spanish": "femenino", "French": "féminin", "Portuguese": "feminino"},
    "masculine or mixed group": {"Spanish": "masculino o grupo mixto", "French": "masculin ou groupe mixte", "Portuguese": "masculino ou grupo misto"},
    "informal": {"Spanish": "informal", "French": "familier", "Portuguese": "informal"},
    "formal": {"Spanish": "formal", "French": "formel", "Portuguese": "formal"},
    "informal (Spain)": {"Spanish": "informal (España)", "French": "familier (Espagne)", "Portuguese": "informal (Espanha)"},
    "preposition": {"Spanish": "preposición", "French": "préposition", "Portuguese": "preposição"},
    "prepositional phrase": {"Spanish": "locución preposicional", "French": "locution prépositive", "Portuguese": "locução prepositiva"},
    "coordinating conjunction": {"Spanish": "conjunción coordinante", "French": "conjonction de coordination", "Portuguese": "conjunção coordenativa"},
    "subordinating conjunction": {"Spanish": "conjunción subordinante", "French": "conjonction de subordination", "Portuguese": "conjunção subordinativa"},
    "possessive adjective": {"Spanish": "adjetivo posesivo", "French": "adjectif possessif", "Portuguese": "adjetivo possessivo"},
    "interrogative adverb": {"Spanish": "adverbio interrogativo", "French": "adverbe interrogatif", "Portuguese": "advérbio interrogativo"},
    "interrogative pronoun": {"Spanish": "pronombre interrogativo", "French": "pronom interrogatif", "Portuguese": "pronome interrogativo"},
    "interrogative quantifier": {"Spanish": "cuantificador interrogativo", "French": "quantifieur interrogatif", "Portuguese": "quantificador interrogativo"},
    "interrogative adjective": {"Spanish": "adjetivo interrogativo", "French": "adjectif interrogatif", "Portuguese": "adjetivo interrogativo"},
    "interrogative pronoun or determiner": {"Spanish": "pronombre o determinante interrogativo", "French": "pronom ou déterminant interrogatif", "Portuguese": "pronome ou determinante interrogativo"},
    "interrogative determiner": {"Spanish": "determinante interrogativo", "French": "déterminant interrogatif", "Portuguese": "determinante interrogativo"},
    "interrogative phrase": {"Spanish": "locución interrogativa", "French": "locution interrogative", "Portuguese": "locução interrogativa"},
    "relative pronoun": {"Spanish": "pronombre relativo", "French": "pronom relatif", "Portuguese": "pronome relativo"},
    "relative adjective": {"Spanish": "adjetivo relativo", "French": "adjectif relatif", "Portuguese": "adjetivo relativo"},
    "relative adverb": {"Spanish": "adverbio relativo", "French": "adverbe relatif", "Portuguese": "advérbio relativo"},
    "relative determiner": {"Spanish": "determinante relativo", "French": "déterminant relatif", "Portuguese": "determinante relativo"},
    "negative adverb": {"Spanish": "adverbio negativo", "French": "adverbe négatif", "Portuguese": "advérbio negativo"},
    "negative pronoun": {"Spanish": "pronombre negativo", "French": "pronom négatif", "Portuguese": "pronome negativo"},
    "negative adjective": {"Spanish": "adjetivo negativo", "French": "adjectif négatif", "Portuguese": "adjetivo negativo"},
    "negative adjective or pronoun": {"Spanish": "adjetivo o pronombre negativo", "French": "adjectif ou pronom négatif", "Portuguese": "adjetivo ou pronome negativo"},
    "negative determiner": {"Spanish": "determinante negativo", "French": "déterminant négatif", "Portuguese": "determinante negativo"},
    "negative adverbial phrase": {"Spanish": "locución adverbial negativa", "French": "locution adverbiale négative", "Portuguese": "locução adverbial negativa"},
    "indefinite pronoun": {"Spanish": "pronombre indefinido", "French": "pronom indéfini", "Portuguese": "pronome indefinido"},
    "indefinite adjective": {"Spanish": "adjetivo indefinido", "French": "adjectif indéfini", "Portuguese": "adjetivo indefinido"},
    "indefinite adjective or pronoun": {"Spanish": "adjetivo o pronombre indefinido", "French": "adjectif ou pronom indéfini", "Portuguese": "adjetivo ou pronome indefinido"},
    "indefinite adverb": {"Spanish": "adverbio indefinido", "French": "adverbe indéfini", "Portuguese": "advérbio indefinido"},
    "indefinite adverbial phrase": {"Spanish": "locución adverbial indefinida", "French": "locution adverbiale indéfinie", "Portuguese": "locução adverbial indefinida"},
    "adverb": {"Spanish": "adverbio", "French": "adverbe", "Portuguese": "advérbio"},
    "masculine singular": {"Spanish": "masculino singular", "French": "masculin singulier", "Portuguese": "masculino singular"},
    "feminine singular": {"Spanish": "femenino singular", "French": "féminin singulier", "Portuguese": "feminino singular"},
    "masculine plural": {"Spanish": "masculino plural", "French": "masculin pluriel", "Portuguese": "masculino plural"},
    "feminine plural": {"Spanish": "femenino plural", "French": "féminin pluriel", "Portuguese": "feminino plural"},
    "used with ne": {"Spanish": "se usa con ne", "French": "s'emploie avec ne", "Portuguese": "usa-se com ne"},
    "takes the subjunctive": {"Spanish": "lleva subjuntivo", "French": "se construit avec le subjonctif", "Portuguese": "leva conjuntivo"},
    "more formal": {"Spanish": "más formal", "French": "plus soutenu", "Portuguese": "mais formal"},
    "with no noun before it": {"Spanish": "sin un nombre antes", "French": "sans nom avant", "Portuguese": "sem nome antes"},
    "in questions and negatives": {"Spanish": "en preguntas y negaciones", "French": "dans les questions et les négations", "Portuguese": "em perguntas e negações"},
    "as the subject of the clause": {"Spanish": "como sujeto de la oración", "French": "comme sujet de la proposition", "Portuguese": "como sujeito da oração"},
    "as the object of the clause": {"Spanish": "como complemento de la oración", "French": "comme complément de la proposition", "Portuguese": "como complemento da oração"},
    "after a preposition": {"Spanish": "tras una preposición", "French": "après une préposition", "Portuguese": "depois de uma preposição"},
    "one thing owned": {"Spanish": "una sola cosa poseída", "French": "un seul objet possédé", "Portuguese": "uma só coisa possuída"},
    "several things owned": {"Spanish": "varias cosas poseídas", "French": "plusieurs objets possédés", "Portuguese": "várias coisas possuídas"},
    "masculine singular thing owned": {"Spanish": "cosa poseída masculina singular", "French": "objet possédé masculin singulier", "Portuguese": "coisa possuída masculina singular"},
    "feminine singular thing owned": {"Spanish": "cosa poseída femenina singular", "French": "objet possédé féminin singulier", "Portuguese": "coisa possuída feminina singular"},
    "masculine plural things owned": {"Spanish": "cosas poseídas masculinas plurales", "French": "objets possédés masculins pluriel", "Portuguese": "coisas possuídas masculinas plurais"},
    "feminine plural things owned": {"Spanish": "cosas poseídas femeninas plurales", "French": "objets possédés féminins pluriel", "Portuguese": "coisas possuídas femininas plurais"},
    "object pronoun": {"Spanish": "pronombre de complemento", "French": "pronom complément", "Portuguese": "pronome complemento"},
    "adverbial pronoun": {"Spanish": "pronombre adverbial", "French": "pronom adverbial", "Portuguese": "pronome adverbial"},
    "reflexive pronoun": {"Spanish": "pronombre reflexivo", "French": "pronom réfléchi", "Portuguese": "pronome reflexo"},
    "article": {"Spanish": "artículo", "French": "article", "Portuguese": "artigo"},
    "demonstrative adjective": {"Spanish": "adjetivo demostrativo", "French": "adjectif démonstratif", "Portuguese": "adjetivo demonstrativo"},
    "demonstrative pronoun": {"Spanish": "pronombre demostrativo", "French": "pronom démonstratif", "Portuguese": "pronome demonstrativo"},
    "demonstrative": {"Spanish": "demostrativo", "French": "démonstratif", "Portuguese": "demonstrativo"},
    "negative particle": {"Spanish": "partícula negativa", "French": "particule négative", "Portuguese": "partícula negativa"},
    "direct object": {"Spanish": "complemento directo", "French": "complément d'objet direct", "Portuguese": "complemento direto"},
    "indirect object": {"Spanish": "complemento indirecto", "French": "complément d'objet indirect", "Portuguese": "complemento indireto"},
    "direct, indirect or reflexive": {"Spanish": "directo, indirecto o reflexivo", "French": "direct, indirect ou réfléchi", "Portuguese": "direto, indireto ou reflexo"},
    "reflexive": {"Spanish": "reflexivo", "French": "réfléchi", "Portuguese": "reflexo"},
    "definite": {"Spanish": "definido", "French": "défini", "Portuguese": "definido"},
    "indefinite": {"Spanish": "indefinido", "French": "indéfini", "Portuguese": "indefinido"},
    "partitive": {"Spanish": "partitivo", "French": "partitif", "Portuguese": "partitivo"},
    "contracted with a preposition": {"Spanish": "contracto con una preposición", "French": "contracté avec une préposition", "Portuguese": "contraído com uma preposição"},
    "neuter": {"Spanish": "neutro", "French": "neutre", "Portuguese": "neutro"},
    "before a vowel or silent h": {"Spanish": "ante vocal o h muda", "French": "devant une voyelle ou un h muet", "Portuguese": "antes de vogal ou h mudo"},
    "before a consonant": {"Spanish": "ante consonante", "French": "devant une consonne", "Portuguese": "antes de consoante"},
    "before a consonant sound": {"Spanish": "ante un sonido consonante", "French": "devant un son consonantique", "Portuguese": "antes de som consonântico"},
    "before a vowel sound": {"Spanish": "ante un sonido vocálico", "French": "devant un son vocalique", "Portuguese": "antes de som vocálico"},
    "near the speaker": {"Spanish": "cerca de quien habla", "French": "près de celui qui parle", "Portuguese": "perto de quem fala"},
    "near the listener": {"Spanish": "cerca de quien escucha", "French": "près de celui qui écoute", "Portuguese": "perto de quem ouve"},
    "far from both": {"Spanish": "lejos de ambos", "French": "loin des deux", "Portuguese": "longe de ambos"},
    "far from the speaker": {"Spanish": "lejos de quien habla", "French": "loin de celui qui parle", "Portuguese": "longe de quem fala"},
    "stressed pronoun": {"Spanish": "pronombre tónico", "French": "pronom disjoint", "Portuguese": "pronome tónico"},
    "prepositional pronoun": {"Spanish": "pronombre preposicional", "French": "pronom prépositionnel", "Portuguese": "pronome preposicional"},
    "general or impersonal": {"Spanish": "general o impersonal", "French": "général ou impersonnel", "Portuguese": "geral ou impessoal"},
    "combined with con": {"Spanish": "unido a con", "French": "combiné avec con", "Portuguese": "combinado com con"},
    "replaces the article": {"Spanish": "sustituye al artículo", "French": "remplace l'article", "Portuguese": "substitui o artigo"},
    "before a noun": {"Spanish": "ante un nombre", "French": "devant un nom", "Portuguese": "antes de um nome"},
}


def render_label(native_language, kind, tags, meaning=None):
    """
    One label in the learner's native language: "kind, meaning, tag, tag".
    English is the glossary's own key; any term missing a translation falls
    back to the English key so a gap shows as English, never as an error.
    """
    def term(key):
        if native_language == "English":
            return key
        return GLOSSARY.get(key, {}).get(native_language, key)

    parts = [term(kind)]
    if meaning:
        parts.append(meaning)
    parts.extend(term(t) for t in tags)
    return ", ".join(parts)
