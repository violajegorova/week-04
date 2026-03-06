def calc_line_total(item):
    return item['quantity'] * item['price'] 

def calc_grand_total(item):
    return sum(calc_line_total(item) for item in item)

def count_units(item):
    return sum(item['quantity'] for item in item)  