import os #  Operating System : a module for interacting with the operating system.
import re # Regular Expression : a module which is used to check if it contains the specific word or character in the phrase.
import csv # Comma Seperated Value : stores data in a spreadsheet by sepearting each item with a comma.
import imaplib # inernet message access protocal
import email # Handle email messages
from email.header import decode_header # Decode email headers
import tkinter as tk # a GUI where you can make applications using various tools and widgets available.
from tkinter import ttk,messagebox,filedialog # ttk gives a better version of each widget taht normal tk widget. It is used to give a better look to the frame.
# messagebox is used to show messages as info,alert and warning.It is shown in a dialog box format.
# filedialog is used to provide tools for doing file related actions.Like opening the file and saving it.
import random # puts everything in jumbled form.Words,list and all the provided data in a non chronological order. 

# setting key words below
SPAM_WORDS={ # Words commonly found in spam emails
    "lottery","winner","free","claim","urgent","money","prize","congratulations","click here","act now","limited time","buy now","cash","win","subscribe"

}
PROMO_WORDS={ # Words commonly found in promotional emails
    "discount","offer","sale","deal","save","coupon","special","promo","exclusive","subscribe","newsletter","shop","clearance","buy","order"

}
IMPORTANT_WORDS={ # Words commonly found in important emails
    "project","meeting","deadline","invoice","schedule","payment","client","report","proposal","action required","follow up","important","urgent","appointment"
    
}

SPAM_THRESHOLD=2  # Maximum number of spam words allowed before classifying as spam
PROMO_THRESHOLD=2 # Maximum number of promo words allowed before classifying as promotional

DEFAULT_FOLDER="emails" # Default folder where emails will be stored

# this function will take the text and convert it into lower case.
# it will then check(re.sub) for more than one spaces between each words(\s+) and then it will replace it with one space(""). 
def clean_text(text: str) -> str: # the text(input) should be string and result(->) should also be string
    if not text:
        return ""
    text=text.lower()
    text=re.sub(r"\s+", " ", text)
    return text.strip() # removes starting and ending spaces.

# this function will check if the keywords set earlier are present in the text one by one.
# if present then that keyword will get added in the matches list.
# then the contents in the list will be shown.
def find_matches(text:str,keywords: set) -> list: # text(input) should be string,keywords(input) should be stored within {only values,set has no key} and result should be in list.
    matches=[]
    for kw in keywords:
        if kw in text:
            matches.append(kw)
    return matches # return is used so that it can be used by other functions,print will only show the output and cannot be edited later.

def classify_email(text:str)-> dict: # in this function the text provided is in list and the exoected result is in dictionary(key and value).
    """classify an email text into one of: important,promotional,spam.
    returns a dictionary with :
    label: str
    spam_matches: list
    promo_matches: list
    important_matches: list
    scores: dict"""
    text_clean=clean_text(text) # the text is cleaned by only keeping the required words
    spam_matches=find_matches(text_clean, SPAM_WORDS) 
    promo_matches=find_matches(text_clean,PROMO_WORDS)
    important_matches=find_matches(text_clean,IMPORTANT_WORDS)
    spam_score=len(spam_matches)
    promo_score=len(promo_matches)
    important_score=len(important_matches)


    if re.search(r"[A-Z]{2,}",text):
        spam_score +=0.5
    spam_score +=text.count("!")*0.2
    if "invoice" in text_clean or "payment" in text_clean or "client" in text_clean:
        important_score+=1
    label="Important"
    if spam_score>=SPAM_THRESHOLD and spam_score> promo_score and spam_score> important_score:
        label="Spam"
    elif promo_score>=PROMO_THRESHOLD and promo_score >spam_score and promo_score> important_score:
        label="Promotional"
    else:
        if len(text_clean)<50 and ("http" in text_clean or "www." in text_clean):
            label="Promotional"
        else:
            label="Important"
    return{
        "label":label,
        "spam matches" :spam_matches,
        "promo_matches" :promo_matches,
        "important_matches" :important_matches,
        "scores":{
            "spam_score":spam_score,
            "promo_score":promo_score,
            "important_score":important_score
        }
    }

