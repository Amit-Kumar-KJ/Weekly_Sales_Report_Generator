import csv 

def load_sales(filepath) :
    sales = {}
    try : 
        with open(filepath) as file : 
            reader = csv.DictReader(file)
            for row in reader : 
                try :
                    sales[row["day"]] = int(row["revenue"])
                except ValueError:
                    print(f"Revenue for {row['day']} could not be used!")
                    continue  
        return sales
    except FileNotFoundError : 
        return "Given file doesnt exist"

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
    sales = load_sales("sales.csv")
    total = total_revenue(sales)
    avg = average_revenue(sales)
    high = highest_revenue(sales)
    low = lowest_revenue(sales)
    day = best_day(sales)
    count = count_above(sales, 15000)
    print(f"========WEEKLY SALES REPORT =========\n Total Revenue   :   {total}\n Average Revenue   :   {avg}\n Highest Revenue     :   {high}\n Lowest Revenue     :    {low}\n Best Performing-day    :   {day}\n Days above Target   :     {count}\n ======================================================")

main()
