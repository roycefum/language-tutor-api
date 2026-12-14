# Hand-written Portuguese grammar-word lists (European Portuguese), in the same
# row shape as core/grammar_lists.py: (word, kind, tags, meanings), with
# meanings written per native language for every language except Portuguese.
# They are merged into GRAMMAR_CATEGORIES at the bottom of grammar_lists.py.
#
# Written in a separate file so the Portuguese tables can be reviewed in one
# place. Everything here is model-drafted and has not been reviewed by a native
# speaker yet. European Portuguese throughout: "tu" and "o senhor / a senhora"
# for you, "connosco", "pequeno-almoço", and so on.
#
# Same authoring rules as grammar_lists.py: one row per word form per category,
# and a word that serves two categories is a separate row in each.


def R(word, kind, tags, en, es, fr):
    """One row. tags is a tuple of glossary keys; the rest is the meaning."""
    return (word, kind, tags, {"English": en, "Spanish": es, "French": fr})


SUBJECT_PRONOUNS = [
    R("eu", "subject pronoun", ("1st person", "singular"), "I", "yo", "je"),
    R("tu", "subject pronoun", ("2nd person", "singular", "informal"), "you", "tú", "tu"),
    R("você", "subject pronoun", ("2nd person", "singular"),
      "you (neutral; \"o senhor / a senhora\" is more respectful)", "usted (neutro; \"o senhor / a senhora\" es más respetuoso)",
      "vous (neutre ; \"o senhor / a senhora\" est plus respectueux)"),
    R("o senhor", "subject pronoun", ("2nd person", "singular", "formal", "masculine"),
      "you (respectful, to a man)", "usted (respetuoso, a un hombre)", "vous (respectueux, à un homme)"),
    R("a senhora", "subject pronoun", ("2nd person", "singular", "formal", "feminine"),
      "you (respectful, to a woman)", "usted (respetuoso, a una mujer)", "vous (respectueux, à une femme)"),
    R("ele", "subject pronoun", ("3rd person", "singular", "masculine"), "he", "él", "il"),
    R("ela", "subject pronoun", ("3rd person", "singular", "feminine"), "she", "ella", "elle"),
    R("nós", "subject pronoun", ("1st person", "plural"), "we", "nosotros, nosotras", "nous"),
    R("a gente", "subject pronoun", ("1st person", "plural", "informal"),
      "we (everyday speech, takes a singular verb)", "nosotros (lengua cotidiana, con verbo en singular)",
      "nous (langue courante, avec un verbe au singulier)"),
    R("vocês", "subject pronoun", ("2nd person", "plural"), "you (plural)", "vosotros, ustedes", "vous (pluriel)"),
    R("eles", "subject pronoun", ("3rd person", "plural", "masculine or mixed group"), "they", "ellos", "ils"),
    R("elas", "subject pronoun", ("3rd person", "plural", "feminine"), "they", "ellas", "elles"),
]

