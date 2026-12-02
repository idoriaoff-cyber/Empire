import csv
import html
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont

STYLES = {
    'atelier': ('Atelier', '#f7f3eb', '#231d19', '#835036', 'Georgia, serif', 3),
    'studio': ('Studio', '#f1f5ff', '#132041', '#294ccc', 'system-ui, sans-serif', 4),
    'nocturne': ('Nocturne', '#14121b', '#faf3ff', '#7651ab', 'system-ui, sans-serif', 2),
}
ASSET_TYPES = {'png': 'image/png', 'zip': 'application/zip'}

LAYOUT = """<!doctype html>
<html lang="{{ request.locale.iso_code | escape }}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ page_title | escape }}</title>
{% if page_description %}<meta name="description" content="{{ page_description | escape }}">{% endif %}
<link rel="canonical" href="{{ canonical_url }}">
{{ content_for_header }}
{{ 'empire.css' | asset_url | stylesheet_tag }}
</head><body>
<header><a href="{{ routes.root_url }}">{{ shop.name | escape }}</a>
<nav><a href="{{ routes.all_products_collection_url }}">Catalogue</a>
<a href="{{ routes.cart_url }}">Panier ({{ cart.item_count }})</a></nav></header>
<main id="MainContent">{{ content_for_layout }}</main>
<footer>{{ shop.name | escape }}</footer>
</body></html>"""

PAGES = {
    'product': """<article class="detail">
{% if product.featured_image %}{{ product.featured_image | image_url: width: 900 | image_tag }}{% endif %}
<div><h1>{{ product.title | escape }}</h1><p>{{ product.selected_or_first_available_variant.price | money }}</p>
<div>{{ product.description }}</div>
{% form 'product', product %}
<label for="variant">Option</label>
<select id="variant" name="id">
{% for variant in product.variants %}
<option value="{{ variant.id }}" {% if variant == product.selected_or_first_available_variant %}selected{% endif %} {% unless variant.available %}disabled{% endunless %}>{{ variant.title | escape }} · {{ variant.price | money }}</option>
{% endfor %}
</select>
<button type="submit" {% unless product.available %}disabled{% endunless %}>Ajouter au panier</button>
{% endform %}</div></article>""",
    'collection': """<h1>{{ collection.title | escape }}</h1>
{% paginate collection.products by 24 %}<div class="grid">
{% for product in collection.products %}{% render 'product-card', product: product %}{% else %}<p>Aucun produit disponible.</p>{% endfor %}
</div>{{ paginate | default_pagination }}{% endpaginate %}""",
    'cart': """<h1>Panier</h1>{% if cart.item_count > 0 %}
<form action="{{ routes.cart_url }}" method="post">
{% for item in cart.items %}<p><a href="{{ item.url }}">{{ item.title | escape }}</a>
<label>Quantité <input type="number" min="0" name="updates[]" value="{{ item.quantity }}"></label>
{{ item.final_line_price | money }}</p>{% endfor %}
<p>Total : {{ cart.total_price | money }}</p><button name="update">Mettre à jour</button>
<button name="checkout">Passer à la caisse</button></form>
{% else %}<p>Panier vide.</p>{% endif %}""",
    'page': '<h1>{{ page.title | escape }}</h1>{{ page.content }}',
    '404': '<h1>Page introuvable</h1><p><a href="{{ routes.root_url }}">Retour à l’accueil</a></p>',
}

CARD = """<article class="card"><a href="{{ product.url }}">
{% if product.featured_image %}{{ product.featured_image | image_url: width: 640 | image_tag: loading: 'lazy' }}{% else %}<div class="placeholder">Photo à ajouter</div>{% endif %}
<h3>{{ product.title | escape }}</h3></a><p>{{ product.price | money }}</p></article>"""


def safe_liquid_text(value):
    return html.escape(value).replace('{', '&#123;').replace('}', '&#125;')


def theme_css(background, ink, accent, font, columns):
    return f"""
*{{box-sizing:border-box}} body{{margin:0;background:{background};color:{ink};font:16px/1.5 {font}}}
header,footer{{padding:22px max(5%,1rem);display:flex;justify-content:space-between;border-bottom:1px solid currentColor}}
nav{{display:flex;gap:1rem}} a{{color:inherit}} main{{width:min(1200px,90%);margin:auto;padding:30px 0 70px}}
.hero{{padding:72px 5%;background:{accent};color:#fff;margin-bottom:32px}}
.hero h1{{font-size:clamp(2rem,6vw,4.5rem);line-height:1;margin:0 0 16px}}
.grid{{display:grid;grid-template-columns:repeat({columns},minmax(0,1fr));gap:18px}}
.card{{border:1px solid currentColor;padding:14px;min-width:0}} .card h3{{margin:10px 0;overflow-wrap:anywhere}}
img,.placeholder{{width:100%;aspect-ratio:4/3;object-fit:contain;display:block}}
.placeholder{{display:grid;place-items:center;background:color-mix(in srgb,{accent} 18%,{background})}}
.detail{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}
button{{background:{accent};color:white;padding:10px 16px;border:0}} select,input{{padding:8px}}
@media(max-width:680px){{.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}.detail{{grid-template-columns:1fr}}}}
"""


