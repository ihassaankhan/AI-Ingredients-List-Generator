"""
AI Ingredients List Generator (Groq-powered) - app.py
Enhanced version with accurate pricing and modern UI
"""

import os
import json
import re
import requests
from typing import Tuple, Dict, Any, List
import gradio as gr
from datetime import datetime
from math import ceil

# ----------------------------
# Configuration
# ----------------------------
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise EnvironmentError(
        "GROQ_API_KEY not found. Set it as environment variable or Space Secret."
    )

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "llama-3.3-70b-versatile"  # Changed to a more reliable model
REQUEST_TIMEOUT = 30

# ----------------------------
# Enhanced price database (Updated November 2025 market rates in USD)
# Based on USDA, BLS data and current market conditions
# ----------------------------
BASE_PRICE_USD = {
    # Dairy & Eggs (Updated Nov 2025)
    "egg": ("dozen", 3.50),  # Currently $2.26-$3.50 range, using mid-higher estimate
    "eggs": ("dozen", 3.50),
    "milk": ("gallon", 4.20),  # Per gallon standard pricing
    "butter": ("pound", 4.80),
    "cheese": ("pound", 6.50),
    "yogurt": ("quart", 3.50),
    "cream": ("pint", 4.00),
    "paneer": ("pound", 5.50),
    
    # Grains & Flour (Updated Nov 2025)
    "flour": ("5lb", 4.50),
    "rice": ("pound", 1.45),
    "basmati rice": ("pound", 2.50),
    "pasta": ("pound", 2.00),
    "bread": ("loaf", 3.50),
    "noodles": ("pound", 2.20),
    
    # Proteins (Updated Nov 2025 - significant increases)
    "chicken": ("pound", 2.10),  # Whole chicken ~$2.06/lb per BLS
    "chicken breast": ("pound", 4.20),  # Boneless breast ~$4.17/lb per BLS
    "beef": ("pound", 7.90),  # Ground beef up 14% YoY
    "ground beef": ("pound", 7.90),
    "mutton": ("pound", 9.50),
    "lamb": ("pound", 9.50),
    "fish": ("pound", 6.50),
    "prawns": ("pound", 12.70),
    "shrimp": ("pound", 12.70),
    "salmon": ("pound", 10.00),
    
    # Vegetables (Updated Nov 2025)
    "onion": ("pound", 0.82),
    "onions": ("pound", 0.82),
    "garlic": ("pound", 1.85),
    "ginger": ("pound", 2.20),
    "tomato": ("pound", 1.35),
    "tomatoes": ("pound", 1.35),
    "potato": ("pound", 0.82),
    "potatoes": ("pound", 0.82),
    "carrot": ("pound", 1.15),
    "carrots": ("pound", 1.15),
    "bell pepper": ("pound", 2.25),
    "capsicum": ("pound", 2.25),
    "green chili": ("pound", 2.50),
    "spinach": ("bunch", 2.50),
    "coriander": ("bunch", 2.00),
    "cilantro": ("bunch", 2.00),
    "lettuce": ("head", 3.00),
    "cucumber": ("pound", 1.15),
    "cauliflower": ("head", 3.50),
    "cabbage": ("pound", 1.00),
    "eggplant": ("pound", 1.35),
    "broccoli": ("pound", 2.05),
    
    # Spices & Seasonings (Updated Nov 2025)
    "salt": ("26oz", 1.80),
    "black pepper": ("4oz", 3.80),
    "red chili powder": ("4oz", 3.00),
    "chili powder": ("4oz", 3.00),
    "turmeric": ("4oz", 3.20),
    "cumin": ("4oz", 2.80),
    "coriander powder": ("4oz", 2.50),
    "garam masala": ("4oz", 4.50),
    "bay leaf": ("1oz", 2.50),
    "cinnamon": ("2oz", 3.80),
    "cardamom": ("2oz", 10.00),
    "cloves": ("2oz", 5.50),
    "paprika": ("4oz", 3.50),
    
    # Oils & Condiments (Updated Nov 2025)
    "oil": ("quart", 6.00),
    "cooking oil": ("quart", 6.00),
    "olive oil": ("quart", 10.00),
    "ghee": ("pound", 14.00),
    "soy sauce": ("15oz", 4.00),
    "vinegar": ("quart", 3.00),
    "ketchup": ("24oz", 3.50),
    "mustard": ("12oz", 3.20),
    
    # Other Essentials (Updated Nov 2025)
    "sugar": ("4lb", 3.50),
    "lemon": ("each", 0.65),
    "lime": ("each", 0.65),
    "coconut": ("each", 2.00),
    
    # Default fallback
    "__default__": ("unit", 3.50),
}