OBJECT_PRONOUNS = [
    R("me", "object pronoun", ("1st person", "singular", "direct, indirect or reflexive"),
      "me, to me, myself", "me, a mí, a mí mismo", "me, à moi, moi-même"),
    R("te", "object pronoun", ("2nd person", "singular", "informal", "direct, indirect or reflexive"),
      "you, to you, yourself", "te, a ti, a ti mismo", "te, à toi, toi-même"),
    R("o", "object pronoun", ("3rd person", "singular", "masculine", "direct object"),
      "him, it, you (formal, masculine)", "lo, a usted (masculino)", "le, vous (poli, masculin)"),
    R("a", "object pronoun", ("3rd person", "singular", "feminine", "direct object"),
      "her, it, you (formal, feminine)", "la, a usted (femenino)", "la, vous (poli, féminin)"),
    R("lhe", "object pronoun", ("3rd person", "singular", "indirect object"),
      "to him, to her, to you (formal)", "le, a él, a ella, a usted", "lui, à vous (poli)"),
    R("nos", "object pronoun", ("1st person", "plural", "direct, indirect or reflexive"),
      "us, to us, ourselves", "nos, a nosotros", "nous, à nous, nous-mêmes"),
    R("vos", "object pronoun", ("2nd person", "plural", "direct, indirect or reflexive"),
      "you (plural), to you, yourselves", "os, a vosotros", "vous, à vous, vous-mêmes"),
    R("os", "object pronoun", ("3rd person", "plural", "masculine or mixed group", "direct object"),
      "them", "los", "les"),
    R("as", "object pronoun", ("3rd person", "plural", "feminine", "direct object"),
      "them", "las", "les"),
    R("lhes", "object pronoun", ("3rd person", "plural", "indirect object"),
      "to them, to you (plural, formal)", "les, a ellos, a ellas", "leur, à eux, à elles"),
    R("lo", "object pronoun", ("3rd person", "singular", "masculine", "direct object"),
      "him, it, after a verb ending in -r, -s or -z (comê-lo, fi-lo)", "lo, tras un verbo acabado en -r, -s o -z (comê-lo, fi-lo)",
      "le, après un verbe en -r, -s ou -z (comê-lo, fi-lo)"),
    R("la", "object pronoun", ("3rd person", "singular", "feminine", "direct object"),
      "her, it, after a verb ending in -r, -s or -z (comê-la)", "la, tras un verbo acabado en -r, -s o -z (comê-la)",
      "la, après un verbe en -r, -s ou -z (comê-la)"),
    R("los", "object pronoun", ("3rd person", "plural", "masculine or mixed group", "direct object"),
      "them, after a verb ending in -r, -s or -z (comê-los)", "los, tras un verbo acabado en -r, -s o -z (comê-los)",
      "les, après un verbe en -r, -s ou -z (comê-los)"),
    R("las", "object pronoun", ("3rd person", "plural", "feminine", "direct object"),
      "them, after a verb ending in -r, -s or -z (comê-las)", "las, tras un verbo acabado en -r, -s o -z (comê-las)",
      "les, après un verbe en -r, -s ou -z (comê-las)"),
    R("no", "object pronoun", ("3rd person", "singular", "masculine", "direct object"),
      "him, it, after a verb ending in a nasal sound (comem-no)", "lo, tras un verbo acabado en sonido nasal (comem-no)",
      "le, après un verbe terminé par un son nasal (comem-no)"),
    R("na", "object pronoun", ("3rd person", "singular", "feminine", "direct object"),
      "her, it, after a verb ending in a nasal sound (comem-na)", "la, tras un verbo acabado en sonido nasal (comem-na)",
      "la, après un verbe terminé par un son nasal (comem-na)"),
    R("mo", "object pronoun", ("1st person", "singular", "indirect object"),
      "me + o: it to me (ele deu-mo)", "me + lo: me lo (ele deu-mo)", "me + le : me le (ele deu-mo)"),
    R("to", "object pronoun", ("2nd person", "singular", "informal", "indirect object"),
      "te + o: it to you (ele deu-to)", "te + lo: te lo (ele deu-to)", "te + le : te le (ele deu-to)"),
    R("lho", "object pronoun", ("3rd person", "singular", "indirect object"),
      "lhe + o: it to him, her or you (ele deu-lho)", "le + lo: se lo (ele deu-lho)", "lui + le : le lui (ele deu-lho)"),
]

REFLEXIVE_PRONOUNS = [
    R("me", "reflexive pronoun", ("1st person", "singular"), "myself", "me", "me"),
    R("te", "reflexive pronoun", ("2nd person", "singular", "informal"), "yourself", "te", "te"),
    R("se", "reflexive pronoun", ("3rd person",),
      "himself, herself, itself, themselves, yourself (formal)", "se", "se"),
    R("nos", "reflexive pronoun", ("1st person", "plural"), "ourselves", "nos", "nous"),
    R("vos", "reflexive pronoun", ("2nd person", "plural"), "yourselves", "os", "vous"),
]

