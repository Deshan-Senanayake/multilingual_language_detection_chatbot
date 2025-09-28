from core import lml

kb = lml.load_kb()
print(kb["movies"][0]["title_en"])

glossary = lml.load_glossary()
print(glossary["protected_terms"][:3])

from core import lml
print(lml.normalize_for_match('  “Inception”  '))     # -> "inception"
print(lml.normalize_for_match('බ්‍රේකිං\u200d බෑඩ්'))  # zero-width removed
print(lml.simple_tokenize('vanakkam Good morning'))   # -> ['vanakkam','Good','morning'] (case preserved per token source)

from core import lml

gl = lml.load_glossary()
txt = "Christopher Nolan directed Inception. Breaking Bad is on AMC."
prot, slots = lml.protect_entities(txt, gl)
print(prot)   # e.g., «NE0» directed «NE1». «NE2» is on «NE3».
print(slots)  # ['Christopher Nolan','Inception','Breaking Bad','AMC']
print(lml.unprotect_entities(prot, slots))  # should equal original txt

from core import lml

maps = lml.load_translit_maps()

print(lml.transliterate_term("Inception", "en", "ta", maps))   # -> "இன்செப்ஷன்"
print(lml.transliterate_term("Breaking Bad", "en", "si", maps))# -> "බ්‍රේකිං බෑඩ්"
print(lml.transliterate_term("பிரேக்கிங் பேட்", "ta", "en", maps)) # -> "Breaking Bad"

# slots flow
gl = lml.load_glossary()
txt = "Christopher Nolan directed Inception."
prot, slots = lml.protect_entities(txt, gl)
slots_tr = lml.transliterate_slots(slots, "en", "ta", maps)
print(prot)       # e.g., «NE0» directed «NE1».
print(slots_tr)   # names/titles transliterated where possible
print(lml.unprotect_entities(prot, slots_tr))


from core import lml

kb = lml.load_kb()
gl = lml.load_glossary()
maps = lml.load_translit_maps()
cache = lml.load_cache()

movie = kb["movies"][0]  # Inception
text = movie["summary_en_short"]

# simulate EN -> TA translate-on-read with protection + transliteration
out = lml.translate_text_with_protection(
    text,
    src_lang="en", tgt_lang="ta",
    glossary=gl, translit_maps=maps, cache=cache,
    entity_id=movie["id"], field="summary_short"
)
print(out)  # For now it's the same English text, but entity names would be transliterated if present

# check cache write
lml.save_cache(cache)

from core import lml

kb = lml.load_kb()
movie = kb["movies"][0]  # Inception

print("EN:\n", lml.compose_movie_fact_block(movie, "en"), "\n")
print("SI:\n", lml.compose_movie_fact_block(movie, "si"), "\n")
print("TA:\n", lml.compose_movie_fact_block(movie, "ta"), "\n")
