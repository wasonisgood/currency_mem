import re
import json

def clean_text(text):
    if not text:
        return ""
    
    # 處理儲存格屬性: style="..." | content 或 data-sort-value="..." | content
    # 我們需要找到最後一個不屬於 [[...|...]] 的管道符號 |
    if '|' in text:
        # 尋找是否包含屬性定義（通常在第一個 | 之前）
        # 如果 | 前面有 = 號，通常是屬性
        parts = text.split('|')
        if len(parts) > 1:
            first_part = parts[0].strip()
            if '=' in first_part or 'data-' in first_part or 'style' in first_part or 'rowspan' in first_part:
                text = '|'.join(parts[1:])

    # 移除 <ref> 標籤及其內容
    text = re.sub(r'<ref.*?>.*?</ref>', '', text, flags=re.DOTALL)
    text = re.sub(r'<ref.*?>', '', text)
    
    # 處理 {{flag|...}} 或 {{flagicon|...}}
    text = re.sub(r'\{\{flag\|(.*?)\}\}', r'\1', text)
    text = re.sub(r'\{\{flagicon.*?\}\}', '', text)
    
    # 移除所有其餘的 {{...}} 標籤
    while '{{' in text:
        start_count = text.count('{{')
        text = re.sub(r'\{\{[^\{\}]*?\}\}', '', text)
        if text.count('{{') == start_count: break # 防止死循環

    # 處理 [[Link|Text]] -> Text
    text = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]+)\]\]', r'\1', text)
    
    # 移除所有剩餘的括號和 HTML
    text = text.replace('[', '').replace(']', '').replace('{', '').replace('}', '')
    text = re.sub(r'<[^>]+>', '', text)
    
    # 清理空白與特定關鍵字
    text = text.strip().replace("''沒有''", "").replace("''", "").replace("&amp;", "&")
    
    return text

def robust_parse(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 預處理移除干擾塊
    content = re.sub(r'</?includeonly>', '', content)
    content = re.sub(r'</?onlyinclude>', '', content)
    
    # 分割行
    rows = re.split(r'^\|-', content, flags=re.MULTILINE)
    results = []
    
    current_country = ""
    rowspan_remaining = 0
    
    for row in rows:
        row = row.strip()
        if not row or row.startswith('{|') or row.startswith('!'):
            continue
            
        # 提取儲存格
        raw_cells = []
        # 維基表格儲存格可能由 \n| 或 || 分隔
        # 首先將行內的 || 替換為換行符號方便處理
        normalized_row = row.replace('||', '\n|')
        lines = normalized_row.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('|'):
                raw_cells.append(line[1:].strip())
            elif line and not line.startswith('!'):
                # 處理接續上一行的內容
                if raw_cells:
                    raw_cells[-1] += " " + line
        
        if not raw_cells:
            continue

        first_cell = raw_cells[0]
        country_for_this_row = ""
        
        # 處理 Rowspan
        if 'rowspan="' in first_cell:
            match = re.search(r'rowspan="(\d+)"\s*\|\s*(.*)', first_cell)
            if match:
                rowspan_count = int(match.group(1))
                current_country = clean_text(match.group(2))
                raw_cells = raw_cells[1:] # 移除國家單元格
                country_for_this_row = current_country
                rowspan_remaining = rowspan_count - 1 # 剩餘多少行需要複用此國家
        elif rowspan_remaining > 0:
            country_for_this_row = current_country
            rowspan_remaining -= 1
        else:
            # 正常行，第一個單元格是國家
            if len(raw_cells) >= 6:
                current_country = clean_text(raw_cells[0])
                country_for_this_row = current_country
                raw_cells = raw_cells[1:]
            else:
                country_for_this_row = current_country
        
        if len(raw_cells) >= 5:
            results.append({
                "country": country_for_this_row,
                "currency": clean_text(raw_cells[0]),
                "symbol": clean_text(raw_cells[1]),
                "iso_code": clean_text(raw_cells[2]),
                "fractional_unit": clean_text(raw_cells[3]),
                "number_base": clean_text(raw_cells[4])
            })
            
    return results

if __name__ == "__main__":
    result = robust_parse('data.txt')
    with open('currency_data.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"Successfully converted {len(result)} records to currency_data.json")