STRESSED_PRONOUNS = [
    R("mim", "stressed pronoun", ("1st person", "singular"),
      "me (after a preposition)", "mí (tras preposición)", "moi (après une préposition)"),
    R("ti", "stressed pronoun", ("2nd person", "singular", "informal"),
      "you (after a preposition)", "ti (tras preposición)", "toi (après une préposition)"),
    R("ele", "stressed pronoun", ("3rd person", "singular", "masculine"),
      "him (after a preposition)", "él (tras preposición)", "lui (après une préposition)"),
    R("ela", "stressed pronoun", ("3rd person", "singular", "feminine"),
      "her (after a preposition)", "ella (tras preposición)", "elle (après une préposition)"),
    R("si", "stressed pronoun", ("3rd person", "singular", "general or impersonal"),
      "himself, herself, yourself (formal), after a preposition", "sí (tras preposición)", "soi (après une préposition)"),
    R("nós", "stressed pronoun", ("1st person", "plural"),
      "us (after a preposition)", "nosotros (tras preposición)", "nous (après une préposition)"),
    R("eles", "stressed pronoun", ("3rd person", "plural", "masculine or mixed group"),
      "them (after a preposition)", "ellos (tras preposición)", "eux (après une préposition)"),
    R("elas", "stressed pronoun", ("3rd person", "plural", "feminine"),
      "them (after a preposition)", "ellas (tras preposición)", "elles (après une préposition)"),
    R("comigo", "stressed pronoun", ("1st person", "singular"),
      "with me (com + mim)", "conmigo", "avec moi"),
    R("contigo", "stressed pronoun", ("2nd person", "singular", "informal"),
      "with you (com + ti)", "contigo", "avec toi"),
    R("consigo", "stressed pronoun", ("3rd person", "singular", "general or impersonal"),
      "with himself, herself, or with you (formal)", "consigo", "avec soi"),
    R("connosco", "stressed pronoun", ("1st person", "plural"),
      "with us (com + nós)", "con nosotros", "avec nous"),
    R("convosco", "stressed pronoun", ("2nd person", "plural"),
      "with you (plural)", "con vosotros", "avec vous"),
]


def _poss(word, tags, en, es, fr):
    return R(word, "possessive adjective", tags, en, es, fr)


POSSESSIVES = [
    _poss("meu", ("masculine singular thing owned",), "my (usually with the article: o meu livro)", "mi, mío", "mon"),
    _poss("minha", ("feminine singular thing owned",), "my (a minha casa)", "mi, mía", "ma"),
    _poss("meus", ("masculine plural things owned",), "my (os meus livros)", "mis, míos", "mes"),
    _poss("minhas", ("feminine plural things owned",), "my (as minhas casas)", "mis, mías", "mes"),
    _poss("teu", ("masculine singular thing owned",), "your (informal, one owner)", "tu, tuyo", "ton"),
    _poss("tua", ("feminine singular thing owned",), "your (informal, one owner)", "tu, tuya", "ta"),
    _poss("teus", ("masculine plural things owned",), "your (informal, one owner)", "tus, tuyos", "tes"),
    _poss("tuas", ("feminine plural things owned",), "your (informal, one owner)", "tus, tuyas", "tes"),
    _poss("seu", ("masculine singular thing owned",), "his, her, their or your (formal)", "su, suyo", "son, leur, votre"),
    _poss("sua", ("feminine singular thing owned",), "his, her, their or your (formal)", "su, suya", "sa, leur, votre"),
    _poss("seus", ("masculine plural things owned",), "his, her, their or your (formal)", "sus, suyos", "ses, leurs, vos"),
    _poss("suas", ("feminine plural things owned",), "his, her, their or your (formal)", "sus, suyas", "ses, leurs, vos"),
    _poss("nosso", ("masculine singular thing owned",), "our", "nuestro", "notre"),
    _poss("nossa", ("feminine singular thing owned",), "our", "nuestra", "notre"),
    _poss("nossos", ("masculine plural things owned",), "our", "nuestros", "nos"),
    _poss("nossas", ("feminine plural things owned",), "our", "nuestras", "nos"),
    _poss("vosso", ("masculine singular thing owned",), "your (plural owners)", "vuestro", "votre"),
    _poss("vossa", ("feminine singular thing owned",), "your (plural owners)", "vuestra", "votre"),
    _poss("vossos", ("masculine plural things owned",), "your (plural owners)", "vuestros", "vos"),
    _poss("vossas", ("feminine plural things owned",), "your (plural owners)", "vuestras", "vos"),
    R("dele", "possessive adjective", ("3rd person", "singular", "masculine"),
      "his (clearer than seu: o livro dele)", "suyo, de él (más claro que seu)", "à lui (plus clair que seu)"),
    R("dela", "possessive adjective", ("3rd person", "singular", "feminine"),
      "her (clearer than seu: o livro dela)", "suyo, de ella (más claro que seu)", "à elle (plus clair que seu)"),
    R("deles", "possessive adjective", ("3rd person", "plural", "masculine or mixed group"),
      "their (o livro deles)", "suyo, de ellos", "à eux, leur"),
    R("delas", "possessive adjective", ("3rd person", "plural", "feminine"),
      "their (o livro delas)", "suyo, de ellas", "à elles, leur"),
]

DEFINITE_ARTICLES = [
    R("o", "article", ("definite", "masculine singular"), "the", "el", "le"),
    R("a", "article", ("definite", "feminine singular"), "the", "la", "la"),
    R("os", "article", ("definite", "masculine plural"), "the", "los", "les"),
    R("as", "article", ("definite", "feminine plural"), "the", "las", "les"),
]