class EmailClassifierApp:
    def __init__(self,root):
        self.root=root
        self.root.title("Email Classifier")
        self.root.geometry("800x600")
        self.folder=DEFAULT_FOLDER
        self.file_list=[]
        self.index=0
        self.results=[]

        top_frame=tk.Frame(root)
        top_frame.pack(fill=tk.X,padx=10,pady=8)

        self.folder_label=tk.Label(top_frame, text=f"folder: {self.folder}")
        self.folder_label.pack(side=tk.LEFT)

        load_btn=tk.Button(top_frame,text="Load folder",command=self.choose_folder)
        load_btn.pack(side=tk.LEFT,padx=6)

        refresh_btn=tk.Button(top_frame,text="Load.txt files",command=self.load_files)
        refresh_btn.pack(side=tk.LEFT)

        save_btn=tk.Button(top_frame,text="save results to csv",command=self.save_results)
        save_btn.pack(side=tk.RIGHT)

        mid_frame=tk.Frame(root)
        mid_frame.pack(fill=tk.BOTH, expand=True, padx=10)

        self.title_label=tk.Label(mid_frame, text="no file loaded",font=("Arial",14,"bold"))
        self.title_label.pack(anchor="w")

        self.text_area=tk.Text(mid_frame, wrap=tk.WORD, height =18,font=("Consolas",11))
        self.text_area.pack(fill=tk.BOTH,expand=True,pady=6)
        self.text_area.config(state=tk.DISABLED)

        self.bottom_frame=tk.Frame(root)
        self.bottom_frame.pack(fill=tk.X,padx=10,pady=8)

        self.result_label=tk.Label(self.bottom_frame,text="result:N\A",font=("Arial",12))
        self.result_label.pack(anchor="w")

        self.matches_label=tk.Label(self.bottom_frame,text="matches:N\A")
        self.matches_label.pack(anchor="w")

        nav_frame=tk.Frame(self.bottom_frame)
        nav_frame.pack(fill=tk.X,pady=6)

        tk.Button(nav_frame, text="previous",command=self.pre_file).pack(side=tk.LEFT)
        tk.Button(nav_frame, text="classify",command=self.classify_current).pack(side=tk.LEFT,padx=8)
        tk.Button(nav_frame, text="next",command=self.next_file).pack(side=tk.LEFT)
        tk.Button(nav_frame, text="shuffle",command=self.shuffle_files).pack(side=tk.RIGHT)
        self.status_label=tk.Label(root,text="status:ready",anchor="w")
        self.status_label.pack(fill=tk.X,padx=10,pady=(0,8))
        self.load_files()

def choose_folder(self):
    folder_selected= filedialog.askdirectory()
    if folder_selected:
        self.folder=folder_selected
        self.folder_label.config(text=f"Folder: {self.folder}")
        self.load_files()
def load_files(self):
    self.file_list=[]
    if not os.path.isdir(self.folder):
        self.status_label.config(text=f"Status: Folder not found: {self.folder}")
        return
    
    for f in sorted(os.listdir(self.folder)):
        if f.lower().endswith(".txt"):
            full=os.path.join(self.folder,f)
            #skip empty files
            try:
                with open(full,"r",encoding="utf-8") as fh:
                    content=fh.read().strip()
                    if content:
                        self.file_list.append(f)
            except Exception as e:
                print("Error reading",full,e)
    if not self.file_list:
      self.status_label.config(text="Status: No .txt files with content found in folder")
      self.title_label.config(text="No file loaded")    
      self.text_area.config(state=tk.NORMAL)
      self.text_area.delete("1.0",tk.END)  
      self.text_area.config(state=tk.DISABLED) 
      return
    
    self.index=0
    self.results=[]
    self.status_label.config(text=f"Status: Loaded {len(self.file_list)} files")
    self.show_file()

def show_file(self):
    if not self.file_list:
        return
    fname=self.file_list[self.index]
    full=os.path.join(self.folder,fname)
    with open(full,"r",encoding="utf-8") as fh:
        content=fh.read()
    self.title_label.config(text=f"[{self.index+1}/{len(self.file_list)}] {fname}")
    self.text_area.config(state=tk.NORMAL)
    self.text_area.delete("1.0",tk.END) 
    self.text_area.insert(tk.END,content) 
    self.text_area.config(state=tk.DISABLED) 

    self.result_label.config(text= "Result: N/A")
    self.matches_label.config(text="Matches: -")
    self.status_label.config(text=f"Status: Ready - viewing {fname}")

if __name__ == "__main__":
    root=tk.Tk()
    app=EmailClassifierApp(root)
    root.mainloop()
    

