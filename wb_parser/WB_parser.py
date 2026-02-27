
import requests
import re
import pandas as pd



cookies = {
    'x_wbaas_token': '1.1000.29fba896bd9b4c8d800ebe0b0489a896.MHwxNzguMTU1LjExNi4xNTd8TW96aWxsYS81LjAgKFdpbmRvd3MgTlQgMTAuMDsgV2luNjQ7IHg2NCkgQXBwbGVXZWJLaXQvNTM3LjM2IChLSFRNTCwgbGlrZSBHZWNrbykgQ2hyb21lLzE0Mi4wLjAuMCBZYUJyb3dzZXIvMjUuMTIuMC4wIFNhZmFyaS81MzcuMzZ8MTc3MzMxMzk1N3xyZXVzYWJsZXwyfGV5Sm9ZWE5vSWpvaUluMD18MHwzfDE3NzI3MDkxNTd8MQ==.MEQCIEyR0m3ZHLp7MkYEs7BSezUxBDjOhm/rlXazi3BavIY0AiBwKlzhk3rgxGpD/HuLssu+kvdhK7UCXMxVJUgFKMTxmg==',
    '_wbauid': '1021322301772104361',
}

headers = {
    'accept': '*/*',
    'accept-language': 'ru,en;q=0.9',
    'deviceid': 'site_8f883526314d4a418321769678941783',
    'priority': 'u=1, i',
    'referer': 'https://www.wildberries.ru/catalog/0/search.aspx?search=%D0%BF%D0%B0%D0%BB%D1%8C%D1%82%D0%BE%20%D0%B8%D0%B7%20%D0%BD%D0%B0%D1%82%D1%83%D1%80%D0%B0%D0%BB%D1%8C%D0%BD%D0%BE%D0%B9%20%D1%88%D0%B5%D1%80%D1%81%D1%82%D0%B8',
    'sec-ch-ua': '"Chromium";v="142", "YaBrowser";v="25.12", "Not_A Brand";v="99", "Yowser";v="2.5"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 YaBrowser/25.12.0.0 Safari/537.36',
    'x-queryid': 'qid102132230177210436120260226173907',
    'x-requested-with': 'XMLHttpRequest',
    'x-spa-version': '13.24.10',
    'x-userid': '0',
}

params = {
    'ab_testid': 'model_reranking_all_expr_boost',
    'appType': '1',
    'curr': 'rub',
    'dest': '-4039473',
    'hide_vflags': '4294967296',
    'inheritFilters': 'false',
    'lang': 'ru',
    'query': 'пальто из натуральной шерсти',
    'resultset': 'catalog',
    'sort': 'popular',
    'spp': '30',
    'suppressSpellcheck': 'false',
    'limit': '20',
}

response1 = requests.get(
    'https://www.wildberries.ru/__internal/u-search/exactmatch/ru/common/v18/search',
    params=params,
    cookies=cookies,
    headers=headers,
).json()

# with open('wildberries_response.json', 'w', encoding='utf-8') as f:    сохранение в директорию
#     json.dump(response1, f, ensure_ascii=False, indent=2)

product_ids = [product['id'] for product in response1['products']]

headers = {
    'accept': '*/*',
    'accept-language': 'ru,en;q=0.9',
    'if-modified-since': 'Sat, 21 Feb 2026 11:26:03 GMT',
    'if-none-match': 'W/"6999964b-22e1"',
    'origin': 'https://www.wildberries.ru',
    'priority': 'u=1, i',
    'sec-ch-ua': '"Chromium";v="142", "YaBrowser";v="25.12", "Not_A Brand";v="99", "Yowser";v="2.5"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'cross-site',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 YaBrowser/25.12.0.0 Safari/537.36',
}

all_products = []