INDEFINITE_ARTICLES = [
    R("um", "article", ("indefinite", "masculine singular"), "a, an, one", "un", "un"),
    R("uma", "article", ("indefinite", "feminine singular"), "a, an, one", "una", "une"),
    R("uns", "article", ("indefinite", "masculine plural"), "some", "unos", "des"),
    R("umas", "article", ("indefinite", "feminine plural"), "some", "unas", "des"),
]


def _dem(word, kind, tags, en, es, fr):
    return R(word, kind, tags, en, es, fr)


DEMONSTRATIVES = [
    _dem("este", "demonstrative adjective", ("masculine singular", "near the speaker"), "this", "este", "ce, cet"),
    _dem("esta", "demonstrative adjective", ("feminine singular", "near the speaker"), "this", "esta", "cette"),
    _dem("estes", "demonstrative adjective", ("masculine plural", "near the speaker"), "these", "estos", "ces"),
    _dem("estas", "demonstrative adjective", ("feminine plural", "near the speaker"), "these", "estas", "ces"),
    _dem("isto", "demonstrative pronoun", ("neuter", "near the speaker"),
         "this (a thing not named, or an idea)", "esto", "ceci"),
    _dem("esse", "demonstrative adjective", ("masculine singular", "near the listener"), "that", "ese", "ce, cet"),
    _dem("essa", "demonstrative adjective", ("feminine singular", "near the listener"), "that", "esa", "cette"),
    _dem("esses", "demonstrative adjective", ("masculine plural", "near the listener"), "those", "esos", "ces"),
    _dem("essas", "demonstrative adjective", ("feminine plural", "near the listener"), "those", "esas", "ces"),
    _dem("isso", "demonstrative pronoun", ("neuter", "near the listener"),
         "that (a thing not named, or an idea)", "eso", "cela"),
    _dem("aquele", "demonstrative adjective", ("masculine singular", "far from both"), "that (over there)", "aquel", "ce, cet (là-bas)"),
    _dem("aquela", "demonstrative adjective", ("feminine singular", "far from both"), "that (over there)", "aquella", "cette (là-bas)"),
    _dem("aqueles", "demonstrative adjective", ("masculine plural", "far from both"), "those (over there)", "aquellos", "ces (là-bas)"),
    _dem("aquelas", "demonstrative adjective", ("feminine plural", "far from both"), "those (over there)", "aquellas", "ces (là-bas)"),
    _dem("aquilo", "demonstrative pronoun", ("neuter", "far from both"),
         "that (over there, a thing not named)", "aquello", "cela (là-bas)"),
]

QUESTION_WORDS = [
    R("que", "interrogative pronoun", (), "what, before a noun (que livro?)", "qué, antes de un nombre", "quel, devant un nom"),
    R("o que", "interrogative pronoun", (), "what, on its own (o que é isto?)", "qué, solo", "que, quoi, seul"),
    R("quem", "interrogative pronoun", (), "who", "quién, quiénes", "qui"),
    R("qual", "interrogative pronoun", (), "which one, choosing from a set", "cuál", "lequel, laquelle"),
    R("quais", "interrogative pronoun", (), "which ones, choosing from a set", "cuáles", "lesquels, lesquelles"),
    R("onde", "interrogative adverb", (), "where, a place", "dónde", "où"),
    R("quando", "interrogative adverb", (), "when, a time", "cuándo", "quand"),
    R("como", "interrogative adverb", (), "how, a manner", "cómo", "comment"),
    R("quanto", "interrogative quantifier", (), "how much, how many (masculine singular)", "cuánto", "combien"),
    R("quanta", "interrogative quantifier", (), "how much (feminine singular)", "cuánta", "combien"),
    R("quantos", "interrogative quantifier", (), "how many (masculine plural)", "cuántos", "combien"),
    R("quantas", "interrogative quantifier", (), "how many (feminine plural)", "cuántas", "combien"),
    R("porque", "interrogative adverb", (), "why, in the middle of a sentence or before a verb", "por qué", "pourquoi"),
    R("porquê", "interrogative adverb", (), "why, at the end of a question or on its own", "por qué", "pourquoi"),
    R("para quê", "interrogative phrase", (), "what for, with what purpose", "para qué", "pour quoi faire"),
]