# ----------------------------
# Location multipliers (Updated exchange rates - November 27, 2025)
# ----------------------------
LOCATION_MULTIPLIERS = {
    "usa": ("$", 1.0, "USD"),
    "united states": ("$", 1.0, "USD"),
    "pakistan": ("Rs", 282.52, "PKR"),  # Updated Nov 27, 2025
    "india": ("₹", 103.48, "INR"),  # 1 EUR = 103.48 INR, so ~1 USD = 84.2 INR (calculated from EUR rate)
    "uk": ("£", 0.76, "GBP"),  # Calculated from 1 GBP = 1.31 USD
    "united kingdom": ("£", 0.76, "GBP"),
    "uae": ("AED", 3.67, "AED"),
    "canada": ("C$", 1.40, "CAD"),  # From EUR/CAD rate
    "australia": ("A$", 1.53, "AUD"),  # Updated Nov 27, 2025
    "bangladesh": ("৳", 120.0, "BDT"),
    "sri lanka": ("Rs", 330.0, "LKR"),
    "saudi arabia": ("SAR", 3.75, "SAR"),
    "qatar": ("QR", 3.64, "QAR"),
    "turkey": ("₺", 32.0, "TRY"),
    "malaysia": ("RM", 4.70, "MYR"),
    "singapore": ("S$", 1.34, "SGD"),
    "japan": ("¥", 150.0, "JPY"),
    "china": ("¥", 7.25, "CNY"),
    "south korea": ("₩", 1320.0, "KRW"),
    "thailand": ("฿", 35.0, "THB"),
    "philippines": ("₱", 56.0, "PHP"),
    "indonesia": ("Rp", 15700.0, "IDR"),
    "vietnam": ("₫", 24500.0, "VND"),
    "mexico": ("$", 17.5, "MXN"),
    "brazil": ("R$", 5.0, "BRL"),
    "south africa": ("R", 18.5, "ZAR"),
    "egypt": ("E£", 49.0, "EGP"),
    "nigeria": ("₦", 1450.0, "NGN"),
    "kenya": ("KSh", 129.0, "KES"),
    "europe": ("€", 0.86, "EUR"),  # Updated Nov 27, 2025 (1 USD = 0.8623 EUR)
    "eurozone": ("€", 0.86, "EUR"),
    "germany": ("€", 0.86, "EUR"),
    "france": ("€", 0.86, "EUR"),
    "spain": ("€", 0.86, "EUR"),
    "italy": ("€", 0.86, "EUR"),
    "__default__": ("$", 1.0, "USD"),
}

# ----------------------------
# Enhanced System Prompt
# ----------------------------
SYSTEM_PROMPT = """
You are a precise shopping list assistant. Generate ingredient lists with accurate quantities and pricing.

CRITICAL REQUIREMENTS:
1. Return ONLY valid JSON with this exact structure:
{
  "items": [{"name": "ingredient_name", "quantity": "amount unit", "note": "optional"}],
  "currency": "currency_code",
  "prices": [{"name": "ingredient_name", "unit_price": number, "estimated_price": number}],
  "total_estimate": number
}

2. Quantity Guidelines:
   - Use standard units: g, kg, ml, L, pieces, tbsp, tsp
   - Base quantities on the NUMBER OF PERSONS provided
   - Be practical: round to purchasable amounts (e.g., eggs by half-dozen or dozen)

3. Pricing Guidelines:
   - Use REALISTIC local market prices for the given location
   - unit_price = price per standard unit (kg, liter, dozen, etc.)
   - estimated_price = actual cost for the quantity needed
   - Consider that users buy whole packages (e.g., if need 200g, might buy 250g pack)

4. Exclusions:
   - DO NOT include items the user already has
   - Mention excluded items in notes if relevant
"""

