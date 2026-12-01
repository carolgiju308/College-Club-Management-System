import mysql.connector
import os
from tkinter import *
from tkinter import ttk,messagebox

db_password = os.environ.get("CLUB_DB_PASSWORD")
if not db_password:
    raise RuntimeError(
        "Set the CLUB_DB_PASSWORD environment variable before starting the application."
    )

con = mysql.connector.connect(
    host=os.environ.get("CLUB_DB_HOST", "localhost"),
    user=os.environ.get("CLUB_DB_USER", "root"),
    password=db_password,
    database=os.environ.get("CLUB_DB_NAME", "Club_budget"),
)
print("Connected Successfully")
cursor = con.cursor()

#Backend 
def add_event(E_name,E_date,Allocated_budget):
    cursor.execute('insert into Events(E_name,E_date,Allocated_budget)values(%s,%s,%s)',
                   (E_name,E_date,Allocated_budget))
    con.commit()

def add_sponsor(S_name,E_id,Amount_contributed):
    cursor.execute('insert into Sponsors(S_name,E_id,Amount_contributed)values(%s,%s,%s)',
                   (S_name,E_id,Amount_contributed))
    con.commit()

def add_expense(E_id, Category,Description,Amount,Expense_date):
    cursor.execute('insert into Expenses(E_id,Category,Description,Amount,Expense_date)values(%s,%s,%s,%s,%s)',
                   (E_id,Category,Description,Amount,Expense_date))
    con.commit()

def total_sponsorship(E_id):
    cursor.execute('select sum(Amount_contributed)from Sponsors where E_id=%s',(E_id,))
    return cursor.fetchone()[0] or 0

def total_spent(E_id):
    cursor.execute('select sum(Amount)from Expenses where E_id=%s',(E_id,))
    return cursor.fetchone()[0] or 0

def budget_summary(E_id):
    cursor.execute('select E_name,Allocated_budget from Events where E_id=%s', (E_id,))
    result=cursor.fetchone()
    if not result:
        return None
    name,allocated=result
    spent=total_spent(E_id)
    sponsored=total_sponsorship(E_id)
    remaining=float(sponsored)-float(spent)          
    variance=float(allocated)-float(spent)
    return{'Event':name,'Allocated':allocated,'Sponsored':sponsored,
            'Spent':spent,'Remaining':remaining,'Variance':variance}

def expenses_by_category(E_id):
    cursor.execute('select Category, sum(Amount)from Expenses where E_id=%s group by Category',(E_id,))
    return cursor.fetchall()

def get_all_events():
    cursor.execute('select E_id,E_name from Events')
    return cursor.fetchall()

#GUI
def on_add_event_click():
    name=name_entry.get()
    edate=date_entry.get()
    budget=budget_entry.get()
    if not name or not edate or not budget:
        messagebox.showinfo('Error','Fill all fields')
        return
    add_event(name,edate,budget)
    messagebox.showinfo('Success','Event added')
    load_events()
    refresh_event_dropdowns()
    name_entry.delete(0,END)
    date_entry.delete(0,END)
    budget_entry.delete(0,END)

def on_delete_event_click():
    selected=tree.selection()
    if not selected:
        messagebox.showinfo('Error','Select an event from the list first')
        return
    values=tree.item(selected[0])['values']
    eid=values[0]
    confirm=messagebox.askyesno('Confirm',f'Delete event "{values[1]}" and all its sponsors/expenses?')
    if not confirm:
        return
    delete_event(eid)
    messagebox.showinfo('Success','Event deleted')
    load_events()
    refresh_event_dropdowns()    

def load_events():
    for row in tree.get_children():
        tree.delete(row)
    cursor.execute('select * from Events')
    for row in cursor.fetchall():
        tree.insert('',END,values=row)

def refresh_event_dropdowns():
    events=get_all_events()
    values=[f"{eid}-{ename}" for eid,ename in events]
    sponsor_event_dd['values']=values
    expense_event_dd['values']=values
    summary_event_dd['values']=values

def get_selected_event_id(dropdown_var):
    val=dropdown_var.get()
    if not val:
        return None
    return int(val.split('-')[0])

def on_add_sponsor_click():
    eid=get_selected_event_id(sponsor_event_var)
    sname=sponsor_name_entry.get()
    amount=sponsor_amount_entry.get()
    if not eid or not sname or not amount:
        messagebox.showinfo('Error','Fill all fields')
        return
    add_sponsor(sname,eid,amount)
    messagebox.showinfo('Success','Sponsor added')
    sponsor_name_entry.delete(0,END)
    sponsor_amount_entry.delete(0,END)

def on_add_expense_click():
    eid=get_selected_event_id(expense_event_var)
    category=expense_category_entry.get()
    desc=expense_desc_entry.get()
    amount=expense_amount_entry.get()
    edate=expense_date_entry.get()
    if not eid or not category or not amount or not edate:
        messagebox.showinfo('Error','Fill all required fields')
        return
    add_expense(eid,category,desc,amount,edate)
    messagebox.showinfo('Success','Expense added')
    expense_category_entry.delete(0,END)
    expense_desc_entry.delete(0,END)
    expense_amount_entry.delete(0,END)
    expense_date_entry.delete(0,END)