RELATIVE_PRONOUNS = [
    R("que", "relative pronoun", (), "who, whom, that or which, the most common", "que", "qui, que"),
    R("quem", "relative pronoun", (), "who or whom, after a preposition", "quien, quienes", "qui, après une préposition"),
    R("o qual", "relative pronoun", ("masculine singular",), "which, more formal than que", "el cual", "lequel"),
    R("a qual", "relative pronoun", ("feminine singular",), "which, more formal than que", "la cual", "laquelle"),
    R("os quais", "relative pronoun", ("masculine plural",), "which, more formal than que", "los cuales", "lesquels"),
    R("as quais", "relative pronoun", ("feminine plural",), "which, more formal than que", "las cuales", "lesquelles"),
    R("cujo", "relative determiner", ("masculine singular",), "whose", "cuyo", "dont le"),
    R("cuja", "relative determiner", ("feminine singular",), "whose", "cuya", "dont la"),
    R("cujos", "relative determiner", ("masculine plural",), "whose", "cuyos", "dont les"),
    R("cujas", "relative determiner", ("feminine plural",), "whose", "cuyas", "dont les"),
    R("onde", "relative adverb", (), "where, a place", "donde", "où"),
    R("o que", "relative pronoun", (), "what, that which (tudo o que disse)", "lo que", "ce que"),
]

NEGATIVES = [
    R("não", "negative particle", (), "not, placed before the verb", "no", "ne ... pas"),
    R("nunca", "negative adverb", (), "never", "nunca", "jamais"),
    R("jamais", "negative adverb", (), "never, more emphatic", "jamás", "jamais, plus emphatique"),
    R("nada", "negative pronoun", (), "nothing", "nada", "rien"),
    R("ninguém", "negative pronoun", (), "nobody", "nadie", "personne"),
    R("nenhum", "negative adjective or pronoun", ("masculine",), "no, none, not any", "ningún, ninguno", "aucun"),
    R("nenhuma", "negative adjective or pronoun", ("feminine",), "no, none, not any", "ninguna", "aucune"),
    R("nem", "negative adverb", (), "not even, nor, neither", "ni, ni siquiera", "ni, même pas"),
    R("tampouco", "negative adverb", (), "neither, not either", "tampoco", "non plus"),
]

INDEFINITES = [
    R("algo", "indefinite pronoun", (), "something", "algo", "quelque chose"),
    R("alguém", "indefinite pronoun", (), "somebody", "alguien", "quelqu'un"),
    R("algum", "indefinite adjective or pronoun", ("masculine singular",), "some, any", "algún, alguno", "quelque, un certain"),
    R("alguma", "indefinite adjective or pronoun", ("feminine singular",), "some, any", "alguna", "quelque, une certaine"),
    R("alguns", "indefinite adjective or pronoun", ("masculine plural",), "some, a few", "algunos", "quelques-uns"),
    R("algumas", "indefinite adjective or pronoun", ("feminine plural",), "some, a few", "algunas", "quelques-unes"),
    R("tudo", "indefinite pronoun", (), "everything, all", "todo", "tout"),
    R("todo", "indefinite adjective or pronoun", ("masculine singular",), "all, every, whole", "todo", "tout"),
    R("qualquer", "indefinite adjective or pronoun", (), "any, whichever (plural: quaisquer)", "cualquier, cualquiera", "n'importe quel"),
    R("cada", "indefinite adjective", (), "each, every, with a singular noun", "cada", "chaque"),
    R("outro", "indefinite adjective or pronoun", ("masculine singular",), "other, another", "otro", "autre"),
    R("vários", "indefinite adjective or pronoun", ("masculine plural",), "several, various", "varios", "plusieurs"),
]

_SUBJ = "takes the subjunctive"