USER_PROMPT_TEMPLATE = """
Create a shopping list for:
- Dish: {dish}
- Number of persons: {persons}
- Already have: {have_list}
- Location: {city}, {country}

Provide realistic quantities for {persons} persons and accurate local market prices for {country}.
Return ONLY the JSON structure specified in the system prompt.
"""

# ----------------------------
# JSON extraction helper
# ----------------------------
def extract_json_from_text(text: str) -> Dict[str, Any]:
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    
    # Try to find JSON object
    m = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text, re.DOTALL)
    if m:
        candidate = m.group(0)
        try:
            return json.loads(candidate)
        except Exception:
            pass
    
    return {}

# ----------------------------
# Groq API call
# ----------------------------
def call_groq_chat(user_text: str, model: str = DEFAULT_MODEL, temperature: float = 0.1) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ],
        "temperature": temperature,
        "max_tokens": 2000,
    }

    resp = requests.post(GROQ_CHAT_URL, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
    if resp.status_code != 200:
        raise RuntimeError(f"Groq API error: {resp.status_code} - {resp.text}")

    data = resp.json()
    try:
        raw = data["choices"][0]["message"]["content"]
    except Exception:
        raw = json.dumps(data)
    
    parsed = extract_json_from_text(raw)
    if not parsed:
        raise ValueError("No valid JSON returned by model")
    return parsed

# ----------------------------
# Location helper
# ----------------------------
def get_location_info(city: str, country: str):
    key = (country or "").strip().lower()
    if key in LOCATION_MULTIPLIERS:
        return LOCATION_MULTIPLIERS[key]
    for k in LOCATION_MULTIPLIERS:
        if k != "__default__" and k in key:
            return LOCATION_MULTIPLIERS[k]
    return LOCATION_MULTIPLIERS["__default__"]

# ----------------------------
# Enhanced Fallback Generator
# ----------------------------
def parse_quantity(qty_str: str) -> Tuple[float, str]:
    """Extract numeric value and unit from quantity string"""
    qty_str = str(qty_str).strip()
    m = re.match(r'([0-9]*\.?[0-9]+)\s*(.*)', qty_str)
    if not m:
        return (1.0, "unit")
    return (float(m.group(1)), m.group(2).strip())

def scale_quantity_for_persons(base_qty_str: str, persons: int, base_persons: int = 4) -> str:
    """Scale quantity based on number of persons"""
    base_num, unit = parse_quantity(base_qty_str)
    scale = persons / base_persons
    new_num = base_num * scale
    
    # Round based on unit type
    if any(u in unit.lower() for u in ["piece", "dozen", "bunch", "head"]):
        new_num = ceil(new_num)
        return f"{int(new_num)} {unit}"
    elif unit.lower() in ["g", "ml"]:
        new_num = max(10, round(new_num / 10) * 10)  # Round to nearest 10
        return f"{int(new_num)} {unit}"
    elif unit.lower() in ["kg", "l", "liter"]:
        return f"{round(new_num, 2)} {unit}"
    else:
        return f"{round(new_num, 1)} {unit}"

def calculate_price_for_quantity(ingredient: str, quantity_str: str, multiplier: float) -> Tuple[float, float]:
    """Calculate unit price and estimated price for given quantity"""
    ingredient_key = ingredient.lower().strip()
    
    # Find matching price entry
    if ingredient_key in BASE_PRICE_USD:
        std_unit, base_usd = BASE_PRICE_USD[ingredient_key]
    else:
        # Try partial match
        matched = False
        for key in BASE_PRICE_USD:
            if key != "__default__" and (key in ingredient_key or ingredient_key in key):
                std_unit, base_usd = BASE_PRICE_USD[key]
                matched = True
                break
        if not matched:
            std_unit, base_usd = BASE_PRICE_USD["__default__"]
    
    unit_price_local = base_usd * multiplier
    
    # Parse quantity to estimate actual purchase cost
    qty_num, qty_unit = parse_quantity(quantity_str)
    
    # Estimate cost based on quantity
    # This is simplified - real logic would need unit conversion
    if "kg" in std_unit.lower() and "kg" in qty_unit.lower():
        estimated = unit_price_local * qty_num
    elif "kg" in std_unit.lower() and "g" in qty_unit.lower():
        estimated = unit_price_local * (qty_num / 1000)
    elif "liter" in std_unit.lower() or "l" == qty_unit.lower():
        estimated = unit_price_local * qty_num
    elif "ml" in qty_unit.lower():
        estimated = unit_price_local * (qty_num / 1000)
    elif "dozen" in std_unit.lower() and "piece" in qty_unit.lower():
        estimated = unit_price_local * (qty_num / 12)
    else:
        # Fallback: assume qty is in standard units
        estimated = unit_price_local * max(0.5, qty_num / 4)
    
    # Round up to nearest practical amount (people buy full packages)
    estimated = ceil(estimated * 2) / 2  # Round to nearest 0.5
    
    return round(unit_price_local, 2), round(estimated, 2)

def fallback_generate(dish: str, have_list: List[str], city: str, country: str, persons: int) -> Dict[str, Any]:
    """Enhanced fallback with better recipes and pricing"""
    
    # Enhanced recipe database
    recipes = {
        "biryani": [
            ("basmati rice", "500 g"),
            ("chicken", "1 kg"),
            ("yogurt", "250 g"),
            ("onions", "500 g"),
            ("tomatoes", "250 g"),
            ("ginger", "50 g"),
            ("garlic", "50 g"),
            ("garam masala", "20 g"),
            ("cooking oil", "200 ml"),
        ],
        "karahi": [
            ("chicken", "1 kg"),
            ("tomatoes", "500 g"),
            ("onions", "250 g"),
            ("ginger", "50 g"),
            ("garlic", "50 g"),
            ("green chili", "50 g"),
            ("cooking oil", "150 ml"),
        ],
        "curry": [
            ("chicken", "800 g"),
            ("onions", "300 g"),
            ("tomatoes", "300 g"),
            ("garlic", "30 g"),
            ("ginger", "30 g"),
            ("cooking oil", "100 ml"),
            ("spices", "50 g"),
        ],
        "pasta": [
            ("pasta", "500 g"),
            ("tomatoes", "400 g"),
            ("onions", "200 g"),
            ("garlic", "30 g"),
            ("olive oil", "100 ml"),
            ("cheese", "100 g"),
        ],
        "omelette": [
            ("eggs", "8 pieces"),
            ("onions", "100 g"),
            ("tomatoes", "100 g"),
            ("milk", "100 ml"),
            ("cooking oil", "50 ml"),
        ],
        "fried rice": [
            ("rice", "500 g"),
            ("eggs", "4 pieces"),
            ("carrots", "200 g"),
            ("onions", "150 g"),
            ("garlic", "20 g"),
            ("soy sauce", "50 ml"),
            ("cooking oil", "100 ml"),
        ],
    }
    
    # Find best matching recipe
    dish_key = dish.lower().strip()
    chosen = "curry"  # default
    for recipe_name in recipes:
        if recipe_name in dish_key:
            chosen = recipe_name
            break
    
    base_ingredients = recipes.get(chosen, recipes["curry"])
    
    # Filter out items user already has
    have_set = {h.strip().lower() for h in have_list if h.strip()}
    filtered_ingredients = [
        (name, qty) for name, qty in base_ingredients 
        if name.lower() not in have_set
    ]
    
    # Get location info
    symbol, multiplier, currency_name = get_location_info(city, country)
    
    # Build output
    items_out = []
    prices_out = []
    total = 0.0
    
    for ingredient_name, base_qty in filtered_ingredients:
        scaled_qty = scale_quantity_for_persons(base_qty, persons)
        unit_price, estimated_price = calculate_price_for_quantity(
            ingredient_name, scaled_qty, multiplier
        )
        
        items_out.append({
            "name": ingredient_name.title(),
            "quantity": scaled_qty,
            "note": ""
        })
        prices_out.append({
            "name": ingredient_name.title(),
            "unit_price": unit_price,
            "estimated_price": estimated_price
        })
        total += estimated_price
    
    return {
        "items": items_out,
        "currency": currency_name,
        "prices": prices_out,
        "total_estimate": round(total, 2),
        "note": "Prices are estimated based on current market rates"
    }

# ----------------------------
# Main generator
# ----------------------------
def generate_shopping_list(dish: str, have: str, city: str, country: str, persons: int) -> Dict[str, Any]:
    have_list = [h.strip() for h in have.split(",")] if have else []
    user_prompt = USER_PROMPT_TEMPLATE.format(
        dish=dish or "Meal",
        have_list=", ".join(have_list) or "nothing",
        city=city or "your city",
        country=country or "your country",
        persons=persons
    )
    
    try:
        parsed = call_groq_chat(user_prompt, model=DEFAULT_MODEL)
        if not all(k in parsed for k in ("items", "prices", "total_estimate")):
            raise ValueError("Incomplete response from model")
        return parsed
    except Exception as e:
        print(f"API call failed: {e}. Using fallback.")
        return fallback_generate(dish or "Meal", have_list, city or "", country or "", persons)

# ----------------------------
# UI Formatting
# ----------------------------
def format_items_html(items: List[Dict[str, Any]], prices: List[Dict[str, Any]], currency_symbol: str, currency_name: str) -> str:
    """Create beautiful HTML table for shopping list"""
    
    html = """
    <div style="font-family: 'Segoe UI', Arial, sans-serif;">
        <table style="width: 100%; border-collapse: collapse; box-shadow: 0 2px 8px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden;">
            <thead>
                <tr style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
                    <th style="padding: 16px; text-align: left; font-weight: 600;">Item</th>
                    <th style="padding: 16px; text-align: right; font-weight: 600;">Quantity</th>
                    <th style="padding: 16px; text-align: right; font-weight: 600;">Unit Price</th>
                    <th style="padding: 16px; text-align: right; font-weight: 600;">Est. Price</th>
                </tr>
            </thead>
            <tbody>
    """
    
    price_map = {p["name"].lower(): p for p in prices}
    
    for idx, item in enumerate(items):
        name = item.get("name", "Unknown")
        qty = item.get("quantity", "")
        p = price_map.get(name.lower(), {})
        unit_price = p.get("unit_price", 0)
        est_price = p.get("estimated_price", 0)
        
        bg_color = "#f9fafb" if idx % 2 == 0 else "#ffffff"
        
        html += f"""
                <tr style="background-color: {bg_color}; border-bottom: 1px solid #e5e7eb;">
                    <td style="padding: 14px; font-weight: 500; color: #374151;">{name}</td>
                    <td style="padding: 14px; text-align: right; color: #6b7280;">{qty}</td>
                    <td style="padding: 14px; text-align: right; color: #6b7280;">{currency_symbol} {unit_price:,.2f}</td>
                    <td style="padding: 14px; text-align: right; font-weight: 600; color: #059669;">{currency_symbol} {est_price:,.2f}</td>
                </tr>
        """
    
    html += """
            </tbody>
        </table>
    </div>
    """
    
    return html

# ----------------------------
# Gradio Handler
# ----------------------------
def gradio_generate(dish: str, have: str, city: str, country: str, persons: float):
    # Validate inputs
    if not dish or not dish.strip():
        return "⚠️ Please enter a dish name", "", "Please provide a dish name to generate shopping list"
    
    if not country or not country.strip():
        return "⚠️ Please enter your country", "", "Country information is required for accurate pricing"
    
    try:
        persons = int(persons)
        persons = max(1, min(persons, 50))  # Clamp between 1-50
    except:
        persons = 4
    
    # Generate list
    result = generate_shopping_list(dish, have, city, country, persons)
    
    # Get currency info
    currency = result.get("currency", "USD")
    symbol = "$"
    for k, v in LOCATION_MULTIPLIERS.items():
        if v[2].lower() == str(currency).lower():
            symbol = v[0]
            break
    
    items = result.get("items", [])
    prices = result.get("prices", [])
    total = result.get("total_estimate", 0.0)
    note = result.get("note", "")
    
    # Format output
    html_table = format_items_html(items, prices, symbol, currency)
    
    summary = f"""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 24px; border-radius: 12px; color: white; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
        <h2 style="margin: 0 0 16px 0; font-size: 24px;">🛒 Shopping List</h2>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; font-size: 14px;">
            <div>
                <div style="opacity: 0.9; margin-bottom: 4px;">Dish</div>
                <div style="font-weight: 600; font-size: 16px;">{dish.title()}</div>
            </div>
            <div>
                <div style="opacity: 0.9; margin-bottom: 4px;">Serves</div>
                <div style="font-weight: 600; font-size: 16px;">{persons} persons</div>
            </div>
            <div>
                <div style="opacity: 0.9; margin-bottom: 4px;">Location</div>
                <div style="font-weight: 600; font-size: 16px;">{city or country}</div>
            </div>
        </div>
    </div>
    """
    
    output_html = summary + html_table
    
    total_display = f"{symbol} {total:,.2f} {currency}"
    explanation = note if note else f"Total estimated cost for {persons} persons at local market rates"
    
    return output_html, total_display, explanation

# ----------------------------
# Build Enhanced Gradio UI
# ----------------------------
def build_ui():
    # Custom CSS for better styling
    custom_css = """
    .gradio-container {
        font-family: 'Segoe UI', Arial, sans-serif !important;
    }
    .main-header {
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 32px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .main-header h1 {
        margin: 0;
        font-size: 32px;
        font-weight: 700;
    }
    .main-header p {
        margin: 12px 0 0 0;
        font-size: 16px;
        opacity: 0.95;
    }
    .input-group {
        background: white;
        padding: 24px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    """
    
    with gr.Blocks(css=custom_css, title="AI Ingredients List Generator", theme=gr.themes.Soft()) as demo:
        
        # Header
        gr.HTML("""
        <div class="main-header">
            <h1>🍳 AI Ingredients List Generator</h1>
            <p>Get accurate shopping lists with real-time pricing for any dish</p>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=5):
                gr.Markdown("### 📝 Recipe Details")
                dish_input = gr.Textbox(
                    label="Dish Name",
                    placeholder="e.g., Chicken Biryani, Pasta Carbonara, Nihari",
                    lines=2,
                    info="Enter the dish you want to cook"
                )
                
                persons_input = gr.Slider(
                    minimum=1,
                    maximum=20,
                    value=4,
                    step=1,
                    label="Number of Persons",
                    info="Adjust the serving size"
                )
                
                have_input = gr.Textbox(
                    label="Ingredients You Already Have (Optional)",
                    placeholder="e.g., salt, oil, onions, rice",
                    lines=2,
                    info="Comma-separated list - these will be excluded"
                )
                
                with gr.Row():
                    city_input = gr.Textbox(
                        label="City (Optional)",
                        placeholder="e.g., Lahore, Karachi",
                        scale=1
                    )
                    country_input = gr.Textbox(
                        label="Country *",
                        placeholder="e.g., Pakistan",
                        scale=1,
                        info="Required for accurate pricing"
                    )
                
                generate_btn = gr.Button(
                    "🛒 Generate Shopping List",
                    variant="primary",
                    size="lg",
                    scale=2
                )
            
            with gr.Column(scale=7):
                gr.Markdown("### 🛍️ Your Shopping List")
                
                shopping_html = gr.HTML(
                    value="<div style='text-align: center; padding: 48px; color: #9ca3af;'>Fill in the details and click Generate to see your shopping list</div>"
                )
                
                with gr.Row():
                    total_box = gr.Textbox(
                        label="💰 Estimated Total",
                        interactive=False,
                        scale=1
                    )
                    explanation_box = gr.Textbox(
                        label="📌 Notes",
                        interactive=False,
                        scale=2
                    )
        
        # Event handler
        generate_btn.click(
            fn=gradio_generate,
            inputs=[dish_input, have_input, city_input, country_input, persons_input],
            outputs=[shopping_html, total_box, explanation_box]
        )
        
        # Footer
        gr.Markdown("""
        ---
        <div style='text-align: center; color: #6b7280; font-size: 14px;'>
            <p>💡 <strong>Tip:</strong> Prices are estimates based on current market rates and may vary by location and store.</p>
            <p>Powered by Groq AI • Made by Hassaan Ahmed Khan</p>
        </div>
        """)
    
    return demo

# ----------------------------
# Run
# ----------------------------
if __name__ == "__main__":
    demo = build_ui()
    demo.launch(share=True)
