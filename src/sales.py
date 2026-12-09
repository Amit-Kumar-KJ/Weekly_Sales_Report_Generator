import csv 

def load_sales(filepath) :
    sales = {}

    with open(filepath) as file : 
        reader = csv.DictReader(file)
        for row in reader : 
            sales[row["day"]] = int(row["revenue"])

    if not sales : 
        raise ValueError("The csv contains no sales data")
    return sales
   

def total_revenue(sales):
    total = 0
    for day in sales :
        total += sales[day]
    return total

def average_revenue(sales):
    total = total_revenue(sales)
    n = len(sales)
    avg = total/n 
    return avg

def highest_revenue(sales):
    high = next(iter(sales.values()))
    for revenue in sales.values() : 
        if revenue > high: 
            high = revenue
    return high

def lowest_revenue(sales):   
    low = next(iter(sales.values()))
    for revenue in sales.values() : 
        if revenue < low: 
            low = revenue
    return low

def best_day(sales):
    high = highest_revenue(sales)
    for day in sales : 
        if sales[day] == high:
            return day

def count_above(sales, threshold):
    count = 0
    for revenue in sales.values() : 
        if revenue > threshold: 
            count += 1
    return count




def main():
    
    try :
        sales = load_sales("../data/sales.csv")
    
    except FileNotFoundError : 
        print("The specified file does not exist")
        return 
    
    except ValueError as error : 
        print(f"Invalid sales data: {error}")
        return
    
    total = total_revenue(sales)
    avg = average_revenue(sales)
    high = highest_revenue(sales)
    low = lowest_revenue(sales)
    day = best_day(sales)
    count = count_above(sales, 15000)
    print(f"========WEEKLY SALES REPORT =========\n Total Revenue   :   {total}\n Average Revenue   :   {avg:.2f}\n Highest Revenue     :   {high}\n Lowest Revenue     :    {low}\n Best Performing-day    :   {day}\n Days above Target   :     {count}\n ======================================================")


if __name__ == "__main__" :
    main()