CONJUNCTIONS = [
    R("e", "coordinating conjunction", (), "addition", "adición (y)", "ajout (et)"),
    R("ou", "coordinating conjunction", (), "alternative", "alternativa (o)", "alternative (ou)"),
    R("mas", "coordinating conjunction", (), "contrast", "oposición (pero)", "opposition (mais)"),
    R("porém", "coordinating conjunction", (), "contrast, more formal than mas (however)", "oposición, más formal que mas (sin embargo)", "opposition, plus soutenu que mas (cependant)"),
    R("contudo", "coordinating conjunction", (), "contrast (nevertheless)", "oposición (no obstante)", "opposition (pourtant)"),
    R("todavia", "coordinating conjunction", (), "contrast (still, yet)", "oposición (sin embargo)", "opposition (pourtant)"),
    R("nem", "coordinating conjunction", (), "negative addition (nor)", "adición negativa (ni)", "addition négative (ni)"),
    R("pois", "coordinating conjunction", (), "reason, placed after the verb (for)", "causa, tras el verbo (pues)", "cause, après le verbe (car)"),
    R("logo", "coordinating conjunction", (), "consequence (so, therefore)", "consecuencia (luego)", "conséquence (donc)"),
    R("portanto", "coordinating conjunction", (), "consequence (therefore)", "consecuencia (por tanto)", "conséquence (donc)"),
    R("que", "subordinating conjunction", (), "introduces a clause (that)", "introduce una oración (que)", "introduit une proposition (que)"),
    R("porque", "subordinating conjunction", (), "reason (because)", "causa (porque)", "cause (parce que)"),
    R("se", "subordinating conjunction", (), "condition or indirect question (if, whether)", "condición o pregunta indirecta (si)", "condition ou question indirecte (si)"),
    R("quando", "subordinating conjunction", (), "time (when)", "tiempo (cuando)", "temps (quand)"),
    R("enquanto", "subordinating conjunction", (), "simultaneous time (while)", "tiempo simultáneo (mientras)", "temps simultané (pendant que)"),
    R("como", "subordinating conjunction", (), "manner or reason (as, since)", "modo o causa (como)", "manière ou cause (comme)"),
    R("embora", "subordinating conjunction", (_SUBJ,), "concession (although)", "concesión (aunque)", "concession (bien que)"),
    R("ainda que", "subordinating conjunction", (_SUBJ,), "concession (even though)", "concesión (aunque, aun cuando)", "concession (même si, bien que)"),
    R("para que", "subordinating conjunction", (_SUBJ,), "purpose (so that)", "finalidad (para que)", "but (pour que)"),
    R("caso", "subordinating conjunction", (_SUBJ,), "condition (in case, if)", "condición (en caso de que)", "condition (au cas où)"),
]


def _prep(word, en, es, fr, kind="preposition"):
    return R(word, kind, (), en, es, fr)


PREPOSITIONS = [
    _prep("a", "direction or recipient (to, at); also time (às duas horas)", "dirección o destinatario (a)", "direction ou destinataire (à)"),
    _prep("ante", "in front of, faced with (before)", "ante, frente a", "devant, face à"),
    _prep("após", "after, formal (a seguir a is more common)", "tras, después de (formal)", "après (soutenu)"),
    _prep("até", "limit in time or place (until, up to)", "límite en el tiempo o el lugar (hasta)", "limite dans le temps ou le lieu (jusqu'à)"),
    _prep("com", "accompaniment or means (with)", "compañía o medio (con)", "accompagnement ou moyen (avec)"),
    _prep("contra", "opposition (against)", "oposición (contra)", "opposition (contre)"),
    _prep("de", "origin, possession or material (of, from)", "origen, posesión o materia (de)", "origine, possession ou matière (de)"),
    _prep("desde", "starting point in time or place (from, since)", "punto de partida en el tiempo o el lugar (desde)", "point de départ dans le temps ou le lieu (depuis)"),
    _prep("durante", "time span (during)", "duración (durante)", "durée (pendant)"),
    _prep("em", "location or time (in, on, at)", "lugar o momento (en)", "lieu ou moment (dans, en, à)"),
    _prep("entre", "between or among", "entre", "entre, parmi"),
    _prep("para", "destination, purpose or deadline (to, for, in order to)", "destino, finalidad o plazo (para)", "destination, but ou délai (pour, vers)"),
    _prep("perante", "in the presence of, faced with (before)", "ante, en presencia de", "devant, en présence de"),
    _prep("por", "cause, means, duration or through (by, for, through)", "causa, medio, duración o a través de (por)", "cause, moyen, durée ou à travers (par, pour)"),
    _prep("segundo", "source of an opinion (according to)", "según", "selon"),
    _prep("sem", "absence (without)", "ausencia (sin)", "absence (sans)"),
    _prep("sob", "position below (under)", "posición inferior (bajo)", "position inférieure (sous)"),
    _prep("sobre", "on top of or about (on, above, about)", "encima de o acerca de (sobre)", "au-dessus de ou au sujet de (sur)"),
    _prep("antes de", "before in time", "antes de", "avant", "prepositional phrase"),
    _prep("depois de", "after in time", "después de", "après", "prepositional phrase"),
    _prep("perto de", "close to (near)", "cerca de", "près de", "prepositional phrase"),
    _prep("longe de", "far from", "lejos de", "loin de", "prepositional phrase"),
    _prep("dentro de", "inside, or within a time (in)", "dentro de", "à l'intérieur de, dans (un délai)", "prepositional phrase"),
    _prep("fora de", "outside of", "fuera de", "en dehors de", "prepositional phrase"),
    _prep("debaixo de", "directly under (underneath)", "debajo de", "en dessous de", "prepositional phrase"),
    _prep("em frente de", "opposite, facing (in front of)", "enfrente de", "en face de", "prepositional phrase"),
    _prep("ao lado de", "beside (next to)", "al lado de", "à côté de", "prepositional phrase"),
    _prep("à volta de", "around, approximately", "alrededor de", "autour de", "prepositional phrase"),
]


