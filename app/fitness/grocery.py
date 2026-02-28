"""Grocery list generation from meal plans."""
import re
from typing import Dict, List, Set
from .templates import GROCERY_KEYWORDS


def generate_grocery_list(text: str) -> Dict[str, List[str]]:
    """
    Parse text (Judge final plan or Nutritionist output) and extract grocery items.
    
    Uses heuristic keyword matching to:
    1. Extract food items mentioned in text
    2. Categorize them into food groups
    3. Deduplicate and sort
    
    Args:
        text: Markdown text containing meal plans and grocery lists
    
    Returns:
        Dict mapping category names to lists of grocery items
    """
    # Convert to lowercase for matching
    text_lower = text.lower()
    
    # Initialize result with all categories
    categorized_items: Dict[str, Set[str]] = {
        "Proteins": set(),
        "Carbs": set(),
        "Vegetables": set(),
        "Fruits": set(),
        "Dairy": set(),
        "Fats": set(),
        "Pantry": set(),
        "Other": set()
    }
    
    # Track all found items to avoid duplicates across categories
    all_found_items: Set[str] = set()
    
    # Extract items from structured grocery sections if present
    grocery_sections = re.findall(
        r'(?:grocery|shopping).*?list.*?:?(.*?)(?=##|\n\n[A-Z]|\Z)',
        text_lower,
        re.DOTALL | re.IGNORECASE
    )
    
    # Priority: Look in grocery sections first
    search_text = " ".join(grocery_sections) if grocery_sections else text_lower
    
    # Search for each keyword in each category
    for category, keywords in GROCERY_KEYWORDS.items():
        for keyword in keywords:
            # Create regex pattern for word boundaries
            pattern = r'\b' + re.escape(keyword) + r's?\b'
            
            if re.search(pattern, search_text):
                # Clean up the item name
                item = keyword.strip().title()
                
                # Only add if not already found in another category
                if item.lower() not in all_found_items:
                    categorized_items[category].add(item)
                    all_found_items.add(item.lower())
    
    # Look for bullet points or list items in grocery sections
    if grocery_sections:
        for section in grocery_sections:
            # Match bullet points or dashes
            list_items = re.findall(r'[-•*]\s*([^\n]+)', section)
            for item in list_items:
                # Clean up the item
                cleaned = item.strip().strip(':,.')
                if cleaned and len(cleaned) > 2:
                    # Try to categorize, otherwise put in Other
                    categorized = False
                    for category, keywords in GROCERY_KEYWORDS.items():
                        for keyword in keywords:
                            if keyword in cleaned.lower():
                                item_name = cleaned.title()
                                if item_name.lower() not in all_found_items:
                                    categorized_items[category].add(item_name)
                                    all_found_items.add(item_name.lower())
                                    categorized = True
                                    break
                        if categorized:
                            break
                    
                    if not categorized and cleaned.lower() not in all_found_items:
                        # Add to Other if not categorized
                        item_name = cleaned.title()
                        categorized_items["Other"].add(item_name)
                        all_found_items.add(item_name.lower())
    
    # Convert sets to sorted lists and remove empty categories
    result = {}
    for category, items in categorized_items.items():
        if items:
            result[category] = sorted(list(items))
    
    # If nothing found, provide a fallback
    if not result or sum(len(v) for v in result.values()) < 5:
        result = {
            "Proteins": ["Chicken Breast", "Eggs", "Greek Yogurt", "Salmon"],
            "Carbs": ["Brown Rice", "Oats", "Sweet Potatoes", "Whole Wheat Bread"],
            "Vegetables": ["Broccoli", "Spinach", "Bell Peppers", "Carrots"],
            "Fruits": ["Bananas", "Berries", "Apples"],
            "Fats": ["Olive Oil", "Almonds", "Avocados"],
            "Pantry": ["Salt", "Pepper", "Garlic", "Spices"]
        }
    
    return result


def format_grocery_markdown(grocery_list: Dict[str, List[str]]) -> str:
    """
    Format grocery list as markdown.
    
    Args:
        grocery_list: Dict of categorized grocery items
    
    Returns:
        Formatted markdown string
    """
    lines = ["## 🛒 Grocery List\n"]
    
    for category, items in grocery_list.items():
        if items:
            lines.append(f"### {category}")
            for item in items:
                lines.append(f"- {item}")
            lines.append("")
    
    return "\n".join(lines)
