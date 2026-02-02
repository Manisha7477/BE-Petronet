from fastapi import APIRouter, Query, HTTPException

from typing import Dict, List, Optional
 
router = APIRouter(prefix="/api", tags=["Furniture Items"])
 
DATA: Dict[str, List[str]] = {

    "electronics": [

        "Air conditioner",

        "Air cooler",

        "Desert cooler",

        "Geyser",

        "Heater",

        "Water cooler",

        "Deep Freezer",

        "Refrigerator",

        "Camera",

        "Digital Diary",

        "Tripod",

        "Camcorders",

        "Bedside digital clocks",

        "Digital photo frames",

        "Ceiling fan",

        "Electric Iron",

        "Lamp",

        "Pedestal fan",

        "Pedestal Lamp",

        "Table fan",

        "Solar light appliances",

        "Cooking range",

        "Food warmer",

        "Dish Washer",

        "Electric Chimney",

        "Electric Stove",

        "Exhaust fan",

        "Gas Stove",

        "Grinder",

        "Food Processor",

        "Mixer",

        "Juicer",

        "Blender",

        "Oven",

        "Microwave",

        "Grill",

        "Toaster",

        "Coffee maker",

        "Deep fryer",

        "Electronic cooker",

        "Induction plates & cookers",

        "Rice cooker",

        "Electric Barbeque",

        "Software",

        "Modem",

        "Printer",

        "Scanner",

        "Monitor",

        "Screen guards",

        "Notebooks",

        "Tablet and book readers",

        "Data Storage device",

        "Networking modems & routers",

        "Bluetooth router",

        "Washing machine",

        "Vacuum cleaner",

        "Water filter",

        "Aqua guard",

        "Water purifier",

        "Generator set",

        "Inverter",

        "Transformer / UPS / Spike buster",

        "Stabilizer",

        "Sewing machine",

        "Hair dryer",

        "Drill machine",

        "Air purifiers",

        "Music system",

        "Record player",

        "Stereo",

        "Radio",

        "Tape recorder",

        "TV",

        "VCR",

        "VCP",

        "VCD",

        "Speaker",

        "Woofers for Home",

        "Home theatre",

        "Docking station",

        "Portable Audio Video player",

        "Satellite radio",

        "DTH",

        "Fax machine",

        "Business card reader",

        "Handheld PDA",

        "Palm Top",

        "Safety alarms",

        "CCTV cameras",

        "Smoke detectors",

        "Fire Alarms"

    ],
 
    "furniture": [

        "Round Shaped Chairs",

        "Settee",

        "Cot",

        "Service trolley",

        "Telephone stand",

        "PC trolly",

        "Almirah",

        "Bed",

        "Cane Chair",

        "Centre Table",

        "Chairs",

        "Corner table",

        "Cupboard",

        "Cabinet",

        "Dining chair",

        "Dining table",

        "Diwan",

        "Dressing table",

        "Easy chair",

        "Godrej Steel Almirah",

        "Kitchen Cabinet",

        "Pressing Stand",

        "Shoe rack",

        "Showcase",

        "Sideboard",

        "PC table",

        "Sofa Chair",

        "Sofa cum bed",

        "Sofa set",

        "Steel Almirah",

        "Steel table",

        "Stool",

        "Storwell",

        "Wall unit",

        "Wardrobe",

        "Writing table",

        "Bean bags",

        "Coat Stand",

        "Wall clock",

        "Wall piece",

        "Vases",

        "Candles",

        "Table tops",

        "Fountains",

        "Sculptures",

        "Wall decors",

        "Mirrors",

        "Chandeliers",

        "Lighting accessories",

        "Display accessories"

    ],
 
    "soft_furnishing": [

        "Carpet / Curtain",

        "Cushion",

        "Mattress"

    ],
 
    "sports_equipment": [

        "Stepper",

        "Jogger",

        "Cross trainer",

        "Treadmill"

    ]

}

@router.get("/get/furniture/items")

def get_items(

    category: Optional[str] = Query(None, description="electronics / furniture / soft_furnishing / sports_equipment")

):

    # If no category → return everything

    if not category:

        return {

            "status": "success",

            "data": DATA

        }
 
    category = category.lower()
 
    if category not in DATA:

        raise HTTPException(status_code=404, detail="Invalid category")
 
    return {

        "status": "success",

        "category": category,

        "items": DATA[category]

    }

 