def on_view_summary_click():
    eid=get_selected_event_id(summary_event_var)
    if not eid:
        messagebox.showinfo('Error','Select an event')
        return
    summary=budget_summary(eid)
    if not summary:
        messagebox.showinfo('Error','Event not found')
        return
    summary_text.set(
    f"Event:{summary['Event']}\n"
    f"Planned Budget:{summary['Allocated']}\n"
    f"Sponsored (Actual Funds):{summary['Sponsored']}\n"
    f"Spent:{summary['Spent']}\n"
    f"Remaining Cash:{summary['Remaining']:.2f}\n"
    f"Vs. Planned:{summary['Variance']:.2f}"
)
    for row in category_tree.get_children():
        category_tree.delete(row)
    for cat, amt in expenses_by_category(eid):
        category_tree.insert('',END,values=(cat, amt))
def delete_event(E_id):
    """Delete an event and its related records as one transaction."""
    try:
        cursor.execute('delete from Expenses where E_id=%s', (E_id,))
        cursor.execute('delete from Sponsors where E_id=%s', (E_id,))
        cursor.execute('delete from Events where E_id=%s', (E_id,))
        con.commit()
    except mysql.connector.Error:
        con.rollback()
        raise        

root=Tk()
root.title('Club Budget Tracker')
root.geometry('650x500')

notebook=ttk.Notebook(root)
notebook.pack(fill=BOTH,expand=True)

events_tab=Frame(notebook)
notebook.add(events_tab,text='Events')

frame=Frame(events_tab)
frame.pack(pady=10)
Label(frame,text='Event Name').grid(row=0,column=0)
name_entry=Entry(frame);name_entry.grid(row=0, column=1)
Label(frame,text='Date (YYYY-MM-DD)').grid(row=1,column=0)
date_entry=Entry(frame);date_entry.grid(row=1,column=1)
Label(frame,text='Budget').grid(row=2,column=0)
budget_entry=Entry(frame);budget_entry.grid(row=2,column=1)
Button(frame,text='Add Event',command=on_add_event_click).grid(row=3,column=0,columnspan=2,pady=10)

tree=ttk.Treeview(events_tab,columns=("ID","Name","Date","Budget"),show="headings")
for col in("ID","Name","Date","Budget"):
    tree.heading(col,text=col)
tree.pack(fill=BOTH,expand=True,padx=10,pady=10)
Button(events_tab,text='Delete Selected Event',command=on_delete_event_click).pack(pady=5)


sponsors_tab=Frame(notebook)
notebook.add(sponsors_tab,text='Sponsors')

sframe=Frame(sponsors_tab)
sframe.pack(pady=20)
Label(sframe,text='Event').grid(row=0,column=0)
sponsor_event_var=StringVar()
sponsor_event_dd=ttk.Combobox(sframe,textvariable=sponsor_event_var,state='readonly',width=30)
sponsor_event_dd.grid(row=0,column=1)
Label(sframe,text='Sponsor Name').grid(row=1,column=0)
sponsor_name_entry=Entry(sframe);sponsor_name_entry.grid(row=1,column=1)
Label(sframe,text='Amount Contributed').grid(row=2,column=0)
sponsor_amount_entry=Entry(sframe);sponsor_amount_entry.grid(row=2,column=1)
Button(sframe,text='Add Sponsor',command=on_add_sponsor_click).grid(row=3,column=0,columnspan=2,pady=10)

expenses_tab=Frame(notebook)
notebook.add(expenses_tab,text='Expenses')

eframe=Frame(expenses_tab)
eframe.pack(pady=20)
Label(eframe,text='Event').grid(row=0,column=0)
expense_event_var=StringVar()
expense_event_dd=ttk.Combobox(eframe,textvariable=expense_event_var,state='readonly',width=30)
expense_event_dd.grid(row=0,column=1)
Label(eframe,text='Category').grid(row=1,column=0)
expense_category_entry=Entry(eframe);expense_category_entry.grid(row=1,column=1)
Label(eframe,text='Description').grid(row=2,column=0)
expense_desc_entry=Entry(eframe);expense_desc_entry.grid(row=2,column=1)
Label(eframe,text='Amount').grid(row=3, column=0)
expense_amount_entry=Entry(eframe);expense_amount_entry.grid(row=3,column=1)
Label(eframe,text='Date(YYYY-MM-DD)').grid(row=4,column=0)
expense_date_entry=Entry(eframe);expense_date_entry.grid(row=4,column=1)
Button(eframe,text='Add Expense',command=on_add_expense_click).grid(row=5,column=0,columnspan=2,pady=10)

summary_tab=Frame(notebook)
notebook.add(summary_tab,text='Summary')

sumframe=Frame(summary_tab)
sumframe.pack(pady=10)
Label(sumframe,text='Event').grid(row=0,column=0)
summary_event_var=StringVar()
summary_event_dd=ttk.Combobox(sumframe,textvariable=summary_event_var,state='readonly',width=30)
summary_event_dd.grid(row=0,column=1)
Button(sumframe,text='View Summary',command=on_view_summary_click).grid(row=0,column=2,padx=10)
summary_text=StringVar()
Label(summary_tab,textvariable=summary_text,justify=LEFT,font=('Arial',11)).pack(pady=10)

category_tree=ttk.Treeview(summary_tab,columns=("Category","Amount"),show="headings")
category_tree.heading("Category",text="Category")
category_tree.heading("Amount",text="Amount")
category_tree.pack(fill=BOTH,expand=True,padx=10,pady=10)

load_events()
refresh_event_dropdowns()
root.mainloop()
