from statistics import quantiles

from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel
app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]
@app.get("/products")
def get_products(size: int = None):
    # 1번 조건 size를 전달하지 않으면 전체 상품을 변환합니다.
    if size is None:
        return {
            "count": len(products),
            "products": products
        }
    # 4번 조건 size가 0이하이면 400으로 응답합니다.
    if size <= 0:
        raise HTTPException(status_code=400, detail="size는 1이상으로 입력할 것")
    # 3번 조건 size가 전체 상품 개수보다 크면 전체 상품을 전환합니다.
    if size > len(products):
        return {
        "count": len(products),
        "products": products
        }
    # 2번 조건
    return {
        "count": size,
        "products": products[:size]
    }

@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return products
    raise HTTPException(status_code=404, detail="상품 못찾았어..ㅠㅅㅠ")

class Product(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products", status_code=201)
def create_product(p:Product):
    name = p.name.strip()

    print(p)

    if name == "":
        raise HTTPException(status_code=400, detail="이름 공백ㄴㄴ")
    if p.price <= 0:
        raise HTTPException(status_code=400, detail="이름 공백ㄴㄴ 0초과")
    if p.stock < 0:
        raise HTTPException(status_code=400, detail="이름 공백ㄴㄴ 0이상")
    for product in products:
        if product["name"] == name:
            raise HTTPException(status_code=409, detail="이름 중복 ㄴㄴ")
    new_product = {
        "id":len(products)+1,
        "name": name,
        "price": p.price,
        "stock": p.stock
    }
    products.append(new_product)
    return new_product


@app.post("/orders")
def create_order(
        product_id: int = Form(),
        quantity: int = Form(),
        customer: str = Form()
):
    customer = customer.strip()
    if customer ==  "":
        raise HTTPException(status_code=400, detail="이름 공백 없음")
    if quantity < 1:
        raise HTTPException(status_code=400, detail="최소주문 1개 이상")

    target = None
    for product in products:
        if product["id"] == product_id:
            target = product
            break

    if target is None:
        raise HTTPException(status_code=404, detail="그런 상품 없음")

    if quantity > target["stock"]:
        raise HTTPException(status_code=400, detail="재고부족")

    total_price = target["price"] * quantity
    target["stock"] -= quantity
    return {
        "message": "주문이 완료되었습니다.",
        "customer": customer,
        "product_id": product_id,
        "product_name": target["name"],
        "quantity": quantity,
        "total_price": total_price,
        "remaining_stock": target["stock"]
    }