# Portuguese merges a preposition with the word after it (article, demonstrative
# or personal pronoun) more than any other language the app teaches, so it gets
# a list of its own.
_C = "contracted with a preposition"
CONTRACTIONS = [
    R("do", "article", ("definite", _C, "masculine singular"), "of the, from the (de + o)", "del (de + el)", "du (de + le)"),
    R("da", "article", ("definite", _C, "feminine singular"), "of the, from the (de + a)", "de la (de + la)", "de la (de + la)"),
    R("dos", "article", ("definite", _C, "masculine plural"), "of the, from the (de + os)", "de los (de + los)", "des (de + les)"),
    R("das", "article", ("definite", _C, "feminine plural"), "of the, from the (de + as)", "de las (de + las)", "des (de + les)"),
    R("no", "article", ("definite", _C, "masculine singular"), "in the, on the (em + o)", "en el (en + el)", "dans le (en + le)"),
    R("na", "article", ("definite", _C, "feminine singular"), "in the, on the (em + a)", "en la (en + la)", "dans la (en + la)"),
    R("nos", "article", ("definite", _C, "masculine plural"), "in the, on the (em + os)", "en los (en + los)", "dans les (en + les)"),
    R("nas", "article", ("definite", _C, "feminine plural"), "in the, on the (em + as)", "en las (en + las)", "dans les (en + les)"),
    R("ao", "article", ("definite", _C, "masculine singular"), "to the, at the (a + o)", "al (a + el)", "au (à + le)"),
    R("à", "article", ("definite", _C, "feminine singular"), "to the, at the (a + a)", "a la (a + la)", "à la (à + la)"),
    R("aos", "article", ("definite", _C, "masculine plural"), "to the, at the (a + os)", "a los (a + los)", "aux (à + les)"),
    R("às", "article", ("definite", _C, "feminine plural"), "to the, at the (a + as)", "a las (a + las)", "aux (à + les)"),
    R("pelo", "article", ("definite", _C, "masculine singular"), "by the, through the, for the (por + o)", "por el (por + el)", "par le (par + le)"),
    R("pela", "article", ("definite", _C, "feminine singular"), "by the, through the, for the (por + a)", "por la (por + la)", "par la (par + la)"),
    R("pelos", "article", ("definite", _C, "masculine plural"), "by the, through the, for the (por + os)", "por los (por + los)", "par les (par + les)"),
    R("pelas", "article", ("definite", _C, "feminine plural"), "by the, through the, for the (por + as)", "por las (por + las)", "par les (par + les)"),
    R("num", "article", ("indefinite", _C, "masculine singular"), "in a, on a (em + um)", "en un (en + un)", "dans un (en + un)"),
    R("numa", "article", ("indefinite", _C, "feminine singular"), "in a, on a (em + uma)", "en una (en + una)", "dans une (en + une)"),
    R("dum", "article", ("indefinite", _C, "masculine singular"), "of a, from a (de + um)", "de un (de + un)", "d'un (de + un)"),
    R("duma", "article", ("indefinite", _C, "feminine singular"), "of a, from a (de + uma)", "de una (de + una)", "d'une (de + une)"),
    R("deste", "demonstrative adjective", (_C, "masculine singular", "near the speaker"), "of this (de + este)", "de este (de + este)", "de ce (de + ce)"),
    R("desta", "demonstrative adjective", (_C, "feminine singular", "near the speaker"), "of this (de + esta)", "de esta (de + esta)", "de cette (de + cette)"),
    R("disto", "demonstrative pronoun", (_C, "neuter", "near the speaker"), "of this (de + isto)", "de esto (de + esto)", "de ceci (de + ceci)"),
    R("desse", "demonstrative adjective", (_C, "masculine singular", "near the listener"), "of that (de + esse)", "de ese (de + ese)", "de ce (de + ce)"),
    R("disso", "demonstrative pronoun", (_C, "neuter", "near the listener"), "of that (de + isso)", "de eso (de + eso)", "de cela (de + cela)"),
    R("daquele", "demonstrative adjective", (_C, "masculine singular", "far from both"), "of that one over there (de + aquele)", "de aquel (de + aquel)", "de celui-là (de + celui-là)"),
    R("daquela", "demonstrative adjective", (_C, "feminine singular", "far from both"), "of that one over there (de + aquela)", "de aquella (de + aquella)", "de celle-là (de + celle-là)"),
    R("daquilo", "demonstrative pronoun", (_C, "neuter", "far from both"), "of that over there (de + aquilo)", "de aquello (de + aquello)", "de cela (de + cela)"),
    R("neste", "demonstrative adjective", (_C, "masculine singular", "near the speaker"), "in this (em + este)", "en este (en + este)", "dans ce (en + ce)"),
    R("nesta", "demonstrative adjective", (_C, "feminine singular", "near the speaker"), "in this (em + esta)", "en esta (en + esta)", "dans cette (en + cette)"),
    R("nisto", "demonstrative pronoun", (_C, "neuter", "near the speaker"), "in this (em + isto)", "en esto (en + esto)", "en ceci (en + ceci)"),
    R("nesse", "demonstrative adjective", (_C, "masculine singular", "near the listener"), "in that (em + esse)", "en ese (en + ese)", "dans ce (en + ce)"),
    R("nisso", "demonstrative pronoun", (_C, "neuter", "near the listener"), "in that (em + isso)", "en eso (en + eso)", "en cela (en + cela)"),
    R("naquele", "demonstrative adjective", (_C, "masculine singular", "far from both"), "in that one over there (em + aquele)", "en aquel (en + aquel)", "dans celui-là (en + celui-là)"),
    R("naquela", "demonstrative adjective", (_C, "feminine singular", "far from both"), "in that one over there (em + aquela)", "en aquella (en + aquella)", "dans celle-là (en + celle-là)"),
    R("naquilo", "demonstrative pronoun", (_C, "neuter", "far from both"), "in that over there (em + aquilo)", "en aquello (en + aquello)", "en cela (en + cela)"),
    R("dele", "object pronoun", (_C, "3rd person", "singular", "masculine"), "of him, his (de + ele)", "de él (de + él)", "de lui (de + lui)"),
    R("dela", "object pronoun", (_C, "3rd person", "singular", "feminine"), "of her, hers (de + ela)", "de ella (de + ella)", "d'elle (de + elle)"),
    R("deles", "object pronoun", (_C, "3rd person", "plural", "masculine or mixed group"), "of them, theirs (de + eles)", "de ellos (de + ellos)", "d'eux (de + eux)"),
    R("delas", "object pronoun", (_C, "3rd person", "plural", "feminine"), "of them, theirs (de + elas)", "de ellas (de + ellas)", "d'elles (de + elles)"),
    R("nele", "object pronoun", (_C, "3rd person", "singular", "masculine"), "in him, in it (em + ele)", "en él (en + él)", "en lui (en + lui)"),
    R("nela", "object pronoun", (_C, "3rd person", "singular", "feminine"), "in her, in it (em + ela)", "en ella (en + ella)", "en elle (en + elle)"),
    R("neles", "object pronoun", (_C, "3rd person", "plural", "masculine or mixed group"), "in them (em + eles)", "en ellos (en + ellos)", "en eux (en + eux)"),
    R("nelas", "object pronoun", (_C, "3rd person", "plural", "feminine"), "in them (em + elas)", "en ellas (en + ellas)", "en elles (en + elles)"),
]

PORTUGUESE_TABLES = {
    "subject_pronouns": SUBJECT_PRONOUNS,
    "object_pronouns": OBJECT_PRONOUNS,
    "reflexive_pronouns": REFLEXIVE_PRONOUNS,
    "stressed_pronouns": STRESSED_PRONOUNS,
    "possessives": POSSESSIVES,
    "definite_articles": DEFINITE_ARTICLES,
    "indefinite_articles": INDEFINITE_ARTICLES,
    "demonstratives": DEMONSTRATIVES,
    "question_words": QUESTION_WORDS,
    "relative_pronouns": RELATIVE_PRONOUNS,
    "negatives": NEGATIVES,
    "indefinites": INDEFINITES,
    "conjunctions": CONJUNCTIONS,
    "prepositions": PREPOSITIONS,
    "contractions": CONTRACTIONS,
}
