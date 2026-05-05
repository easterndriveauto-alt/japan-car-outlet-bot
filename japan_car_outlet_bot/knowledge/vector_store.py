import json
from pathlib import Path
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document

_CATALOG_PATH = Path(__file__).parent.parent / "data" / "car_catalog.json"
_vector_store = None


def _load_catalog():
    with open(_CATALOG_PATH, encoding="utf-8") as f:
        cars = json.load(f)
    docs = []
    for car in cars:
        features = ", ".join(car.get("features", []))
        content = (
            f"{car['make']} {car['model']} {car['year']} | ID: {car['id']}\n"
            f"Body: {car.get('body')} | Fuel: {car.get('fuel')} | Engine: {car.get('engine_cc')}cc\n"
            f"Mileage: {car.get('mileage_km', 0):,}km | CO2: {car.get('co2_gkm')}g/km\n"
            f"Colour: {car.get('colour')} | Seats: {car.get('seats')} | Transmission: {car.get('transmission')}\n"
            f"Auction Grade: {car.get('auction_grade')}/5\n"
            f"Price (all-in): EUR {car.get('price_eur', 0):,}\n"
            f"Features: {features}\n"
            f"Description: {car.get('description')}"
        )
        docs.append(Document(page_content=content, metadata={"id": car["id"], "make": car["make"], "model": car["model"], "price_eur": car.get("price_eur", 0)}))
    return docs


def get_vector_store():
    global _vector_store
    if _vector_store is None:
        import config
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=config.GOOGLE_API_KEY)
        _vector_store = FAISS.from_documents(_load_catalog(), embeddings)
    return _vector_store


def search_cars(query: str, k: int = 3) -> str:
    results = get_vector_store().similarity_search(query, k=k)
    if not results:
        return "No matching cars in stock. We can source from Japanese auction — ask about our sourcing service."
    return "\n---\n".join([doc.page_content for doc in results])


def get_car_by_id(car_id: str) -> str:
    with open(_CATALOG_PATH, encoding="utf-8") as f:
        cars = json.load(f)
    for car in cars:
        if car["id"] == car_id:
            return json.dumps(car, indent=2)
    return f"Car {car_id} not found."
