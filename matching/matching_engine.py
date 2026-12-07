
from difflib import SequenceMatcher
from items.models import Item


def similarity(text1, text2):
    text1 = str(text1).lower().strip()
    text2 = str(text2).lower().strip()

    if not text1 or not text2:
        return 0

    return SequenceMatcher(None, text1, text2).ratio() * 100


def calculate_match_score(lost_item, found_item):
    score = 0

    # Item name - 30%
    name_score = similarity(
        lost_item.item_name,
        found_item.item_name
    )
    score += name_score * 0.30

    # Category - 25%
    if lost_item.category_id == found_item.category_id:
        score += 25

    # Colour - 20%
    color_score = similarity(
        lost_item.color,
        found_item.color
    )
    score += color_score * 0.20

    # Location - 15%
    location_score = similarity(
        lost_item.location,
        found_item.location
    )
    score += location_score * 0.15

    # Description - 10%
    description_score = similarity(
        lost_item.description,
        found_item.description
    )
    score += description_score * 0.10

    return round(score, 2)


def find_matching_items(lost_item):
    found_items = Item.objects.filter(
        item_type='found',
        status='open'
    ).exclude(
        reported_by=lost_item.reported_by
    ).select_related('category', 'reported_by')

    matches = []

    for found_item in found_items:
        score = calculate_match_score(
            lost_item,
            found_item
        )

        if score >= 40:
            matches.append({
                'item': found_item,
                'score': score
            })

    matches.sort(
        key=lambda match: match['score'],
        reverse=True
    )

    return matches