def write_theme(path, style, products):
    name, background, ink, accent, font, columns = style
    schema = {'name': name, 'settings': [
        {'type': 'text', 'id': 'heading', 'label': 'Titre', 'default': 'La sélection Empire'},
        {'type': 'text', 'id': 'caption', 'label': 'Introduction', 'default': 'Découvre les produits de notre catalogue.'},
    ]}
    cards = []
    for row in products:
        handle = row['URL handle']
        title = safe_liquid_text(row['Title'])
        cards.append("{% assign featured = all_products['" + handle + "'] %}"
                     "{% if featured != blank %}{% render 'product-card', product: featured %}"
                     "{% elsif request.design_mode %}<article class=\"card\"><div class=\"placeholder\">Photo à ajouter</div>"
                     "<h3>" + title + "</h3></article>{% endif %}")
    home = ('<section class="hero"><h1>{{ section.settings.heading | escape }}</h1>'
            '<p>{{ section.settings.caption | escape }}</p></section>'
            '<h2>Le catalogue</h2><div class="grid">' + '\n'.join(cards) + '</div>')
    with ZipFile(path, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('layout/theme.liquid', LAYOUT)
        archive.writestr('assets/empire.css', theme_css(background, ink, accent, font, columns))
        archive.writestr('config/settings_schema.json', '[]')
        archive.writestr('snippets/product-card.liquid', CARD)
        archive.writestr('sections/empire-home.liquid', home + '\n{% schema %}' +
                         json.dumps(schema, ensure_ascii=False) + '{% endschema %}')
        archive.writestr('templates/index.json', json.dumps({
            'sections': {'main': {'type': 'empire-home'}}, 'order': ['main'],
        }))
        for template, content in PAGES.items():
            archive.writestr(f'templates/{template}.liquid', content)


def write_preview(path, style, products):
    name, background, ink, accent, _, columns = style
    image = Image.new('RGB', (1080, 675), background)
    draw = ImageDraw.Draw(image)
    def label(x, y, value, size, color, width=None):
        font = ImageFont.load_default(size=size)
        while width and draw.textlength(value, font=font) > width and len(value) > 1:
            value = value[:-2].rstrip().rstrip('…') + '…'
        draw.text((x, y), value, fill=color, font=font)
    label(44, 24, 'EMPIRE / ' + name.upper(), 26, ink)
    label(840, 30, 'Catalogue    Panier', 17, ink)
    draw.rectangle((44, 82, 1036, 285), fill=accent)
    label(79, 125, 'La sélection Empire', 49, '#ffffff')
    label(81, 194, 'Découvre les produits de notre catalogue.', 22, '#ffffff')
    label(44, 307, 'Le catalogue', 30, ink)
    card_width = (992 - (columns - 1) * 16) // columns
    for i, row in enumerate(products[:columns]):
        x = 44 + i * (card_width + 16)
        draw.rectangle((x, 366, x + card_width, 613), outline=ink, width=1)
        draw.rectangle((x + 12, 378, x + card_width - 12, 542), fill=accent)
        label(x + 24, 450, 'Photo à ajouter', 19, '#ffffff', card_width - 50)
        label(x + 13, 558, row['Title'], 20, ink, card_width - 26)
    label(44, 638, 'Maquette · ' + str(len(products)) + ' produits dans le catalogue', 16, ink)
    image.save(path)


def build_themes(csv_path, directory):
    with csv_path.open(encoding='utf-8', newline='') as source:
        products = list(csv.DictReader(source))
    directory.mkdir(parents=True, exist_ok=True)
    for slug, style in STYLES.items():
        write_theme(directory / f'{slug}.zip', style, products)
        write_preview(directory / f'{slug}.png', style, products)
    (directory / 'ready').touch()


def available_themes(directory):
    if not (directory / 'ready').is_file():
        return []
    return [{'id': slug, 'name': style[0]} for slug, style in STYLES.items()]