for product_id in product_ids:
    vol = product_id // 100000
    part = product_id // 1000

    headers['referer'] = f'https://www.wildberries.ru/catalog/{product_id}/detail.aspx'

    response2 = requests.get(
        f'https://rst-basket-cdn-09.geobasket.ru/vol{vol}/part{part}/{product_id}/info/ru/card.json',
        headers=headers,
    )

    all_products.append({
        'id': product_id,
        'data': response2.json()
    })

# with open('wb_all_products.json', 'w', encoding='utf-8') as f:   сохранение в директорию
#     json.dump(all_products, f, ensure_ascii=False, indent=2)

merged_variable = {
    'search_response': response1,
    'details_response': all_products
}

# with open('merged_result.json', 'w', encoding='utf-8') as f:     сохранение в директорию общий
#     json.dump(merged_variable, f, ensure_ascii=False, indent=2)


# with open('merged_result.json', 'r', encoding='utf-8') as f:
data = merged_variable

search_products = data['search_response']['products']
details_products = {item['id']: item['data'] for item in data['details_response']}

url_template = response2.url

match = re.search(r'cdn-(\d+)\.geobasket', url_template)
basket = match.group(1)

catalog_rows = []

for search_item in search_products:
    product_id = search_item['id']
    details = details_products.get(product_id, {})

    images = []
    if 'media' in details and 'photo_count' in details['media']and 'wh' in search_item:

        for i in range(1, details['media']['photo_count'] + 1):
            images.append(
                f"https://rst-basket-cdn-{basket}.geobasket.ru/vol{
                product_id // 100000}/part{product_id // 1000}/{product_id}/images/c246x328/{i}.webp")
    images_str = ', '.join(images[:5])

    characteristics = []
    if 'options' in details:
        for opt in details['options']:
            if 'name' in opt and 'value' in opt:
                characteristics.append(f"{opt['name']}: {opt['value']}")
    chars_str = '; '.join(characteristics)

    seller_name = details.get('selling', {}).get('brand_name', '')
    seller_id = details.get('selling', {}).get('supplier_id', '')
    seller_link = f"https://www.wildberries.ru/seller/{seller_id}" if seller_id else ''

    sizes = []
    stocks = 0
    if 'sizes' in search_item:
        for size in search_item['sizes']:
            if 'name' in size:
                sizes.append(size['name'])
            if 'stocks' in size:
                for stock_key, stock_value in size.items():
                    if 'stock' in stock_key.lower():
                        if isinstance(stock_value, (int, float)):
                            stocks += stock_value
    sizes_str = ', '.join(sizes)

    if 'sizes' in search_item and len(search_item['sizes']) > 0:
        price = search_item['sizes'][0].get('price', {}).get('product', 0) / 100
    else:
        price = 0

    catalog_rows.append({
        'Ссылка на товар': f'https://www.wildberries.ru/catalog/{product_id}/detail.aspx',
        'Артикул': product_id,
        'Название': search_item.get('name', ''),
        'Цена': price,
        'Описание': details.get('description', ''),
        'Ссылки на изображения': images_str,
        'Характеристики': chars_str,
        'Название селлера': seller_name,
        'Ссылка на селлера': seller_link,
        'Размеры товара': sizes_str,
        'Остатки по товару': search_item.get('totalQuantity', 0),
        'Рейтинг': search_item.get('reviewRating', 0),
        'Количество отзывов': search_item.get('feedbacks', 0)
    })

df_full = pd.DataFrame(catalog_rows)
df_full.to_excel('catalog_full.xlsx', index=False)

filtered_rows = []
for row in catalog_rows:
    if row['Рейтинг'] >= 4.5 and row['Цена'] <= 10000:
        product_id = row['Артикул']
        details = details_products.get(product_id, {})
        country_match = False
        if 'options' in details:
            for opt in details['options']:
                if opt.get('name') == 'Страна производства' and opt.get('value') == 'Россия':
                    country_match = True
                    break
        if country_match:
            filtered_rows.append(row)

df_filtered = pd.DataFrame(filtered_rows)
df_filtered.to_excel('catalog_filtered.xlsx', index=False)