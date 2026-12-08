import tkinter as tk
from tkinter import ttk,messagebox
from model import CFG,NAMES,fitted

def main():
    root=tk.Tk(); root.title("Производственный риск цеха")
    fields={}
    labels=["Загрузка, %","Брак, %","Простои, %","Просроченные заказы, шт.","Доступность персонала, %","Перерасход энергии, %"]
    for i,(k,label,v) in enumerate(zip(NAMES,labels,[85,2,3,4,96,0])):
        lo,hi=CFG["ranges"][k]
        ttk.Label(root,text=f"{label} ({lo}…{hi})").grid(row=i,column=0,sticky="w",padx=8,pady=4)
        e=ttk.Entry(root); e.insert(0,str(v)); e.grid(row=i,column=1); fields[k]=e
    result=tk.StringVar()
    def calculate():
        try:
            row={k:float(e.get().replace(",",".")) for k,e in fields.items()}
            mam,sug=fitted(); a=mam.predict(row)[0]; b=sug.predict(row)[0]
            lines=[f"Мамдани {a:.1f} — {mam.classify(a)}; Сугено {b:.1f}; расхождение {abs(a-b):.1f}"]
            for rule,w in mam.explain(row):
                lines.append(f"{rule['id']} ({w:.2f}): "+(" И " if rule["op"]=="and" else " ИЛИ ").join(rule["conditions"])+" → "+CFG["categories"][rule["level"]])
            result.set("\n".join(lines))
        except (ValueError,TypeError) as err: messagebox.showerror("Проверьте ввод",str(err))
    ttk.Button(root,text="Оценить риск",command=calculate).grid(row=6,columnspan=2)
    ttk.Label(root,textvariable=result,justify="left").grid(row=7,columnspan=2,padx=10,pady=10)
    calculate(); root.mainloop()

if __name__=="__main__": main()
